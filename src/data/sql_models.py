from decimal import Decimal
from time import time

from sqlalchemy import DECIMAL, String, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TickerPrice(Base):
    __tablename__ = "ticker_prices"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String())
    price: Mapped[Decimal] = mapped_column(DECIMAL(12, 2))
    timestamp: Mapped[int] = mapped_column(
        Integer, default=lambda: int(time()), nullable=False
    )
