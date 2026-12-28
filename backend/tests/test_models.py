"""Tests for TINY-133: link model and table creation.

db_session (in conftest.py) starts the application first, so the table exists.
It uses a connection of its own. Some tests write plain SQL on purpose: they
prove that the database enforces a rule, and not only the Python code.
"""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.db import get_engine
from app.main import app
from app.models import Link

TARGET = "https://example.com/page"

INSERT_LINK = text(
    "INSERT INTO links (id, code, target_url, created_at)"
    " VALUES (1, 'abc', :target_url, now())"
)


@pytest.mark.asyncio
async def test_startup_creates_the_links_table(app_database, run_in_new_python):
    """AC1

    The application starts in a new Python process. This test file imports
    app.models, and that would hide it if the application never did.
    """
    result = run_in_new_python(
        "import asyncio\n"
        "from app.main import app\n"
        "async def start_and_stop():\n"
        "    async with app.router.lifespan_context(app):\n"
        "        pass\n"
        "asyncio.run(start_and_stop())\n"
    )
    assert result.returncode == 0, result.stderr

    async with get_engine().connect() as connection:
        tables = await connection.scalars(
            text(
                "SELECT table_name FROM information_schema.tables"
                " WHERE table_schema = 'public'"
            )
        )
    assert "links" in tables.all()


@pytest.mark.asyncio
async def test_table_has_exactly_the_four_columns(db_session):
    """AC1"""
    rows = await db_session.execute(
        text(
            "SELECT column_name, data_type, character_maximum_length, is_nullable"
            " FROM information_schema.columns WHERE table_name = 'links'"
        )
    )

    columns = {name: tuple(rest) for name, *rest in rows}

    # name: (type, maximum length, can it be null?)
    assert columns == {
        "id": ("bigint", None, "NO"),
        "code": ("character varying", 30, "NO"),
        "target_url": ("text", None, "NO"),
        "created_at": ("timestamp with time zone", None, "NO"),
    }


@pytest.mark.asyncio
async def test_id_is_the_primary_key(db_session):
    """Interface contract"""
    result = await db_session.scalars(
        text(
            "SELECT column_name FROM information_schema.key_column_usage"
            " JOIN information_schema.table_constraints"
            " USING (constraint_schema, constraint_name)"
            " WHERE table_constraints.table_name = 'links'"
            " AND constraint_type = 'PRIMARY KEY'"
        )
    )

    assert result.all() == ["id"]


@pytest.mark.asyncio
async def test_link_survives_a_restart(app_database):
    """AC2"""
    async with app.router.lifespan_context(app), get_engine().begin() as connection:
        await connection.execute(INSERT_LINK, {"target_url": TARGET})

    async with app.router.lifespan_context(app), get_engine().connect() as connection:
        result = await connection.scalars(text("SELECT code FROM links"))
        codes = result.all()

    assert codes == ["abc"]


@pytest.mark.asyncio
async def test_id_comes_from_the_sequence(db_session):
    """AC3. The sequence starts at 1, as the interface contract says."""
    link = Link(code="abc", target_url=TARGET)

    db_session.add(link)
    await db_session.commit()
    await db_session.refresh(link)

    last_number = await db_session.scalar(text("SELECT last_value FROM links_id_seq"))
    assert link.id == 1
    assert link.id == last_number


@pytest.mark.asyncio
async def test_created_at_is_the_current_time(db_session):
    """AC3"""
    link = Link(code="abc", target_url=TARGET)

    db_session.add(link)
    await db_session.commit()
    await db_session.refresh(link)

    assert link.created_at.tzinfo is not None
    # The clocks of the database and of this computer can differ a little.
    difference = abs(datetime.now(UTC) - link.created_at)
    assert difference < timedelta(minutes=2)


@pytest.mark.asyncio
async def test_created_at_is_set_again_for_each_link(db_session):
    """AC3"""
    first = Link(code="first", target_url=TARGET)
    second = Link(code="second", target_url=TARGET)

    db_session.add(first)
    await db_session.commit()
    db_session.add(second)
    await db_session.commit()
    await db_session.refresh(first)
    await db_session.refresh(second)

    assert first.created_at < second.created_at


@pytest.mark.asyncio
async def test_same_code_twice_is_refused(db_session):
    """AC4"""
    db_session.add(Link(code="abc", target_url="https://example.com/one"))
    await db_session.commit()

    db_session.add(Link(code="abc", target_url="https://example.com/two"))
    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
async def test_codes_that_differ_only_in_case_are_different(db_session):
    """AC5"""
    db_session.add(Link(code="aB", target_url=TARGET))
    await db_session.commit()
    db_session.add(Link(code="Ab", target_url=TARGET))
    await db_session.commit()

    codes = await db_session.scalars(select(Link.code))
    assert set(codes) == {"aB", "Ab"}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "values",
    [
        pytest.param({"target_url": TARGET}, id="without code"),
        pytest.param({"code": "abc"}, id="without target_url"),
    ],
)
async def test_incomplete_link_is_refused(db_session, values):
    """AC6"""
    db_session.add(Link(**values))

    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
@pytest.mark.parametrize("character", ["a", "\u00fc"], ids=["ascii", "non-ascii"])
async def test_target_url_with_2048_characters_is_saved(db_session, character):
    """AC7: the limit counts characters, not bytes."""
    await db_session.execute(INSERT_LINK, {"target_url": character * 2048})
    await db_session.commit()

    length = await db_session.scalar(text("SELECT length(target_url) FROM links"))
    assert length == 2048


@pytest.mark.asyncio
async def test_target_url_with_2049_characters_is_refused(db_session):
    """AC7"""
    with pytest.raises(DBAPIError):
        await db_session.execute(INSERT_LINK, {"target_url": "a" * 2049})


@pytest.mark.asyncio
async def test_shutdown_closes_all_connections(app_database):
    """AC8"""
    async with app.router.lifespan_context(app):
        engine = get_engine()
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        open_while_running = engine.pool.checkedin()
    open_after_shutdown = engine.pool.checkedin()

    # checkedin() counts open connections that wait in the pool.
    assert open_while_running >= 1
    assert open_after_shutdown == 0
