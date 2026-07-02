from collections.abc import Sequence
from datetime import date
from uuid import UUID

from sqlalchemy import select

from app.core.repository import Repository
from app.modules.transactions.models import Transaction


class TransactionRepository(Repository[Transaction]):
    model = Transaction

    async def list_for_user(
        self,
        user_id: UUID,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Transaction]:
        query = select(Transaction).where(Transaction.user_id == user_id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        result = await self.session.scalars(
            query.order_by(Transaction.transaction_date.desc()).limit(limit).offset(offset)
        )
        return result.all()

    async def get_for_user(self, transaction_id: UUID, user_id: UUID) -> Transaction | None:
        return await self.session.scalar(
            select(Transaction).where(
                Transaction.id == transaction_id, Transaction.user_id == user_id
            )
        )
