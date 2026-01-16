from fastapi import Depends

from service.services import CurrencyService
from data.db_connections import PostgresConnection, url


async def get_postgres_session():
    postgres = PostgresConnection(url)
    async for postgres_session in postgres.get_session():
        yield postgres_session


def get_currency_service(postgres_session=Depends(get_postgres_session)):
    return CurrencyService(postgres_session)
