from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class AccountType(StrEnum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT = "credit"
    BROKERAGE = "brokerage"
    WALLET = "wallet"


class Account(Base, TimestampMixin):
    __tablename__ = "accounts"
    __table_args__ = (Index("ix_accounts_user_type", "user_id", "account_type"),)

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    institution: Mapped[str | None] = mapped_column(String(120))
    account_type: Mapped[str] = mapped_column(
        Enum(AccountType, name="account_type"), nullable=False, index=True
    )
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    current_balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)

    user = relationship("User", back_populates="accounts")
    transactions = relationship(
        "Transaction", back_populates="account", cascade="all, delete-orphan"
    )
    investments = relationship("Investment", back_populates="account", cascade="all, delete-orphan")
