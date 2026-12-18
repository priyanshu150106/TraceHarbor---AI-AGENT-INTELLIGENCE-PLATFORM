"""
TraceHarbor API — Async SQLAlchemy Database Engine & Session

Provides the async engine, session factory, and Base class for ORM models.
Configures bounded connection pooling and connection health checks (pre-ping).
"""

from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


def normalize_async_database_url(raw_url: str) -> tuple[str, dict[str, Any]]:
    """
    Normalize a PostgreSQL or SQLite connection URL for SQLAlchemy + asyncpg.

    - Converts ``postgres://`` or ``postgresql://`` to ``postgresql+asyncpg://``.
    - Translates ``sslmode=require|verify-ca|verify-full|prefer`` into ``connect_args['ssl']``
      and strips libpq-only parameters (``sslmode``, ``channel_binding``) that asyncpg rejects.
    - Enables ``statement_cache_size=0`` automatically when using a PgBouncer pooled endpoint
      (e.g. Neon ``-pooler`` hostnames) to prevent prepared statement collisions.
    """
    if not raw_url or "sqlite" in raw_url:
        return raw_url, {}

    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    parsed = urlparse(url)
    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    connect_args: dict[str, Any] = {}

    sslmode = query_params.pop("sslmode", None)
    query_params.pop("channel_binding", None)

    if sslmode and sslmode.lower() in {"require", "verify-ca", "verify-full", "prefer"}:
        connect_args["ssl"] = "require"
    elif "ssl" in query_params:
        ssl_val = query_params.pop("ssl")
        if ssl_val.lower() in {"true", "1", "require"}:
            connect_args["ssl"] = "require"

    if parsed.hostname and "-pooler" in parsed.hostname:
        # PgBouncer transaction pooling (Neon -pooler) does not support asyncpg named prepared statements
        connect_args["statement_cache_size"] = 0

    clean_query = urlencode(query_params)
    normalized_url = urlunparse(parsed._replace(query=clean_query))
    return normalized_url, connect_args


normalized_db_url, db_connect_args = normalize_async_database_url(settings.database_url)

engine_kwargs: dict[str, Any] = {
    "echo": settings.debug,
    "pool_pre_ping": True,
}

# Configure connection pooling for client-server databases (e.g. Neon PostgreSQL)
if "sqlite" not in normalized_db_url:
    engine_kwargs.update(
        {
            "pool_size": settings.db_pool_size,
            "max_overflow": settings.db_max_overflow,
            "pool_timeout": settings.db_pool_timeout,
            "pool_recycle": settings.db_pool_recycle,
        }
    )
    if db_connect_args:
        engine_kwargs["connect_args"] = db_connect_args

engine = create_async_engine(normalized_db_url, **engine_kwargs)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""

    pass


async def get_db() -> AsyncSession:  # type: ignore[misc]
    """FastAPI dependency that yields an async database session."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
