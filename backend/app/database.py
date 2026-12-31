import os
import ssl
from collections.abc import AsyncIterator
from pathlib import Path

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


def database_connect_args(database_url: str) -> dict[str, ssl.SSLContext]:
    """Use the system trust store when asyncpg has no PostgreSQL CA bundle."""
    url = make_url(database_url)
    if url.drivername != "postgresql+asyncpg" or url.query.get("ssl") != "verify-full":
        return {}
    # Let asyncpg handle explicitly configured roots, including invalid paths.
    if os.getenv("PGSSLROOTCERT") or (Path.home() / ".postgresql" / "root.crt").exists():
        return {}
    return {"ssl": ssl.create_default_context()}


engine = create_async_engine(
    settings.DATABASE_URL,
    connect_args=database_connect_args(settings.DATABASE_URL),
    hide_parameters=True,
    pool_pre_ping=True,
)


async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


async def get_db() -> AsyncIterator[AsyncSession]:
    """Provide a database session dependency."""
    async with async_session_maker() as session:
        yield session
