from fastapi import HTTPException, status

from app.modules.accounts.repository import AccountRepository
from app.modules.investments.models import Holding, Investment
from app.modules.investments.repository import HoldingRepository, InvestmentRepository
from app.modules.investments.schemas import HoldingCreate, InvestmentCreate
from app.modules.users.models import User


class InvestmentService:
    def __init__(
        self,
        investments: InvestmentRepository,
        holdings: HoldingRepository,
        accounts: AccountRepository,
    ):
        self.investments = investments
        self.holdings = holdings
        self.accounts = accounts

    async def create_investment(self, user: User, data: InvestmentCreate) -> Investment:
        account = await self.accounts.get_for_user(data.account_id, user.id)
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        investment = Investment(user_id=user.id, **data.model_dump())
        await self.investments.add(investment)
        await self.investments.session.commit()
        return investment

    async def create_holding(self, user: User, data: HoldingCreate) -> Holding:
        investment = await self.investments.get_for_user(data.investment_id, user.id)
        if not investment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Investment not found"
            )
        holding = Holding(user_id=user.id, **data.model_dump())
        await self.holdings.add(holding)
        await self.holdings.session.commit()
        return holding

    async def list_investments(self, user: User, limit: int, offset: int):
        return await self.investments.list_for_user(user.id, limit=limit, offset=offset)

    async def list_holdings(self, user: User, limit: int, offset: int):
        return await self.holdings.list_for_user(user.id, limit=limit, offset=offset)
