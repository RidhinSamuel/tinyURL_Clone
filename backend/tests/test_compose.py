"""Tests for TINY-213: start everything with Compose.

The tests do not start any container. "docker compose config" reads the Compose
file, fills in the variables from .env.example and prints the result as JSON.
It needs the docker command, but Docker itself does not have to be running.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMPOSE_FILE = ROOT / "infra" / "compose" / "compose.yaml"
ENV_EXAMPLE = ROOT / "infra" / "compose" / ".env.example"

MEGABYTE = 1024 * 1024


@pytest.fixture(scope="module")
def compose_result():
    """Run "docker compose config" once for all tests in this file."""
    if shutil.which("docker") is None:
        pytest.fail(
            "The docker command was not found. Install Docker Desktop, then open "
            "a new terminal.",
            pytrace=False,
        )
    for path in (COMPOSE_FILE, ENV_EXAMPLE):
        if not path.is_file():
            pytest.fail(f"infra/compose/{path.name} does not exist", pytrace=False)

    # Variables of your terminal win over the file .env.example. Remove those
    # that the Compose file uses, so that the result is the same everywhere.
    used = re.findall(r"\$\{?(\w+)", COMPOSE_FILE.read_text(encoding="utf-8"))
    environment = {
        name: value
        for name, value in os.environ.items()
        if name not in used and not name.startswith("COMPOSE_")
    }

    return subprocess.run(
        [
            "docker",
            "compose",
            "--env-file",
            "infra/compose/.env.example",
            "-f",
            "infra/compose/compose.yaml",
            "config",
            "--format",
            "json",
        ],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )


@pytest.fixture
def config(compose_result):
    """Return Compose's resolved configuration as a dictionary."""
    if compose_result.returncode != 0:
        pytest.fail(
            f"docker compose config failed:\n{compose_result.stderr}", pytrace=False
        )
    return json.loads(compose_result.stdout)


def memory_limit(service):
    """Return the limit in bytes. Compose offers two places to write it."""
    limits = service.get("deploy", {}).get("resources", {}).get("limits", {})
    return int(service.get("mem_limit") or limits.get("memory") or 0)


def test_configuration_has_exactly_two_services(config):
    """AC1"""
    assert set(config["services"]) == {"app", "postgres"}


def test_env_example_lists_every_variable(config, compose_result):
    """AC1, interface contract: Compose warns about a variable without a value."""
    warnings = [
        line
        for line in compose_result.stderr.splitlines()
        if "variable is not set" in line
    ]

    assert warnings == []


def test_images_come_from_the_right_place(config):
    """Interface contract"""
    app_build_folder = Path(config["services"]["app"]["build"]["context"])

    assert app_build_folder.resolve() == ROOT / "backend"
    assert config["services"]["postgres"]["image"] == "postgres:17"


def test_app_receives_its_settings(config):
    """Interface contract"""
    environment = config["services"]["app"].get("environment", {})

    assert environment.get("DATABASE_URL")
    assert environment.get("BASE_URL")


@pytest.mark.parametrize(("service", "port"), [("app", 8000), ("postgres", 5432)])
def test_port_is_published_only_on_this_computer(config, service, port):
    """AC2, and the port numbers from the interface contract"""
    published = [
        (item.get("host_ip"), int(item.get("published", 0)), item["target"])
        for item in config["services"][service].get("ports", [])
    ]

    # (address on this computer, port on this computer, port in the container)
    assert published == [("127.0.0.1", port, port)]


@pytest.mark.parametrize(("service", "megabytes"), [("app", 128), ("postgres", 256)])
def test_memory_is_limited(config, service, megabytes):
    """AC3"""
    limit = memory_limit(config["services"][service])

    assert limit / MEGABYTE == megabytes


@pytest.mark.parametrize("service", ["app", "postgres"])
def test_service_has_a_health_check(config, service):
    """AC4"""
    healthcheck = config["services"][service].get("healthcheck", {})

    assert healthcheck.get("test"), f"{service} has no health check command"
    assert not healthcheck.get("disable")


def test_app_health_check_requests_the_health_endpoint(config):
    """AC4, interface contract"""
    command = config["services"]["app"].get("healthcheck", {}).get("test", [])

    assert "/internal/healthz" in " ".join(command)


def test_app_waits_until_postgres_is_healthy(config):
    """AC4"""
    depends_on = config["services"]["app"].get("depends_on", {})

    assert depends_on.get("postgres", {}).get("condition") == "service_healthy"


def test_postgres_data_is_on_the_named_volume(config):
    """AC5"""
    postgres = config["services"]["postgres"]

    named_volumes = {
        volume["source"]: volume["target"]
        for volume in postgres.get("volumes", [])
        if volume["type"] == "volume" and "source" in volume
    }

    assert "postgres_data" in config.get("volumes", {})
    assert "postgres_data" in named_volumes
    # The image postgres:17 keeps its data in this folder.
    assert named_volumes["postgres_data"] == "/var/lib/postgresql/data"


def test_compose_file_contains_no_password():
    """AC8, the part about compose.yaml. Passwords come from variables ($)."""
    if not COMPOSE_FILE.is_file():
        pytest.fail("infra/compose/compose.yaml does not exist", pytrace=False)
    lines = COMPOSE_FILE.read_text(encoding="utf-8").splitlines()
    text = "\n".join(line for line in lines if not line.strip().startswith("#"))
    # Shorten ${NAME}, ${NAME:?message} and similar forms to $NAME.
    text = re.sub(r"\$\{(\w+)[^}]*\}", r"$\1", text)

    # Find "POSTGRES_PASSWORD: value" and "scheme://user:value@host".
    passwords = re.findall(r"POSTGRES_PASSWORD[ \t]*[:=][ \t]*[\"']?(\S+)", text)
    passwords += re.findall(r"://[^\s:/@]+:([^\s@]+)@", text)

    written_out = [password for password in passwords if not password.startswith("$")]
    assert written_out == []
