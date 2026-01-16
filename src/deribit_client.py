import asyncio

from aiohttp import ClientSession
from celery import Celery

from config import load_env
from service.deribit_service import DeribitService
from data.db_connections import PostgresConnection

env = load_env()

deribit_client_app = Celery(
    "deribit_client_app",
    broker=f"amqp://guest:guest@{env.rabbitmq_host}:{env.rabbitmq_port}//",
)

deribit_client_app.conf.beat_schedule = {
    "get-index-price-every-minute": {
        "task": "get_index_price",
        "schedule": 60.0,
    },
}


@deribit_client_app.task(name="get_index_price")
def get_index_price():
    asyncio.run(DeribitClient().run_deribit_service())


class DeribitClient:
    tickers = ["btc_usd", "eth_usd"]

    def __init__(self) -> None:
        self.postgres = PostgresConnection()

    async def run_deribit_service(self) -> None:
        await self.postgres.create_tables()
        async with ClientSession() as aiohttp_session:
            tasks = [
                self._process_ticker(aiohttp_session, ticker) for ticker in self.tickers
            ]
            await asyncio.gather(*tasks)

    async def _process_ticker(
        self, aiohttp_session: ClientSession, ticker: str
    ) -> None:
        async for postgres_session in self.postgres.get_session():
            await DeribitService(aiohttp_session, postgres_session, ticker).exec()
