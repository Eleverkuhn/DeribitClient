import pytest
import pytest_asyncio
from aiohttp import ClientSession
from fastapi import status

from web.deribit import DeribitClient

tickers = ["btc_usd", "eth_usd"]


@pytest_asyncio.fixture
async def session():
    async with ClientSession() as session:
        yield session


class TestDeribitClient:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("ticker", tickers)
    async def test_get_index_price_returns_200(
        self, session: ClientSession, ticker: str
    ) -> None:
        response = await DeribitClient(session, ticker).get_index_price()
        assert response.status == status.HTTP_200_OK
