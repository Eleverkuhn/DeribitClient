from datetime import datetime

from aiohttp import ClientSession
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import CurrencyPriceCreate, CurrencyPriceRead
from data.sql_models import CurrencyPrice


class DeribitClientService:  # TODO: Merge this with 'DeribitAPIService'
    def __init__(
        self, aiohttp_session: ClientSession, postgres_session: AsyncSession
    ) -> None:
        self.aiohttp_session = aiohttp_session
        self.postgres_session = postgres_session

    async def exec(self, ticker: str) -> None:
        currency_price_data = await DeribitAPIService(
            self.aiohttp_session, ticker
        ).get_index_price()
        await CurrencyService(self.postgres_session).save_currency_price(
            currency_price_data
        )


class DeribitAPIService:
    url = "https://www.deribit.com/api/v2/public/get_index_price?index_name="

    def __init__(self, aiohttp_session: ClientSession, ticker: str) -> None:
        self.aiohttp_session = aiohttp_session
        self.ticker = ticker

    @property
    def ticker_url(self) -> str:
        return "".join([self.url, self.ticker])

    async def get_index_price(self) -> CurrencyPriceCreate:
        async with self.aiohttp_session.get(url=self.ticker_url) as response:
            content = await response.json()
            index_price = content["result"]["index_price"]
            currency_price_data = CurrencyPriceCreate(
                ticker=self.ticker, price=index_price
            )
            return currency_price_data


class CurrencyService:
    model = CurrencyPrice

    def __init__(self, postgres_session) -> None:
        self.postgres_session = postgres_session

    def __call__(self) -> "CurrencyService":
        return self

    async def save_currency_price(
        self, currency_price_data: CurrencyPriceCreate
    ) -> None:
        currency_price = CurrencyPrice(**currency_price_data.model_dump())
        self.postgres_session.add(currency_price)
        await self.postgres_session.commit()

    async def get_all_prices(self, ticker: str) -> list[CurrencyPriceRead]:
        statement = select(self.model).where(self.model.ticker == ticker)
        result = await self.postgres_session.execute(statement)
        prices = result.scalars().all()
        return [CurrencyPriceRead.model_validate(price) for price in prices]

    async def get_latest_price(self, ticker: str) -> CurrencyPriceRead:
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .order_by(CurrencyPrice.timestamp.desc())
        )
        result = await self.postgres_session.execute(statement)
        latest_price = result.scalars().first()
        return CurrencyPriceRead.model_validate(latest_price)

    async def get_price_by_date(self, ticker: str, date: str) -> CurrencyPriceRead:
        date_to_timestamp = datetime.fromisoformat(date).timestamp()
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .where(self.model.timestamp == date_to_timestamp)
        )
        result = await self.postgres_session.execute(statement)
        price_by_date = result.scalars().first()
        return CurrencyPriceRead.model_validate(price_by_date)
