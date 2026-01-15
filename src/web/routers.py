from fastapi import APIRouter, status
from fastapi_utils.cbv import cbv

from models import CurrencyPriceRead

router = APIRouter()


@cbv(router)
class PriceEndpoint:
    @router.get(
        "/prices",
        status_code=status.HTTP_200_OK,
        # response_model=list[CurrencyPriceRead],
    )
    def get_all_prices(self) -> None:
        pass

    @router.get("/prices/latest", status_code=status.HTTP_200_OK)
    def get_latest_price(self) -> None:
        pass

    @router.get("/prices/by-date", status_code=status.HTTP_200_OK)
    def get_price_by_date(self) -> None:
        pass
