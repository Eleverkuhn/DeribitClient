from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, condecimal


class CurrencyPriceCreate(BaseModel):
    ticker: str
    price: Annotated[Decimal, condecimal(max_digits=12, decimal_places=2)]


class CurrencyPriceRead(CurrencyPriceCreate):
    id: int
    timestamp: int
