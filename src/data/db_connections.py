from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import load_env
from data.sql_models import Base

env = load_env()

url = (
    f"postgresql+asyncpg://{env.postgres_user}:"
    f"{env.postgres_password}"
    f"@{env.postgres_host}:{env.postgres_port}/{env.postgres_db}"
)


class PostgresConnection:
    url = (
        f"postgresql+asyncpg://{env.postgres_user}:"
        f"{env.postgres_password}"
        f"@{env.postgres_host}:{env.postgres_port}/{env.postgres_db}"
    )

    def __init__(self, url: str) -> None:
        self.engine = create_async_engine(url, echo=True)
        self.session_maker = async_sessionmaker(self.engine, expire_on_commit=False)

    async def create_tables(self) -> None:
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.session_maker() as session:
            yield session

    async def drop_tables(self) -> None:
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)

    async def dispose(self) -> None:
        await self.engine.dispose()
