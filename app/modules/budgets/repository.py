from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from app.core.repository import Repository
from app.modules.budgets.models import Budget


class BudgetRepository(Repository[Budget]):
    model = Budget

    async def list_for_user(
        self, user_id: UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Budget]:
        result = await self.session.scalars(
            select(Budget)
            .where(Budget.user_id == user_id)
            .order_by(Budget.period_start.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.all()

    async def get_for_user(self, budget_id: UUID, user_id: UUID) -> Budget | None:
        return await self.session.scalar(
            select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id)
        )
