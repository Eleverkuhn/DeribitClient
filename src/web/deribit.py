from decimal import Decimal

from aiohttp import ClientSession

from models import CurrencyPriceCreate


class DeribitClient:
    url = "https://www.deribit.com/api/v2/public/get_index_price?index_name="

    def __init__(self, session: ClientSession, ticker: str) -> None:
        self.session = session
        self.ticker = ticker

    @property
    def ticker_url(self) -> str:
        return "".join([self.url, self.ticker])

    async def get_index_price(self) -> CurrencyPriceCreate:
        async with self.session.get(url=self.ticker_url) as response:
            content = await response.json()
            index_price = content["result"]["index_price"]
            return CurrencyPriceCreate(ticker=self.ticker, price=index_price)
