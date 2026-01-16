from fastapi import Depends

from data.repositories import TickerPriceRepository
from data.db_connections import PostgresConnection


async def get_postgres_session():
    postgres = PostgresConnection()
    async for postgres_session in postgres.get_session():
        yield postgres_session


def get_repository(
    postgres_session=Depends(get_postgres_session),
) -> TickerPriceRepository:
    return TickerPriceRepository(postgres_session)
