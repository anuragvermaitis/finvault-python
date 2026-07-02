from decimal import Decimal

from pydantic import BaseModel


class CashflowSummary(BaseModel):
    income: Decimal
    expenses: Decimal
    net_cashflow: Decimal


class CategorySpend(BaseModel):
    category: str
    amount: Decimal


class NetWorthSummary(BaseModel):
    account_balance: Decimal
    investment_value: Decimal
    net_worth: Decimal
