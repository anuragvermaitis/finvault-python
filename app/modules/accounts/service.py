from uuid import UUID

from fastapi import HTTPException, status

from app.modules.accounts.models import Account
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.schemas import AccountCreate, AccountUpdate
from app.modules.users.models import User


class AccountService:
    def __init__(self, repository: AccountRepository):
        self.repository = repository

    async def create(self, user: User, data: AccountCreate) -> Account:
        account = Account(user_id=user.id, **data.model_dump())
        await self.repository.add(account)
        await self.repository.session.commit()
        return account

    async def list(self, user: User, limit: int, offset: int):
        return await self.repository.list_for_user(user.id, limit=limit, offset=offset)

    async def get_owned(self, account_id: UUID, user: User) -> Account:
        account = await self.repository.get_for_user(account_id, user.id)
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        return account

    async def update(self, account_id: UUID, user: User, data: AccountUpdate) -> Account:
        account = await self.get_owned(account_id, user)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(account, field, value)
        await self.repository.session.commit()
        await self.repository.session.refresh(account)
        return account
