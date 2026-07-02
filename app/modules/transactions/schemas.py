from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.transactions.models import TransactionType


class TransactionCreate(BaseModel):
    account_id: UUID
    transaction_type: TransactionType
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    category: str = Field(min_length=1, max_length=80)
    merchant: str | None = Field(default=None, max_length=160)
    description: str | None = None
    transaction_date: date

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()


class TransactionUpdate(BaseModel):
    category: str | None = Field(default=None, min_length=1, max_length=80)
    merchant: str | None = Field(default=None, max_length=160)
    description: str | None = None
    transaction_date: date | None = None


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    account_id: UUID
    transaction_type: TransactionType
    amount: Decimal
    currency: str
    category: str
    merchant: str | None
    description: str | None
    transaction_date: date
    created_at: datetime
