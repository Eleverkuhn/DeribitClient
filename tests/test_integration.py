import pytest
from aiohttp import ClientSession

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import logger
from models import CurrencyPriceCreate
from web.deribit import DeribitClient
from service.services import CurrencyService
from data.sql_models import CurrencyPrice

tickers = ["btc_usd", "eth_usd"]


class TestDeribitClient:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("ticker", tickers)
    async def test_get_index_price_returns(
        self, session: ClientSession, ticker: str
    ) -> None:
        currency_price_data = await DeribitClient(session, ticker).get_index_price()
        assert currency_price_data.ticker
        assert currency_price_data.price


class TestCurrencyService:
    @pytest.mark.asyncio
    async def test_saves_currency_price(
        self, postgre_session: AsyncSession, currency_price_data: CurrencyPriceCreate
    ) -> None:
        entry = await self._get_first(postgre_session)
        assert not entry.scalar_one_or_none()

        await CurrencyService(postgre_session).save_currency_price(currency_price_data)

        entry = await self._get_first(postgre_session)
        assert entry.scalar_one_or_none()

    async def _get_first(self, postgre_session: AsyncSession) -> CurrencyPrice | None:
        stmt = select(CurrencyPrice).where(CurrencyPrice.id == 1)
        result = await postgre_session.execute(stmt)
        return result
