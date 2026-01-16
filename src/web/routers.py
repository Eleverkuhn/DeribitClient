from datetime import datetime, timezone, timedelta
from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi_utils.cbv import cbv
from loguru import logger

from config import LoggerConfig
from models import TickerPriceRead
from dependencies import get_repository
from data.repositories import TickerPriceRepository

router = APIRouter()
LoggerConfig.setup()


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
        self._check_ticker_price_is_found(all_prices)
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
        self._check_ticker_price_is_found(latest_price)
        return latest_price

    @router.get(
        "/ticker_prices/by-date",
        status_code=status.HTTP_200_OK,
        response_model=TickerPriceRead,
    )
    async def get_price_by_date(
        self,
        ticker: str,
        date: datetime,
        repository: TickerPriceRepository = Depends(get_repository),
    ) -> TickerPriceRead:
        date_to_timestamp = int(date.timestamp())
        price_by_date = await repository.get_by_date(ticker, int(date_to_timestamp))
        self._check_ticker_price_is_found(price_by_date)
        return price_by_date

    def _check_ticker_price_is_found(self, ticker_price) -> None:
        if ticker_price is None:
            self._raise_not_found()
        if isinstance(ticker_price, Sequence) and not ticker_price:
            self._raise_not_found()

    def _raise_not_found(self) -> None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
