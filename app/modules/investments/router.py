from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.session import get_session
from app.modules.accounts.repository import AccountRepository
from app.modules.auth.dependencies import get_current_user
from app.modules.investments.repository import HoldingRepository, InvestmentRepository
from app.modules.investments.schemas import (
    HoldingCreate,
    HoldingRead,
    InvestmentCreate,
    InvestmentRead,
)
from app.modules.investments.service import InvestmentService
from app.modules.users.models import User

router = APIRouter(prefix="/investments", tags=["investments"])


def get_investment_service(session: AsyncSession = Depends(get_session)) -> InvestmentService:
    return InvestmentService(
        InvestmentRepository(session), HoldingRepository(session), AccountRepository(session)
    )


@router.post("", response_model=InvestmentRead, status_code=201)
async def create_investment(
    data: InvestmentCreate,
    user: User = Depends(get_current_user),
    service: InvestmentService = Depends(get_investment_service),
):
    return await service.create_investment(user, data)


@router.get("", response_model=list[InvestmentRead])
async def list_investments(
    pagination: PaginationParams = Depends(),
    user: User = Depends(get_current_user),
    service: InvestmentService = Depends(get_investment_service),
):
    return await service.list_investments(user, pagination.limit, pagination.offset)


@router.post("/holdings", response_model=HoldingRead, status_code=201)
async def create_holding(
    data: HoldingCreate,
    user: User = Depends(get_current_user),
    service: InvestmentService = Depends(get_investment_service),
):
    return await service.create_holding(user, data)


@router.get("/holdings", response_model=list[HoldingRead])
async def list_holdings(
    pagination: PaginationParams = Depends(),
    user: User = Depends(get_current_user),
    service: InvestmentService = Depends(get_investment_service),
):
    return await service.list_holdings(user, pagination.limit, pagination.offset)
