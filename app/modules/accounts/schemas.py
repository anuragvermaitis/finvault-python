from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.accounts.models import AccountType


class AccountCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    institution: str | None = Field(default=None, max_length=120)
    account_type: AccountType
    currency: str = Field(default="USD", min_length=3, max_length=3)
    current_balance: Decimal = Field(default=Decimal("0.00"), max_digits=14, decimal_places=2)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()


class AccountUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    institution: str | None = Field(default=None, max_length=120)
    current_balance: Decimal | None = Field(default=None, max_digits=14, decimal_places=2)


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    institution: str | None
    account_type: AccountType
    currency: str
    current_balance: Decimal
    created_at: datetime
