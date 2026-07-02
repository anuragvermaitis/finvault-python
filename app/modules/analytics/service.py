from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.accounts.models import Account
from app.modules.analytics.schemas import CashflowSummary, CategorySpend, NetWorthSummary
from app.modules.investments.models import Holding
from app.modules.transactions.models import Transaction, TransactionType
from app.modules.users.models import User


class AnalyticsService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def cashflow(
        self, user: User, start_date: date | None, end_date: date | None
    ) -> CashflowSummary:
        query = select(
            Transaction.transaction_type, func.coalesce(func.sum(Transaction.amount), 0)
        ).where(Transaction.user_id == user.id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        result = await self.session.execute(query.group_by(Transaction.transaction_type))
        totals = {row[0]: Decimal(row[1]) for row in result.all()}
        income = totals.get(TransactionType.INCOME, Decimal("0"))
        expenses = totals.get(TransactionType.EXPENSE, Decimal("0"))
        return CashflowSummary(income=income, expenses=expenses, net_cashflow=income - expenses)

    async def spend_by_category(self, user: User, start_date: date | None, end_date: date | None):
        query = select(Transaction.category, func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == user.id, Transaction.transaction_type == TransactionType.EXPENSE
        )
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        result = await self.session.execute(
            query.group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc())
        )
        return [CategorySpend(category=row[0], amount=Decimal(row[1])) for row in result.all()]

    async def net_worth(self, user: User) -> NetWorthSummary:
        account_balance = await self.session.scalar(
            select(func.coalesce(func.sum(Account.current_balance), 0)).where(
                Account.user_id == user.id
            )
        )
        investment_value = await self.session.scalar(
            select(func.coalesce(func.sum(Holding.quantity * Holding.market_price), 0)).where(
                Holding.user_id == user.id
            )
        )
        account_total = Decimal(account_balance)
        investment_total = Decimal(investment_value)
        return NetWorthSummary(
            account_balance=account_total,
            investment_value=investment_total,
            net_worth=account_total + investment_total,
        )
