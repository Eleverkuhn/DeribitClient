from datetime import datetime

from fastapi import APIRouter, Depends, status
from fastapi_utils.cbv import cbv

from models import TickerPriceRead
from dependencies import get_repository
from data.repositories import TickerPriceRepository

router = APIRouter()


@cbv(router)
class TickerPriceEndpoint:
    @router.get(
        "/ticker_prices",
        status_code=status.HTTP_200_OK,
        response_model=list[TickerPriceRead],
    )
    async def get_all_prices(
        self, ticker: str, repository: TickerPriceRepository = Depends(get_repository)
    ) -> list[TickerPriceRead]:
        all_prices = await repository.get_all(ticker)
        return all_prices

    @router.get(
        "/ticker_prices/latest",
        status_code=status.HTTP_200_OK,
        response_model=TickerPriceRead,
    )
    async def get_latest_price(
        self, ticker: str, repository: TickerPriceRepository = Depends(get_repository)
    ) -> TickerPriceRead:
        latest_price = await repository.get_latest(ticker)
        return latest_price

    @router.get(
        "/ticker_prices/by-date",
        status_code=status.HTTP_200_OK,
        response_model=TickerPriceRead,
    )
    async def get_price_by_date(
        self,
        ticker: str,
        date: str,
        repository: TickerPriceRepository = Depends(get_repository),
    ) -> TickerPriceRead:
        date_to_timestamp = datetime.fromisoformat(date).timestamp()
        price_by_date = await repository.get_by_date(ticker, date_to_timestamp)
        return price_by_date
