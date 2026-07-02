from uuid import UUID

from fastapi import HTTPException, status

from app.modules.accounts.repository import AccountRepository
from app.modules.transactions.models import Transaction, TransactionType
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import TransactionCreate, TransactionUpdate
from app.modules.users.models import User


class TransactionService:
    def __init__(self, repository: TransactionRepository, accounts: AccountRepository):
        self.repository = repository
        self.accounts = accounts

    async def create(self, user: User, data: TransactionCreate) -> Transaction:
        account = await self.accounts.get_for_user(data.account_id, user.id)
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        transaction = Transaction(user_id=user.id, **data.model_dump())
        delta = data.amount if data.transaction_type == TransactionType.INCOME else -data.amount
        account.current_balance += delta
        await self.repository.add(transaction)
        await self.repository.session.commit()
        return transaction

    async def list(self, user: User, limit: int, offset: int, start_date=None, end_date=None):
        return await self.repository.list_for_user(
            user.id, start_date=start_date, end_date=end_date, limit=limit, offset=offset
        )

    async def get_owned(self, transaction_id: UUID, user: User) -> Transaction:
        transaction = await self.repository.get_for_user(transaction_id, user.id)
        if not transaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
            )
        return transaction

    async def update(
        self, transaction_id: UUID, user: User, data: TransactionUpdate
    ) -> Transaction:
        transaction = await self.get_owned(transaction_id, user)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(transaction, field, value)
        await self.repository.session.commit()
        await self.repository.session.refresh(transaction)
        return transaction
