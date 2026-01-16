from datetime import datetime

import pytest
from aiohttp import ClientSession
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.inspection import inspect
from loguru import logger

from service.deribit_service import DeribitService
from data.sql_models import TickerPrice

tickers = ["btc_usd", "eth_usd"]
pathes = ["/ticker_prices", "/ticker_prices/latest", "/ticker_prices/by-date"]


class TestTickerPriceEndpoint:
    params = {"ticker": "btc_usd"}

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_200_ok(
        self, client: AsyncClient, path: str, prices: list[TickerPrice]
    ) -> None:
        self._process_by_date_endpoint(path, self._convert_from_timestamp(prices[0]))
        response = await client.get(path, params=self.params)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_404_if_no_ticker_prices(
        self, client: AsyncClient, path: str
    ) -> None:
        self._process_by_date_endpoint(path, datetime.now())
        response = await client.get(path, params=self.params)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[0]])
    async def test_get_all_prices(
        self, client: AsyncClient, path: str, prices: list[TickerPrice]
    ) -> None:
        content = await self._get_response_content(client, path)
        for price in prices[:3]:
            self._check_entry_in_response_content(price, content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[1]])
    async def test_get_latest_price(
        self, client: AsyncClient, path: str, prices: list[TickerPrice]
    ) -> None:
        content = await self._get_response_content(client, path)
        self._check_entry_in_response_content(prices[2], content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[2]])
    async def test_get_price_by_date(
        self, client: AsyncClient, path: str, prices: list[TickerPrice]
    ) -> None:
        price = prices[0]
        self._add_date_param(self._convert_from_timestamp(price))
        content = await self._get_response_content(client, path)
        self._check_entry_in_response_content(price, content)

    def _convert_from_timestamp(self, ticker_price: TickerPrice) -> datetime:
        return datetime.fromtimestamp(ticker_price.timestamp)

    def _process_by_date_endpoint(self, path: str, date: datetime) -> None:
        if path == "/ticker_prices/by-date":
            self._add_date_param(date)

    def _add_date_param(self, date: datetime) -> None:
        self.params["date"] = date

    async def _get_response_content(self, client: AsyncClient, path: str) -> str:
        response = await client.get(path, params=self.params)
        return response.content.decode()

    def _check_entry_in_response_content(
        self, entry: TickerPrice, content: str
    ) -> None:
        for column in inspect(TickerPrice).columns:
            value = getattr(entry, column.key)
            assert column.key in content
            assert str(value) in content


class TestDeribitService:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("ticker", tickers)
    async def test_get_index_price(
        self, aiohttp_session: ClientSession, ticker: str
    ) -> None:
        ticker_price_data = await DeribitService(
            aiohttp_session, None, ticker
        ).get_index_price()
        assert ticker_price_data.get("ticker")
        assert ticker_price_data.get("price")
