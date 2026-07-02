from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from app.core.repository import Repository
from app.modules.investments.models import Holding, Investment


class InvestmentRepository(Repository[Investment]):
    model = Investment

    async def list_for_user(
        self, user_id: UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Investment]:
        result = await self.session.scalars(
            select(Investment)
            .where(Investment.user_id == user_id)
            .order_by(Investment.symbol)
            .limit(limit)
            .offset(offset)
        )
        return result.all()

    async def get_for_user(self, investment_id: UUID, user_id: UUID) -> Investment | None:
        return await self.session.scalar(
            select(Investment).where(Investment.id == investment_id, Investment.user_id == user_id)
        )


class HoldingRepository(Repository[Holding]):
    model = Holding

    async def list_for_user(
        self, user_id: UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Holding]:
        result = await self.session.scalars(
            select(Holding)
            .where(Holding.user_id == user_id)
            .order_by(Holding.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.all()
