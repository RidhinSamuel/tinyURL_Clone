"""Tests for TINY-141: create a link.

client sends requests to the application. db_session looks at the database
through a separate connection. Both come from conftest.py.
"""

import asyncio
from datetime import datetime

import httpx
import pytest
from app.base62 import Base62Encoder  # type: ignore
from app.config.config import get_settings  # type: ignore
from app.models import Link  #type: ignore
from sqlalchemy import func, select  #type:ignore

LINKS = "/api/v1/links"
TARGET = "https://example.com/some/long/path?x=1"

count_links = select(func.count()).select_from(Link)


@pytest.mark.asyncio
async def test_valid_url_creates_a_link(client):
    """AC1"""
    response = await client.post(LINKS, json={"target_url": TARGET})

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"code", "short_url", "target_url", "created_at"}
    assert body["target_url"] == TARGET
    assert body["short_url"] == f"http://localhost:8000/{body['code']}"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "target_url",
    ["https://example.com", "HTTPS://Example.com/A", "https://example.com:443/a/../b"],
)
async def test_target_url_is_not_changed(client, db_session, target_url):
    """AC2, and the contract: exactly the text that was sent"""
    response = await client.post(LINKS, json={"target_url": target_url})

    assert response.status_code == 201
    assert response.json()["target_url"] == target_url
    assert await db_session.scalar(select(Link.target_url)) == target_url


@pytest.mark.asyncio
async def test_stored_row_matches_the_response(client, db_session):
    """AC2"""
    response = await client.post(LINKS, json={"target_url": TARGET})
    assert response.status_code == 201
    body = response.json()

    result = await db_session.scalars(select(Link))
    link = result.one()

    assert link.code == Base62Encoder().encode(link.id)
    assert body["code"] == link.code
    assert body["target_url"] == link.target_url
    assert datetime.fromisoformat(body["created_at"]) == link.created_at


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "base_url",
    [
        pytest.param("https://tiny.example", id="without final slash"),
        pytest.param("https://tiny.example/", id="with final slash"),
    ],
)
async def test_short_url_has_one_slash_before_the_code(client, monkeypatch, base_url):
    """AC3"""
    monkeypatch.setenv("BASE_URL", base_url)
    get_settings.cache_clear()

    response = await client.post(LINKS, json={"target_url": TARGET})

    assert response.status_code == 201
    body = response.json()
    assert body["short_url"] == f"https://tiny.example/{body['code']}"


@pytest.mark.asyncio
async def test_same_url_twice_creates_two_links(client, db_session):
    """AC4"""
    first = await client.post(LINKS, json={"target_url": TARGET})
    second = await client.post(LINKS, json={"target_url": TARGET})

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["code"] != second.json()["code"]
    assert await db_session.scalar(count_links) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "target_url",
    [
        pytest.param("javascript:alert(1)", id="other scheme"),
        pytest.param("example.com", id="no scheme"),
        pytest.param("", id="empty"),
        pytest.param("https:///path", id="no host"),
        pytest.param("https://example.com/" + "a" * 2029, id="2049 characters"),
        pytest.param("https://example.com/\n", id="newline at the end"),
        pytest.param("https://user:secret@example.com/", id="credentials"),
        pytest.param("http://localhost:8000/1", id="own domain"),
        pytest.param("http://[::1", id="malformed"),
    ],
)
async def test_invalid_url_is_refused(client, db_session, target_url):
    """AC5"""
    response = await client.post(LINKS, json={"target_url": target_url})

    assert response.status_code == 422
    assert "detail" in response.json()
    assert await db_session.scalar(count_links) == 0


@pytest.mark.asyncio
async def test_own_domain_comes_from_the_settings(client, monkeypatch):
    """AC5"""
    monkeypatch.setenv("BASE_URL", "https://tiny.example")
    get_settings.cache_clear()

    response = await client.post(LINKS, json={"target_url": "https://tiny.example/1"})

    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "body",
    [
        pytest.param("{}", id="without target_url"),
        pytest.param('{"target_url": 123}', id="number"),
        pytest.param('{"target_url": null}', id="null"),
        pytest.param('{"target_url": "https://exa', id="not valid JSON"),
    ],
)
async def test_wrong_body_is_refused(client, body):
    """AC6"""
    response = await client.post(
        LINKS, content=body, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_ten_requests_at_the_same_time_get_different_codes(client):
    """AC7"""
    requests = [client.post(LINKS, json={"target_url": TARGET}) for _ in range(10)]

    # With return_exceptions, all requests finish even if one of them fails.
    results = await asyncio.gather(*requests, return_exceptions=True)

    errors = [result for result in results if isinstance(result, BaseException)]
    assert errors == []
    responses = [result for result in results if isinstance(result, httpx.Response)]
    assert [response.status_code for response in responses] == [201] * 10
    assert len({response.json()["code"] for response in responses}) == 10


@pytest.mark.asyncio
async def test_link_is_saved_before_the_answer_is_sent(running_app, db_session):
    """AC8

    The usual client continues only after the application has finished
    everything, which is too late for this test. So this test steps in between:
    it counts the saved links at the moment when the answer starts.
    """
    links_when_answer_started = []

    async def app_with_check(scope, receive, send):
        async def check_and_send(message):
            if message["type"] == "http.response.start":
                links_when_answer_started.append(await db_session.scalar(count_links))
            await send(message)

        await running_app(scope, receive, check_and_send)

    transport = httpx.ASGITransport(app=app_with_check)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as checking_client:
        response = await checking_client.post(LINKS, json={"target_url": TARGET})

    assert response.status_code == 201
    assert links_when_answer_started == [1]


@pytest.mark.asyncio
async def test_get_does_not_create_a_link(client, db_session):
    """AC9"""
    response = await client.get(LINKS, params={"target_url": TARGET})

    assert response.status_code == 405
    assert await db_session.scalar(count_links) == 0
