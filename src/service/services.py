from datetime import datetime
from decimal import Decimal

from aiohttp import ClientSession
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import TickerPriceCreate, TickerPriceRead
from data.sql_models import TickerPrice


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
        ticker_price = await self.get_index_price()
        await CurrencyService(self.postgres_session).save_currency_price(ticker_price)

    async def get_index_price(self) -> TickerPriceCreate:
        async with self.aiohttp_session.get(url=self.ticker_url) as response:
            response_content = await response.json()
            return self._construct_ticker_price_data(response_content)

    def _construct_ticker_price_data(self, response_content: dict) -> TickerPriceCreate:
        ticker_price = self._get_ticker_price_from_response(response_content)
        return TickerPriceCreate(ticker=self.ticker, price=ticker_price)

    def _get_ticker_price_from_response(self, response_content: dict) -> Decimal:
        return response_content["result"]["index_price"]


class CurrencyService:
    model = TickerPrice

    def __init__(self, postgres_session) -> None:
        self.postgres_session = postgres_session

    def __call__(self) -> "CurrencyService":
        return self

    async def save_currency_price(self, currency_price_data: TickerPriceCreate) -> None:
        currency_price = TickerPrice(**currency_price_data.model_dump())
        self.postgres_session.add(currency_price)
        await self.postgres_session.commit()

    async def get_all_prices(self, ticker: str) -> list[TickerPriceRead]:
        statement = select(self.model).where(self.model.ticker == ticker)
        result = await self.postgres_session.execute(statement)
        prices = result.scalars().all()
        return [TickerPriceRead.model_validate(price) for price in prices]

    async def get_latest_price(self, ticker: str) -> TickerPriceRead:
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .order_by(TickerPrice.timestamp.desc())
        )
        result = await self.postgres_session.execute(statement)
        latest_price = result.scalars().first()
        return TickerPriceRead.model_validate(latest_price)

    async def get_price_by_date(self, ticker: str, date: str) -> TickerPriceRead:
        date_to_timestamp = datetime.fromisoformat(date).timestamp()
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .where(self.model.timestamp == date_to_timestamp)
        )
        result = await self.postgres_session.execute(statement)
        price_by_date = result.scalars().first()
        return TickerPriceRead.model_validate(price_by_date)
