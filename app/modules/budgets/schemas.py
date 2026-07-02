from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BudgetCreate(BaseModel):
    category: str = Field(min_length=1, max_length=80)
    limit_amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    period_start: date
    period_end: date

    @model_validator(mode="after")
    def validate_period(self):
        if self.period_end < self.period_start:
            raise ValueError("period_end must be on or after period_start")
        self.currency = self.currency.upper()
        return self


class BudgetUpdate(BaseModel):
    limit_amount: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=2)


class BudgetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category: str
    limit_amount: Decimal
    currency: str
    period_start: date
    period_end: date
    created_at: datetime
