from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, condecimal


class TickerPriceCreate(BaseModel):
    ticker: str
    price: Annotated[Decimal, condecimal(max_digits=12, decimal_places=2)]


class TickerPriceRead(TickerPriceCreate):
    id: int
    timestamp: int

    model_config = ConfigDict(from_attributes=True)
