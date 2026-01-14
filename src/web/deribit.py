import aiohttp
from aiohttp import ClientSession, ClientResponse


class DeribitClient:
    url = "https://www.deribit.com/api/v2/public/get_index_price?index_name="

    def __init__(self, session: ClientSession, ticker: str) -> None:
        self.session = session
        self.ticker = ticker

    @property
    def ticker_url(self) -> str:
        return "".join([self.url, self.ticker])

    async def get_index_price(self) -> ClientResponse:
        async with self.session.get(url=self.ticker_url) as response:
            return response
