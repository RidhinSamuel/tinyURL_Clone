"""Tests for TINY-131: settings from environment variables.

The fixture fresh_settings (in conftest.py) removes DATABASE_URL and BASE_URL
before each test. monkeypatch.setenv sets a variable for one test only.

No test connects to a database. The addresses below are only text.
"""

import pytest
from pydantic import ValidationError

from app.config.config import Settings, get_settings

EXAMPLE_URL = "postgresql+asyncpg://USER:PASSWORD@localhost:5432/tinyurl"
OTHER_URL = "postgresql+asyncpg://USER:PASSWORD@localhost:5432/other"

# Every test in this file uses fresh_settings, without naming it as a parameter.
pytestmark = pytest.mark.usefixtures("fresh_settings")


def test_database_url_comes_from_the_environment(monkeypatch):
    """AC1"""
    monkeypatch.setenv("DATABASE_URL", EXAMPLE_URL)

    settings = Settings()

    assert settings.database_url == EXAMPLE_URL


def test_missing_database_url_is_an_error_that_names_the_field():
    """AC2"""
    with pytest.raises(ValidationError) as error:
        Settings()

    assert "database_url" in str(error.value)


def test_base_url_has_a_default(monkeypatch):
    """AC3"""
    monkeypatch.setenv("DATABASE_URL", EXAMPLE_URL)

    settings = Settings()

    assert settings.base_url == "http://localhost:8000"


def test_base_url_comes_from_the_environment(monkeypatch):
    """AC4"""
    monkeypatch.setenv("DATABASE_URL", EXAMPLE_URL)
    monkeypatch.setenv("BASE_URL", "https://tiny.example")

    settings = Settings()

    assert settings.base_url == "https://tiny.example"


def test_get_settings_returns_the_same_object_each_time(monkeypatch):
    """AC5"""
    monkeypatch.setenv("DATABASE_URL", EXAMPLE_URL)

    first = get_settings()
    second = get_settings()

    assert first is second


def test_get_settings_reads_again_after_cache_clear(monkeypatch):
    """AC5"""
    monkeypatch.setenv("DATABASE_URL", EXAMPLE_URL)
    get_settings()

    monkeypatch.setenv("DATABASE_URL", OTHER_URL)
    get_settings.cache_clear()

    assert get_settings().database_url == OTHER_URL


@pytest.mark.parametrize("module", ["app.config.config", "app.main"])
def test_import_works_without_database_url(run_in_new_python, module):
    """AC6"""
    result = run_in_new_python(f"import {module}")

    assert result.returncode == 0, result.stderr


def test_env_file_is_not_read(monkeypatch, tmp_path):
    """AC7"""
    env_file = tmp_path / ".env"
    env_file.write_text(f"DATABASE_URL={EXAMPLE_URL}\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(ValidationError):
        Settings()
