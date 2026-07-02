from datetime import date

import pytest
from pydantic import ValidationError

from app.modules.accounts.schemas import AccountCreate
from app.modules.budgets.schemas import BudgetCreate


def test_account_currency_is_normalized():
    account = AccountCreate(
        name="Primary Checking",
        account_type="checking",
        currency="usd",
    )

    assert account.currency == "USD"


def test_budget_rejects_invalid_period():
    with pytest.raises(ValidationError, match="period_end must be on or after period_start"):
        BudgetCreate(
            category="food",
            limit_amount="500.00",
            period_start=date(2026, 7, 31),
            period_end=date(2026, 7, 1),
        )
