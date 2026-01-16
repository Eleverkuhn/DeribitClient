import pytest
from aiohttp import ClientSession

from fastapi import status
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.inspection import inspect
from sqlalchemy.ext.asyncio import AsyncSession

from models import CurrencyPriceCreate
from service.services import DeribitAPIService, CurrencyService
from data.sql_models import CurrencyPrice

tickers = ["btc_usd", "eth_usd"]
pathes = ["/prices", "/prices/latest", "/prices/by-date"]


class TestPriceEndpoint:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_200_ok(self, client: AsyncClient, path: str) -> None:
        response = await client.get(path, params={"ticker": "btc_usd"})
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[0]])
    async def test_get_all_prices(
        self, client: AsyncClient, path: str, prices: list[CurrencyPrice]
    ) -> None:
        response = await client.get(path, params={"ticker": "btc_usd"})
        content = response.content.decode()
        for column in inspect(CurrencyPrice).columns:
            value = getattr(prices[0], column.key)
            assert column.key in content
            assert str(value) in content


class TestDeribitAPIService:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("ticker", tickers)
    async def test_get_index_price_returns(
        self, aiohttp_session: ClientSession, ticker: str
    ) -> None:
        currency_price_data = await DeribitAPIService(
            aiohttp_session, ticker
        ).get_index_price()
        assert currency_price_data.ticker
        assert currency_price_data.price


class TestCurrencyService:
    @pytest.mark.asyncio
    async def test_saves_currency_price(
        self, postgres_session: AsyncSession, currency_price_data: CurrencyPriceCreate
    ) -> None:
        entry = await self._get_first(postgres_session)
        assert not entry.scalar_one_or_none()

        await CurrencyService(postgres_session).save_currency_price(currency_price_data)

        entry = await self._get_first(postgres_session)
        assert entry.scalar_one_or_none()

    async def _get_first(self, postgres_session: AsyncSession) -> CurrencyPrice | None:
        stmt = select(CurrencyPrice).where(CurrencyPrice.id == 1)
        result = await postgres_session.execute(stmt)
        return result
