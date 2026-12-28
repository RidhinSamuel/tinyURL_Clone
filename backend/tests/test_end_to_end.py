"""Test for TINY-151: phase 1 from start to finish."""

import pytest


@pytest.mark.asyncio
async def test_created_short_url_leads_to_the_original_page(client):
    """AC1"""
    target_url = "https://example.com/some/long/path?x=1"

    created = await client.post("/api/v1/links", json={"target_url": target_url})
    assert created.status_code == 201
    opened = await client.get(created.json()["short_url"])

    assert opened.status_code == 302
    assert opened.headers["Location"] == target_url
    assert opened.headers["Cache-Control"] == "no-store"
