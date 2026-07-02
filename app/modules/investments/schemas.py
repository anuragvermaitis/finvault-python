from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.investments.models import AssetType


class InvestmentCreate(BaseModel):
    account_id: UUID
    symbol: str = Field(min_length=1, max_length=24)
    name: str = Field(min_length=1, max_length=160)
    asset_type: AssetType

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        return value.upper()


class HoldingCreate(BaseModel):
    investment_id: UUID
    quantity: Decimal = Field(gt=0, max_digits=20, decimal_places=8)
    average_cost: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    market_price: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()


class InvestmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    account_id: UUID
    symbol: str
    name: str
    asset_type: AssetType
    created_at: datetime


class HoldingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    investment_id: UUID
    quantity: Decimal
    average_cost: Decimal
    market_price: Decimal
    currency: str
    created_at: datetime
