from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class AssetType(StrEnum):
    STOCK = "stock"
    ETF = "etf"
    MUTUAL_FUND = "mutual_fund"
    CRYPTO = "crypto"
    BOND = "bond"


class Investment(Base, TimestampMixin):
    __tablename__ = "investments"
    __table_args__ = (Index("ix_investments_user_symbol", "user_id", "symbol"),)

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    account_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(24), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    asset_type: Mapped[str] = mapped_column(Enum(AssetType, name="asset_type"), nullable=False)

    account = relationship("Account", back_populates="investments")
    holdings = relationship("Holding", back_populates="investment", cascade="all, delete-orphan")


class Holding(Base, TimestampMixin):
    __tablename__ = "holdings"
    __table_args__ = (Index("ix_holdings_investment_user", "investment_id", "user_id"),)

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    investment_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("investments.id"), nullable=False
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    average_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    market_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)

    investment = relationship("Investment", back_populates="holdings")
