import hashlib
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status

from app.core.config import get_settings
from app.core.security import TokenType, create_token, decode_token, hash_password, verify_password
from app.modules.auth.models import RefreshToken
from app.modules.auth.repository import RefreshTokenRepository
from app.modules.auth.schemas import LoginRequest, PasswordResetConfirm, RegisterRequest, TokenPair
from app.modules.notifications.tasks import send_email_task
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService


class AuthService:
    def __init__(self, users: UserRepository, refresh_tokens: RefreshTokenRepository):
        self.users = users
        self.refresh_tokens = refresh_tokens
        self.settings = get_settings()

    async def register(self, data: RegisterRequest) -> tuple[User, TokenPair]:
        user = await UserService(self.users).create_user(data)
        tokens = await self._issue_token_pair(user)
        await self._send_email_verification(user)
        return user, tokens

    async def login(self, data: LoginRequest) -> TokenPair:
        user = await self.users.get_by_email(data.email)
        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
        return await self._issue_token_pair(user)

    async def refresh(self, refresh_token: str) -> TokenPair:
        payload = self._decode_or_401(refresh_token, TokenType.REFRESH)
        stored = await self.refresh_tokens.get_by_jti(payload["jti"])
        if not stored or stored.revoked_at or stored.expires_at <= datetime.now(UTC):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked"
            )
        if stored.token_hash != self._sha256(refresh_token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )
        stored.revoked_at = datetime.now(UTC)
        user = await self.users.get(stored.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return await self._issue_token_pair(user)

    async def verify_email(self, token: str) -> None:
        payload = self._decode_or_401(token, TokenType.EMAIL_VERIFICATION)
        user = await self.users.get(payload["sub"])
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user.is_email_verified = True
        await self.users.session.flush()

    async def request_password_reset(self, email: str) -> None:
        user = await self.users.get_by_email(email)
        if not user:
            return
        token = create_token(
            subject=str(user.id),
            token_type=TokenType.PASSWORD_RESET,
            expires_delta=timedelta(minutes=30),
        )
        send_email_task.delay(
            to=email,
            subject="Reset your FinVault password",
            body=f"Use this password reset token: {token}",
        )

    async def reset_password(self, data: PasswordResetConfirm) -> None:
        payload = self._decode_or_401(data.token, TokenType.PASSWORD_RESET)
        user = await self.users.get(payload["sub"])
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user.hashed_password = hash_password(data.new_password)
        await self.users.session.flush()

    async def _issue_token_pair(self, user: User) -> TokenPair:
        access = create_token(
            subject=str(user.id),
            token_type=TokenType.ACCESS,
            expires_delta=timedelta(minutes=self.settings.access_token_expire_minutes),
            extra_claims={"role": user.role},
        )
        refresh = create_token(
            subject=str(user.id),
            token_type=TokenType.REFRESH,
            expires_delta=timedelta(days=self.settings.refresh_token_expire_days),
        )
        payload = decode_token(refresh, TokenType.REFRESH)
        await self.refresh_tokens.add(
            RefreshToken(
                user_id=user.id,
                jti=payload["jti"],
                token_hash=self._sha256(refresh),
                expires_at=datetime.fromtimestamp(payload["exp"], UTC),
            )
        )
        await self.refresh_tokens.session.commit()
        return TokenPair(access_token=access, refresh_token=refresh)

    async def _send_email_verification(self, user: User) -> None:
        token = create_token(
            subject=str(user.id),
            token_type=TokenType.EMAIL_VERIFICATION,
            expires_delta=timedelta(hours=24),
        )
        send_email_task.delay(
            to=user.email,
            subject="Verify your FinVault email",
            body=f"Use this email verification token: {token}",
        )

    @staticmethod
    def _sha256(value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()

    @staticmethod
    def _decode_or_401(token: str, token_type: TokenType) -> dict:
        try:
            return decode_token(token, token_type)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
