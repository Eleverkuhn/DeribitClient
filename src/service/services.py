from aiohttp import ClientSession
from sqlalchemy.ext.asyncio import AsyncSession

from models import TickerPriceCreate
from data.repositories import TickerPriceRepository


class DeribitService:
    url = "https://www.deribit.com/api/v2/public/get_index_price?index_name="

    def __init__(
        self,
        aiohttp_session: ClientSession,
        postgres_session: AsyncSession,
        ticker: str,
    ) -> None:
        self.aiohttp_session = aiohttp_session
        self.postgres_session = postgres_session
        self.ticker = ticker

    @property
    def ticker_url(self) -> str:
        return "".join([self.url, self.ticker])

    async def exec(self) -> None:
        ticker_price_data = await self.get_index_price()
        repository = TickerPriceRepository(self.postgres_session)
        await repository.create(ticker_price_data)

    async def get_index_price(self) -> dict:
        async with self.aiohttp_session.get(url=self.ticker_url) as response:
            content = await response.json()
            return self.validate_ticker_price(content)

    def validate_ticker_price(self, content: dict) -> dict:
        index_price = content["result"]["index_price"]
        ticker_price = TickerPriceCreate(ticker=self.ticker, price=index_price)
        return ticker_price.model_dump()
