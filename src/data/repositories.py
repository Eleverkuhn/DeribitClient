from decimal import Decimal

from sqlalchemy import select

from data.sql_models import TickerPrice


class TickerPriceRepository:
    model = TickerPrice

    def __init__(self, postgres_session) -> None:
        self.postgres_session = postgres_session

    async def create(
        self, ticker_price_data: dict[str, str | Decimal | int]
    ) -> TickerPrice:
        ticker_price = TickerPrice(**ticker_price_data)
        await self._add_and_refresh(ticker_price)
        return ticker_price

    async def _add_and_refresh(self, ticker_price: TickerPrice) -> None:
        self.postgres_session.add(ticker_price)
        await self.postgres_session.commit()
        await self.postgres_session.refresh(ticker_price)

    async def get_all(self, ticker: str) -> list[TickerPrice]:
        statement = select(self.model).where(self.model.ticker == ticker)
        result = await self.postgres_session.execute(statement)
        return result.scalars().all()

    async def get_latest(self, ticker: str) -> TickerPrice | None:
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .order_by(TickerPrice.timestamp.desc())
        )
        return await self._get_first(statement)

    async def get_by_date(self, ticker: str, timestamp: int) -> TickerPrice | None:
        statement = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .where(self.model.timestamp == timestamp)
        )
        return await self._get_first(statement)

    async def _get_first(self, statement) -> TickerPrice | None:
        result = await self.postgres_session.execute(statement)
        return result.scalars().first()
