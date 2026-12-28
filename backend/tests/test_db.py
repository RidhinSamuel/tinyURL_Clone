"""Tests for TINY-132: database session.

get_session is an async generator: it yields one session and then cleans up.
asynccontextmanager turns it into something that works with "async with".
FastAPI does the same with a dependency that uses yield.

    async with open_session() as session:   # runs until the yield
        ...                                 # the session is in use
                                            # here the generator has finished
"""

from contextlib import asynccontextmanager

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_engine, get_session

open_session = asynccontextmanager(get_session)


def test_import_needs_no_settings_and_creates_no_engine(
    fresh_settings, run_in_new_python
):
    """AC1: without an engine there can be no connection."""
    result = run_in_new_python(
        "import app.db; print(app.db.get_engine.cache_info().currsize)"
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "0", "importing app.db already made an engine"


@pytest.mark.asyncio
async def test_session_can_query_the_database(app_database):
    """AC2"""
    async with open_session() as session:
        result = await session.scalar(text("SELECT 1"))

    assert result == 1


@pytest.mark.asyncio
async def test_each_use_gives_a_new_session(app_database):
    """AC3"""
    async with open_session() as first, open_session() as second:
        assert isinstance(first, AsyncSession)
        assert isinstance(second, AsyncSession)
        assert first is not second


@pytest.mark.asyncio
async def test_uncommitted_change_is_not_saved(app_database):
    """AC4"""
    async with get_engine().begin() as connection:
        await connection.execute(text("CREATE TABLE notes (words text)"))

    async with open_session() as session:
        await session.execute(text("INSERT INTO notes VALUES ('not committed')"))

    async with open_session() as new_session:
        saved = await new_session.scalar(text("SELECT count(*) FROM notes"))
    assert saved == 0


@pytest.mark.asyncio
async def test_connection_returns_to_the_pool(app_database):
    """AC5"""
    pool = get_engine().pool

    async with open_session() as session:
        await session.execute(text("SELECT 1"))
        in_use_during = pool.checkedout()
    in_use_after = pool.checkedout()

    # The session has to use the engine that get_engine() returns.
    assert in_use_during == 1
    assert in_use_after == 0


@pytest.mark.asyncio
async def test_connection_returns_to_the_pool_after_an_error(app_database):
    """AC5: the connection comes back, and the caller still sees the error."""
    pool = get_engine().pool

    with pytest.raises(RuntimeError, match="something went wrong"):
        async with open_session() as session:
            await session.execute(text("SELECT 1"))
            raise RuntimeError("something went wrong")

    assert pool.checkedout() == 0


@pytest.mark.asyncio
async def test_get_engine_returns_the_same_object_each_time(app_database):
    """AC6"""
    first = get_engine()
    second = get_engine()

    assert first is second
