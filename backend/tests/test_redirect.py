"""Tests for TINY-142: redirect a short link.

Links are stored directly in the database and not through the API. If creating
links breaks, these tests still show whether redirecting works.
"""

import ast
from pathlib import Path

import pytest

from app.models import Link

REDIRECTS_FILE = Path(__file__).resolve().parents[1] / "app" / "redirects.py"
TARGET = "https://example.com/some/page?x=1&y=two#part"


async def store_link(db_session, code, target_url=TARGET):
    link = Link(code=code, target_url=target_url)
    db_session.add(link)
    await db_session.commit()
    return link


@pytest.mark.asyncio
async def test_known_code_redirects_to_the_target(client, db_session):
    """AC1"""
    await store_link(db_session, "abc")

    response = await client.get("/abc")

    assert response.status_code == 302
    assert response.headers["Location"] == TARGET


@pytest.mark.asyncio
async def test_redirect_must_not_be_cached(client, db_session):
    """AC2"""
    await store_link(db_session, "abc")

    response = await client.get("/abc")

    assert response.headers.get("Cache-Control") == "no-store"


@pytest.mark.asyncio
async def test_unknown_code_is_not_found(client):
    """AC3"""
    response = await client.get("/zzz")

    assert response.status_code == 404
    assert "Location" not in response.headers


@pytest.mark.asyncio
async def test_upper_and_lower_case_are_different_codes(client, db_session):
    """AC4"""
    await store_link(db_session, "aB", "https://example.com/first")
    await store_link(db_session, "Ab", "https://example.com/second")

    first = await client.get("/aB")
    second = await client.get("/Ab")
    neither = await client.get("/AB")

    assert first.headers.get("Location") == "https://example.com/first"
    assert second.headers.get("Location") == "https://example.com/second"
    assert neither.status_code == 404


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "code",
    [
        pytest.param("my-own_code", id="hyphen and underscore"),
        pytest.param("Zz9", id="letters and digits"),
        pytest.param("a" * 30, id="30 characters"),
    ],
)
async def test_link_is_found_by_its_stored_code(client, db_session, code):
    """AC5: none of these codes is the Base62 text of the link's id."""
    await store_link(db_session, code)

    response = await client.get(f"/{code}")

    assert response.status_code == 302
    assert response.headers["Location"] == TARGET


@pytest.mark.asyncio
async def test_link_is_not_found_by_its_id(client, db_session):
    """AC5: the id is internal, and no link has this code."""
    link = await store_link(db_session, "abc")

    response = await client.get(f"/{link.id}")

    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path",
    [
        pytest.param("/favicon.ico", id="dot"),
        pytest.param("/" + "a" * 31, id="31 letters"),
        pytest.param("/%00", id="zero byte"),
        pytest.param("/a%20b", id="space"),
    ],
)
async def test_text_that_cannot_be_a_code_is_not_found(client, path):
    """AC6"""
    response = await client.get(path)

    assert response.status_code == 404
    assert "Location" not in response.headers


@pytest.mark.asyncio
@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
async def test_fastapi_pages_still_work(client, path):
    """AC7, and /redoc from the interface contract"""
    response = await client.get(path)

    assert response.status_code == 200


def test_redirects_module_does_not_import_the_model():
    """AC8: read the import lines of redirects.py without running the file."""
    tree = ast.parse(REDIRECTS_FILE.read_text(encoding="utf-8"))
    imported = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            # import app.models
            imported.update(name.name for name in node.names)
        elif isinstance(node, ast.ImportFrom):
            # from app.models import Link, or from .models import Link
            module = node.module or ""
            if node.level > 0:
                module = f"app.{module}".rstrip(".")
            imported.add(module)
            imported.update(f"{module}.{name.name}" for name in node.names)

    assert "app.models" not in imported
    assert "app.links.Link" not in imported
