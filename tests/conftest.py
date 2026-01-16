from collections.abc import AsyncGenerator
from decimal import Decimal

import pytest
import pytest_asyncio
from aiohttp import ClientSession
from httpx import ASGITransport, AsyncClient

from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from config import LoggerConfig, load_env
from models import CurrencyPriceCreate
from dependencies import get_postgres_session
from data.sql_models import CurrencyPrice
from data.db_connections import PostgresConnection


env = load_env()


@pytest.fixture(autouse=True, scope="session")
def setup_logging():
    LoggerConfig.setup("DEBUG")


@pytest.fixture(scope="session")
def url() -> str:
    return (
        f"postgresql+asyncpg://{env.postgres_user}:"
        f"{env.postgres_password}"
        f"@{env.postgres_host}:{env.postgres_test_port}/{env.postgres_test_db}"
    )


@pytest_asyncio.fixture
async def postgres(url: str):
    postgres = PostgresConnection(url)
    await postgres.create_tables()
    yield postgres
    await postgres.drop_tables()
    await postgres.dispose()


@pytest_asyncio.fixture
async def postgres_session(postgres) -> AsyncGenerator[AsyncSession]:
    async for postgres_session in postgres.get_session():
        yield postgres_session


@pytest.fixture(autouse=True)
def override_postgres_session(postgres_session):
    async def override():
        yield postgres_session

    app.dependency_overrides[get_postgres_session] = override
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def aiohttp_session():
    async with ClientSession() as session:
        yield session


@pytest.fixture
def currency_price_data() -> CurrencyPriceCreate:
    return CurrencyPriceCreate(ticker="btc_usd", price=Decimal("100.00"))


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
async def prices(postgres_session) -> list[CurrencyPrice]:
    data = [
        {"ticker": "btc_usd", "price": Decimal("10000.00"), "timestamp": 1768544123},
        {"ticker": "btc_usd", "price": Decimal("10250.50"), "timestamp": 1768545123},
        {"ticker": "btc_usd", "price": Decimal("10100.75"), "timestamp": 1768546123},
        {"ticker": "eth_usd", "price": Decimal("100.00"), "timestamp": 1768457723},
        {"ticker": "eth_usd", "price": Decimal("105.50"), "timestamp": 1768458723},
        {"ticker": "eth_usd", "price": Decimal("102.25"), "timestamp": 1768459723},
    ]

    prices = []

    for price in data:
        currency_price = CurrencyPrice(**price)
        postgres_session.add(currency_price)
        await postgres_session.commit()
        await postgres_session.refresh(currency_price)
        prices.append(currency_price)

    return prices
