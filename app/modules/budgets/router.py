from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.session import get_session
from app.modules.auth.dependencies import get_current_user
from app.modules.budgets.repository import BudgetRepository
from app.modules.budgets.schemas import BudgetCreate, BudgetRead, BudgetUpdate
from app.modules.budgets.service import BudgetService
from app.modules.users.models import User

router = APIRouter(prefix="/budgets", tags=["budgets"])


def get_budget_service(session: AsyncSession = Depends(get_session)) -> BudgetService:
    return BudgetService(BudgetRepository(session))


@router.post("", response_model=BudgetRead, status_code=201)
async def create_budget(
    data: BudgetCreate,
    user: User = Depends(get_current_user),
    service: BudgetService = Depends(get_budget_service),
):
    return await service.create(user, data)


@router.get("", response_model=list[BudgetRead])
async def list_budgets(
    pagination: PaginationParams = Depends(),
    user: User = Depends(get_current_user),
    service: BudgetService = Depends(get_budget_service),
):
    return await service.list(user, pagination.limit, pagination.offset)


@router.patch("/{budget_id}", response_model=BudgetRead)
async def update_budget(
    budget_id: UUID,
    data: BudgetUpdate,
    user: User = Depends(get_current_user),
    service: BudgetService = Depends(get_budget_service),
):
    return await service.update(budget_id, user, data)
