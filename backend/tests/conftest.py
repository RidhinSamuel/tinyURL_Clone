"""Shared fixtures for all tests.

pytest reads this file by itself, so no test imports it. A test asks for a
fixture by using the fixture's name as a parameter. Fixtures can ask for other
fixtures in the same way, which gives a chain for the database tests:

    database_url    checks TEST_DATABASE_URL and refuses unsafe databases
    fresh_settings  removes the application's settings before and after a test
    app_database    points the application at an EMPTY test database
    running_app     runs the application's startup and shutdown code
    client          sends HTTP requests to the running application
    db_session      reads and writes the same database, but not through the app

Ask only for the last one that you need. pytest starts the others for you, and
cleans them up in the opposite order.

app.*, SQLAlchemy and asyncpg are imported inside the fixtures and not at the
top. The first tickets use this file before those modules exist.
"""

import os
import subprocess
import sys
from pathlib import Path

import httpx
import pytest
import pytest_asyncio

BACKEND = Path(__file__).resolve().parents[1]


# --- Fixtures without a database ---------------------------------------------


@pytest.fixture
def fresh_settings(monkeypatch):
    """Start without any application settings, and forget them again afterwards.

    get_settings remembers its first result. Without cache_clear(), the settings
    of one test would still be there in the next test.
    """
    from app.config.config import get_settings

    # monkeypatch puts the original variables back after the test.
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("BASE_URL", raising=False)
    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@pytest.fixture
def run_in_new_python():
    """Return a function that runs Python code in a new Python process.

    Python imports a module only once per process. To see what an import or a
    first start really does, a test needs a process that has imported nothing.
    """

    def run(code):
        return subprocess.run(
            [sys.executable, "-c", code],
            cwd=BACKEND,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    return run


# --- Fixtures with a database ------------------------------------------------


@pytest.fixture
def database_url():
    """Return the address of the test database, or stop the test.

    Nothing connects to the database here. The checks come first, because the
    fixtures below delete everything in the database that they receive.

    The result is a SQLAlchemy URL object and not a string. When pytest prints
    it in an error report, the password is shown as ***.
    """
    from sqlalchemy.engine import make_url
    from sqlalchemy.exc import ArgumentError

    address = os.environ.get("TEST_DATABASE_URL")
    if not address:
        pytest.fail(
            "TEST_DATABASE_URL is not set. Database tests need it, for example:\n"
            "postgresql+asyncpg://USER:PASSWORD@localhost:5432/tinyurl_test",
            pytrace=False,
        )

    # SQLAlchemy reads the address here in the same way as it does later, when
    # it connects. So the name checked below is the name that is really used.
    try:
        url = make_url(address)
    except (ArgumentError, ValueError):
        url = None
    if url is None:
        pytest.fail("TEST_DATABASE_URL is not a valid address.", pytrace=False)

    if url.drivername != "postgresql+asyncpg":
        pytest.fail(
            "TEST_DATABASE_URL must start with postgresql+asyncpg://", pytrace=False
        )

    # A query string could name a second database, so none is allowed.
    if url.query:
        pytest.fail(
            "TEST_DATABASE_URL must end with the database name, without a '?' part.",
            pytrace=False,
        )

    if not (url.database or "").endswith("_test"):
        pytest.fail(
            "Refusing to run: tests delete data, so the database name in "
            f"TEST_DATABASE_URL must end in _test. It is {url.database!r}.",
            pytrace=False,
        )

    return url


async def delete_everything(url):
    """Remove all tables, rows and sequences from the test database.

    So two test runs must not use the same database at the same time.
    """
    import asyncpg
    from sqlalchemy import text
    from sqlalchemy.exc import SQLAlchemyError
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool

    problem = None
    engine = create_async_engine(url, poolclass=NullPool)
    try:
        async with engine.begin() as connection:
            # A failed test can leave a transaction open. It would block the
            # DROP below, so end it first, and never wait for it forever.
            await connection.execute(text("SET LOCAL lock_timeout = '10s'"))
            await connection.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity"
                    " WHERE datname = current_database()"
                    " AND pid <> pg_backend_pid()"
                    " AND state LIKE 'idle in transaction%'"
                )
            )
            # Every table is in the schema "public". Tables are removed and not
            # only emptied, so a changed model never meets an outdated table.
            await connection.execute(text("DROP SCHEMA public CASCADE"))
            await connection.execute(text("CREATE SCHEMA public"))
    except (OSError, SQLAlchemyError, asyncpg.PostgresError) as error:
        # SQLAlchemy wraps the driver's error in others. The innermost one is
        # the real cause.
        problem = error
        while problem.__cause__ is not None:
            problem = problem.__cause__
    finally:
        await engine.dispose()

    if problem is not None:
        pytest.fail(
            f"Cannot prepare the test database {url.database!r} at "
            f"{url.host}:{url.port or 5432} ({type(problem).__name__}).\n"
            "Is PostgreSQL running? Does this database exist? Are the user and "
            "the password in TEST_DATABASE_URL correct?",
            pytrace=False,
        )


@pytest_asyncio.fixture
async def app_database(fresh_settings, database_url, monkeypatch):
    """Give the application an empty test database. Startup code does not run."""
    from app.db import get_engine

    monkeypatch.setenv(
        "DATABASE_URL", database_url.render_as_string(hide_password=False)
    )
    get_engine.cache_clear()
    await delete_everything(database_url)

    yield

    # An engine belongs to the event loop that used it, and each test has its
    # own loop. So close the connections now, before this test's loop ends.
    try:
        if get_engine.cache_info().currsize:
            await get_engine().dispose()
    finally:
        get_engine.cache_clear()
        await delete_everything(database_url)


@pytest_asyncio.fixture
async def running_app(app_database):
    """Run the application's startup code, then the test, then its shutdown code.

    A real server such as Uvicorn does this for you. The test client below does
    not, so the fixture does it.
    """
    from app.main import app

    async with app.router.lifespan_context(app):
        yield app


@pytest_asyncio.fixture
async def client(running_app):
    """Send requests to the application directly, without a network or a server.

    Redirects are not followed. An error inside the application is raised in the
    test, so that you see its traceback and not only a status 500.
    """
    transport = httpx.ASGITransport(app=running_app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as http_client:
        yield http_client


@pytest_asyncio.fixture
async def db_session(running_app, database_url):
    """Open a session of its own, on a connection that the application never uses.

    Tests use it to store rows without the API, and to see what is really saved.
    The application sees rows from this session only after a commit.
    """
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
    from sqlalchemy.pool import NullPool

    engine = create_async_engine(database_url, poolclass=NullPool)
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session
    await engine.dispose()
