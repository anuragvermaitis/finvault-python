from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.auth.repository import RefreshTokenRepository
from app.modules.auth.schemas import (
    EmailTokenRequest,
    LoginRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    RefreshRequest,
    RegisterRequest,
    RegisterResponse,
    TokenPair,
)
from app.modules.auth.service import AuthService
from app.modules.users.repository import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(session: AsyncSession = Depends(get_session)) -> AuthService:
    return AuthService(UserRepository(session), RefreshTokenRepository(session))


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(
    data: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
) -> RegisterResponse:
    user, tokens = await service.register(data)
    return RegisterResponse(user=user, tokens=tokens)


@router.post("/login", response_model=TokenPair)
async def login(data: LoginRequest, service: AuthService = Depends(get_auth_service)) -> TokenPair:
    return await service.login(data)


@router.post("/refresh", response_model=TokenPair)
async def refresh(
    data: RefreshRequest, service: AuthService = Depends(get_auth_service)
) -> TokenPair:
    return await service.refresh(data.refresh_token)


@router.post("/verify-email", status_code=204)
async def verify_email(
    data: EmailTokenRequest, service: AuthService = Depends(get_auth_service)
) -> None:
    await service.verify_email(data.token)


@router.post("/password-reset/request", status_code=202)
async def request_password_reset(
    data: PasswordResetRequest, service: AuthService = Depends(get_auth_service)
) -> None:
    await service.request_password_reset(data.email)


@router.post("/password-reset/confirm", status_code=204)
async def confirm_password_reset(
    data: PasswordResetConfirm, service: AuthService = Depends(get_auth_service)
) -> None:
    await service.reset_password(data)
