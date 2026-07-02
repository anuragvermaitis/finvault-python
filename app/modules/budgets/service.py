from uuid import UUID

from fastapi import HTTPException, status

from app.modules.budgets.models import Budget
from app.modules.budgets.repository import BudgetRepository
from app.modules.budgets.schemas import BudgetCreate, BudgetUpdate
from app.modules.users.models import User


class BudgetService:
    def __init__(self, repository: BudgetRepository):
        self.repository = repository

    async def create(self, user: User, data: BudgetCreate) -> Budget:
        budget = Budget(user_id=user.id, **data.model_dump())
        await self.repository.add(budget)
        await self.repository.session.commit()
        return budget

    async def list(self, user: User, limit: int, offset: int):
        return await self.repository.list_for_user(user.id, limit=limit, offset=offset)

    async def update(self, budget_id: UUID, user: User, data: BudgetUpdate) -> Budget:
        budget = await self.repository.get_for_user(budget_id, user.id)
        if not budget:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(budget, field, value)
        await self.repository.session.commit()
        await self.repository.session.refresh(budget)
        return budget
