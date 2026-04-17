from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.database import get_db
from app.main import app
from app.models import Base

# Use a dedicated test database — never the production one
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/hackathon_test"

_engine_test = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
_AsyncTestSession = async_sessionmaker(_engine_test, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def _create_tables():
    """Create all tables once per test session, drop after."""
    async with _engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db() -> AsyncGenerator[AsyncSession, None]:
    """Each test gets a session that is rolled back afterwards."""
    async with _AsyncTestSession() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTPX async client with DB override."""

    async def _override_db() -> AsyncGenerator[AsyncSession, None]:
        yield db

    app.dependency_overrides[get_db] = _override_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
