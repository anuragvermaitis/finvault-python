from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from app.core.repository import Repository
from app.modules.accounts.models import Account


class AccountRepository(Repository[Account]):
    model = Account

    async def list_for_user(
        self, user_id: UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Account]:
        result = await self.session.scalars(
            select(Account)
            .where(Account.user_id == user_id)
            .order_by(Account.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.all()

    async def get_for_user(self, account_id: UUID, user_id: UUID) -> Account | None:
        return await self.session.scalar(
            select(Account).where(Account.id == account_id, Account.user_id == user_id)
        )
