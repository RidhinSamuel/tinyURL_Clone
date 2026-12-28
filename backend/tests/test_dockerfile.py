"""Tests for TINY-212: Docker image for the backend.

These tests read backend/Dockerfile and backend/.dockerignore as text. They do
not build the image and do not need Docker.
"""

import glob
import json
import re
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
DOCKERFILE = BACKEND / "Dockerfile"
DOCKERIGNORE = BACKEND / ".dockerignore"


# --- Helpers that read the two files -----------------------------------------


def read_file(path):
    if not path.is_file():
        pytest.fail(f"backend/{path.name} does not exist yet", pytrace=False)
    return path.read_text(encoding="utf-8")


def read_instructions(dockerfile_text):
    """Return a list such as [("FROM", "python"), ("USER", "someone")].

    Comments and empty lines are left out. Lines that end with a backslash are
    joined with the next line. The instruction names become uppercase.
    """
    instructions = []
    unfinished = ""
    for line in dockerfile_text.splitlines():
        line = line.strip()
        if line == "" or line.startswith("#"):
            continue
        if line.endswith("\\"):
            unfinished += line[:-1] + " "
            continue
        name, *value = (unfinished + line).split(maxsplit=1)
        instructions.append((name.upper(), "".join(value)))
        unfinished = ""
    return instructions


def fill_in_arguments(value, arguments):
    """Replace $NAME and ${NAME} with the default from an ARG line."""

    def default_or_unchanged(match):
        return arguments.get(match.group(1), match.group(0))

    return re.sub(r"\$\{?(\w+)\}?", default_or_unchanged, value)


def read_final_stage():
    """Return the base image of the final stage, and the stage's instructions.

    Each FROM starts a new stage. If the final stage is built on an earlier one
    (FROM base), the base image is the image of that earlier stage.
    """
    arguments = {}
    image_of_stage = {}
    base_image = ""
    final_stage = []

    for name, value in read_instructions(read_file(DOCKERFILE)):
        value = fill_in_arguments(value, arguments)
        if name == "ARG" and "=" in value:
            argument, _, default = value.partition("=")
            arguments[argument.strip()] = default.strip().strip("\"'")
        elif name == "FROM":
            # FROM [--platform=...] image [AS name]
            words = [word for word in value.split() if not word.startswith("--")]
            base_image = image_of_stage.get(words[0].lower(), words[0])
            if len(words) == 3:
                image_of_stage[words[2].lower()] = base_image
            final_stage = []
        else:
            final_stage.append((name, value))

    return base_image, final_stage


def last_value(instructions, wanted):
    """Return the last value of an instruction. Only the last one counts."""
    values = [value for name, value in instructions if name == wanted]
    return values[-1] if values else None


def is_ignored(path):
    """Decide like Docker does whether .dockerignore excludes a path.

    The last matching pattern wins, and a pattern that starts with ! includes
    the path again. A pattern that matches a folder also covers its contents.
    Patterns start at the top folder, so "name" does not match "folder/name".
    """
    parts = path.split("/")
    path_and_folders = ["/".join(parts[: n + 1]) for n in range(len(parts))]

    ignored = False
    for line in read_file(DOCKERIGNORE).splitlines():
        line = line.strip()
        if line == "" or line.startswith("#"):
            continue
        includes_again = line.startswith("!")
        pattern = line.removeprefix("!").removeprefix("./").strip("/")
        expression = glob.translate(
            pattern, recursive=True, include_hidden=True, seps="/"
        )
        if any(re.match(expression, item) for item in path_and_folders):
            ignored = not includes_again
    return ignored


# --- Tests -------------------------------------------------------------------


def test_final_image_is_slim_python_3_13():
    """AC2"""
    base_image, _ = read_final_stage()

    assert re.search(r"python:?3\.13(?!\d)", base_image), base_image
    assert "slim" in base_image


def test_final_stage_runs_as_an_ordinary_user():
    """AC2"""
    _, instructions = read_final_stage()

    user = last_value(instructions, "USER")

    assert user is not None, "The final stage has no USER instruction"
    # USER can also name a group, as in user:group.
    assert user.split(":")[0] not in ("root", "0")


def test_start_command_is_a_json_list():
    """AC2: CMD ["program", "argument"] is the exec form."""
    _, instructions = read_final_stage()

    command = last_value(instructions, "CMD")

    assert command is not None, "The final stage has no CMD instruction"
    try:
        words = json.loads(command)
    except json.JSONDecodeError:
        pytest.fail(f"CMD is not a JSON list: {command}", pytrace=False)
    assert isinstance(words, list)
    assert len(words) > 0


def test_there_is_no_entrypoint():
    """AC2"""
    _, instructions = read_final_stage()

    assert last_value(instructions, "ENTRYPOINT") is None


@pytest.mark.parametrize(
    "path",
    [
        ".venv/pyvenv.cfg",
        "tests/test_base62.py",
        ".env",
        "app/__pycache__/main.cpython-313.pyc",
    ],
)
def test_dockerignore_excludes(path):
    """Interface contract"""
    assert is_ignored(path), f".dockerignore does not exclude {path}"
