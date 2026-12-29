# TinyURL Clone backend

FastAPI backend for the URL shortener. It needs [uv](https://docs.astral.sh/uv/), which also installs Python 3.13.

All commands run from this folder.

## Install

```bash
uv sync
```

## Run the app

```bash
uv run fastapi dev app/main.py
```

The API documentation is then at <http://127.0.0.1:8000/docs>.

## Run the tests

```bash
uv run pytest tests/test_project_setup.py
```
