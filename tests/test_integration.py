from datetime import datetime

import pytest
from aiohttp import ClientSession
from fastapi import status
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.inspection import inspect
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from models import CurrencyPriceCreate
from service.services import DeribitAPIService, CurrencyService
from data.sql_models import CurrencyPrice

tickers = ["btc_usd", "eth_usd"]
pathes = ["/prices", "/prices/latest", "/prices/by-date"]


class TestPriceEndpoint:
    params = {"ticker": "btc_usd"}

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_200_ok(
        self, client: AsyncClient, path: str, prices: list[CurrencyPrice]
    ) -> None:
        if path == "/prices/by-date":
            self._update_params(prices[0])
        response = await client.get(path, params=self.params)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[0]])
    async def test_get_all_prices(
        self, client: AsyncClient, path: str, prices: list[CurrencyPrice]
    ) -> None:
        content = await self._get_response_content(client, path)
        for price in prices[:3]:
            self._check_entry_in_response_content(price, content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[1]])
    async def test_get_latest_price(
        self, client: AsyncClient, path: str, prices: list[CurrencyPrice]
    ) -> None:
        content = await self._get_response_content(client, path)
        self._check_entry_in_response_content(prices[2], content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[2]])
    async def test_get_price_by_date(
        self, client: AsyncClient, path: str, prices: list[CurrencyPrice]
    ) -> None:
        price = prices[0]
        self._update_params(price)
        content = await self._get_response_content(client, path)
        self._check_entry_in_response_content(price, content)

    def _update_params(self, price: CurrencyPrice) -> None:
        self.params["date"] = datetime.fromtimestamp(price.timestamp)

    async def _get_response_content(self, client: AsyncClient, path: str) -> str:
        response = await client.get(path, params=self.params)
        return response.content.decode()

    def _check_entry_in_response_content(
        self, entry: CurrencyPrice, content: str
    ) -> None:
        for column in inspect(CurrencyPrice).columns:
            value = getattr(entry, column.key)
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
