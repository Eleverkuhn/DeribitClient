from fastapi import APIRouter, Depends, status
from fastapi_utils.cbv import cbv

from models import CurrencyPriceRead
from dependencies import get_currency_service
from service.services import CurrencyService

router = APIRouter()


@cbv(router)
class PriceEndpoint:
    @router.get(
        "/prices",
        status_code=status.HTTP_200_OK,
        response_model=list[CurrencyPriceRead],
    )
    async def get_all_prices(
        self, ticker: str, service: CurrencyService = Depends(get_currency_service)
    ) -> list[CurrencyPriceRead]:
        prices = await service.get_all_prices(ticker)
        return prices

    @router.get(
        "/prices/latest",
        status_code=status.HTTP_200_OK,
        response_model=CurrencyPriceRead,
    )
    async def get_latest_price(
        self, ticker: str, service: CurrencyService = Depends(get_currency_service)
    ) -> CurrencyPriceRead:
        latest_price = await service.get_latest_price(ticker)
        return latest_price

    @router.get(
        "/prices/by-date",
        status_code=status.HTTP_200_OK,
        response_model=CurrencyPriceRead,
    )
    async def get_price_by_date(
        self,
        ticker: str,
        date: str,
        service: CurrencyService = Depends(get_currency_service),
    ) -> CurrencyPriceRead:
        price_by_date = await service.get_price_by_date(ticker, date)
        return price_by_date
