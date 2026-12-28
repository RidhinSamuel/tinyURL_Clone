"""Tests for TINY-211: health check endpoint."""

import httpx
import pytest
import pytest_asyncio

from app.db import get_session
from app.main import app

HEALTH = "/internal/healthz"


@pytest_asyncio.fixture
async def client_without_startup(fresh_settings):
    """Send requests to an application without settings, startup or database."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as http_client:
        yield http_client


@pytest.mark.asyncio
async def test_health_check_answers_ok(client):
    """AC1"""
    response = await client.get(HEALTH)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_health_check_needs_no_settings_and_no_startup(client_without_startup):
    """AC2"""
    response = await client_without_startup.get(HEALTH)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_health_check_does_not_use_a_session(client_without_startup, monkeypatch):
    """AC3"""

    def failing_session():
        raise RuntimeError("The health check asked for a database session")

    # FastAPI now calls failing_session wherever an endpoint asks for
    # get_session. monkeypatch removes this override after the test.
    monkeypatch.setitem(app.dependency_overrides, get_session, failing_session)

    response = await client_without_startup.get(HEALTH)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_healthz_without_internal_is_an_unknown_code(client):
    """AC5"""
    response = await client.get("/healthz")

    assert response.status_code == 404
