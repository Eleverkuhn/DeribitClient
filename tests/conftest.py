from collections.abc import AsyncGenerator
from decimal import Decimal

import pytest
import pytest_asyncio
from aiohttp import ClientSession

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from config import LoggerConfig, load_env
from models import CurrencyPriceCreate
from data.sql_models import Base


env = load_env()

TEST_DB_URL = (
    f"postgresql+asyncpg://{env.postgres_user}:"
    f"{env.postgres_password}"
    f"@{env.postgres_host}:{env.postgres_test_port}/{env.postgres_test_db}"
)


@pytest.fixture(autouse=True, scope="session")
def setup_logging():
    LoggerConfig.setup("DEBUG")


@pytest_asyncio.fixture
async def create_db():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def postgre_session(create_db) -> AsyncGenerator[AsyncSession]:
    async_session_maker = async_sessionmaker(create_db, expire_on_commit=False)
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def session():
    async with ClientSession() as session:
        yield session


@pytest.fixture
def currency_price_data() -> CurrencyPriceCreate:
    return CurrencyPriceCreate(ticker="btc_usd", price=Decimal("100.00"))
