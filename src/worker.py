import asyncio
from aiohttp import ClientSession

from deribit_client import celery_app
from service.services import DeribitService
from data.db_connections import get_async_session


@celery_app.task(name="deribit_client.worker.get_index_price")
def get_index_price():
    tickers = ["btc_usd", "eth_usd"]
    asyncio.run(run_deribit(tickers))


async def run_deribit(tickers: list[str]) -> None:
    postgre_session = await anext(get_async_session())
    async with ClientSession() as session:
        service = DeribitService(session, postgre_session)
        tasks = [service.exec(ticker) for ticker in tickers]
        await asyncio.gather(*tasks)
