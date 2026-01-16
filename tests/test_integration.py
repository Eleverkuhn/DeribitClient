from datetime import datetime

import pytest
from aiohttp import ClientSession
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.inspection import inspect

from service.deribit_service import DeribitService
from data.sql_models import TickerPrice

tickers = ["btc_usd", "eth_usd"]
pathes = ["/ticker_prices", "/ticker_prices/latest", "/ticker_prices/by-date"]


class TestTickerPriceEndpoint:
    params = {"ticker": "btc_usd"}

    @pytest.fixture(autouse=True)
    def setup(self, client: AsyncClient) -> None:
        self.client = client

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_200_ok(
        self, path: str, ticker_prices: list[TickerPrice]
    ) -> None:
        self._process_by_date_endpoint(
            path, self._convert_from_timestamp(ticker_prices[0])
        )
        response = await self.client.get(path, params=self.params)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", pathes)
    async def test_returns_404_if_no_ticker_prices(self, path: str) -> None:
        self._process_by_date_endpoint(path, datetime.now())
        response = await self.client.get(path, params=self.params)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[0]])
    async def test_get_all_prices(
        self, path: str, ticker_prices: list[TickerPrice]
    ) -> None:
        content = await self._get_response_content(path)
        for price in ticker_prices[:3]:
            self._check_ticker_price_in_content(price, content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[1]])
    @pytest.mark.parametrize("ticker_price", [2], indirect=True)
    async def test_get_latest_price(self, path: str, ticker_price: TickerPrice) -> None:
        content = await self._get_response_content(path)
        self._check_ticker_price_in_content(ticker_price, content)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("path", [pathes[2]])
    @pytest.mark.parametrize("ticker_price", [0], indirect=True)
    async def test_get_price_by_date(
        self, path: str, ticker_price: TickerPrice
    ) -> None:
        self._add_date_param(self._convert_from_timestamp(ticker_price))
        content = await self._get_response_content(path)
        self._check_ticker_price_in_content(ticker_price, content)

    def _convert_from_timestamp(self, ticker_price: TickerPrice) -> datetime:
        return datetime.fromtimestamp(ticker_price.timestamp)

    def _process_by_date_endpoint(self, path: str, date: datetime) -> None:
        if path == "/ticker_prices/by-date":
            self._add_date_param(date)

    def _add_date_param(self, date: datetime) -> None:
        self.params["date"] = date

    async def _get_response_content(self, path: str) -> str:
        response = await self.client.get(path, params=self.params)
        return response.content.decode()

    def _check_ticker_price_in_content(
        self, ticker_price: TickerPrice, content: str
    ) -> None:
        for column in inspect(TickerPrice).columns:
            value = getattr(ticker_price, column.key)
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
