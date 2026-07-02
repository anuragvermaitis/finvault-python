from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.session import get_session
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.schemas import AccountCreate, AccountRead, AccountUpdate
from app.modules.accounts.service import AccountService
from app.modules.auth.dependencies import get_current_user
from app.modules.users.models import User

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_account_service(session: AsyncSession = Depends(get_session)) -> AccountService:
    return AccountService(AccountRepository(session))


@router.post("", response_model=AccountRead, status_code=201)
async def create_account(
    data: AccountCreate,
    user: User = Depends(get_current_user),
    service: AccountService = Depends(get_account_service),
):
    return await service.create(user, data)


@router.get("", response_model=list[AccountRead])
async def list_accounts(
    pagination: PaginationParams = Depends(),
    user: User = Depends(get_current_user),
    service: AccountService = Depends(get_account_service),
):
    return await service.list(user, pagination.limit, pagination.offset)


@router.get("/{account_id}", response_model=AccountRead)
async def get_account(
    account_id: UUID,
    user: User = Depends(get_current_user),
    service: AccountService = Depends(get_account_service),
):
    return await service.get_owned(account_id, user)


@router.patch("/{account_id}", response_model=AccountRead)
async def update_account(
    account_id: UUID,
    data: AccountUpdate,
    user: User = Depends(get_current_user),
    service: AccountService = Depends(get_account_service),
):
    return await service.update(account_id, user, data)
