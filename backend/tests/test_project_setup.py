"""Tests for TINY-111: repository, Python 3.13 and the first test."""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

from fastapi import FastAPI
from packaging.specifiers import SpecifierSet

BACKEND = Path(__file__).resolve().parents[1]


def test_tests_run_on_python_3_13():
    """AC1"""
    assert sys.version_info[:2] == (3, 13)


def test_python_version_file_pins_3_13():
    """AC1, interface contract"""
    pinned = (BACKEND / ".python-version").read_text(encoding="utf-8")

    assert "3.13" in pinned


def test_pyproject_allows_python_3_13_and_nothing_older():
    """AC1, interface contract"""
    pyproject = tomllib.loads((BACKEND / "pyproject.toml").read_text(encoding="utf-8"))

    allowed = SpecifierSet(pyproject["project"]["requires-python"])

    assert "3.13.0" in allowed
    assert "3.12.99" not in allowed


def test_app_is_a_fastapi_instance():
    """AC2"""
    from app.main import app

    assert isinstance(app, FastAPI)


def test_pytest_finds_the_app_without_pythonpath():
    """AC3: run the test above in a new process that has no PYTHONPATH."""
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    one_test = "tests/test_project_setup.py::test_app_is_a_fastapi_instance"

    # -P stops Python from adding the current folder to its search path. That is
    # also what happens with the plain "pytest" command.
    result = subprocess.run(
        [sys.executable, "-P", "-m", "pytest", "-p", "no:cacheprovider", one_test],
        cwd=BACKEND,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
