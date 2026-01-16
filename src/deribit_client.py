import asyncio

from aiohttp import ClientSession
from celery import Celery

from config import load_env
from service.services import DeribitService
from data.db_connections import PostgresConnection, url

env = load_env()

deribit_client = Celery(  # TODO: Rename to deribit_client_app
    "deribit_client",
    broker=f"amqp://guest:guest@{env.rabbitmq_host}:{env.rabbitmq_port}//",
)

deribit_client.conf.beat_schedule = {
    "get-index-price-every-minute": {
        "task": "get_index_price",
        "schedule": 60.0,
    },
}


@deribit_client.task(name="get_index_price")
def get_index_price():  # TODO: Rename
    tickers = ["btc_usd", "eth_usd"]
    asyncio.run(run_deribit_service(tickers))


async def run_deribit_service(
    tickers: list[str],
) -> None:  # TODO: Create class from this func with two methods
    postgres = PostgresConnection(url)
    await postgres.create_tables()

    async with ClientSession() as aiohttp_session:
        tasks = []
        for ticker in tickers:
            async for postgres_session in postgres.get_session():
                service = DeribitService(aiohttp_session, postgres_session, ticker)
                tasks.append(service.exec())

        await asyncio.gather(*tasks)
