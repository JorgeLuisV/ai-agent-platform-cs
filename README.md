# Multi-Tenant AI Customer Agent

A Python/FastAPI backend being built incrementally for a multi-business customer
service agent. **Phase 0 only:** a reproducible application skeleton with a
liveness endpoint, environment configuration, Docker, lint and initial tests.
There is no chat, LLM, database, RAG, transaction or WhatsApp integration yet.

Scope and phase status live in the
[project proposal](docs/propuesta_agente_ia_multiempresa_whatsapp.md#11-plan-incremental-de-implementación).
Implementation progress and evidence live in the
[ODD logbook](odd/tasks/phase-0-preparation.md).

## Run locally — Windows PowerShell

Prerequisites: Python 3.11 (`py -3.11`) and an internet connection for the first
dependency installation. No API keys, AWS account or paid service is needed.

From the repository root:

```powershell
py -3.11 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements-dev.txt
& $python -m pip check
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Using the executable directly avoids shell activation and the Windows Store
`python` alias. Stop the server with Ctrl+C.

In another terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response: `{"status":"ok"}`. API documentation is at
<http://127.0.0.1:8000/docs>; the schema is at
<http://127.0.0.1:8000/openapi.json>. `/health` reports process liveness only,
not readiness of external services.

## Configuration

| Variable | Default | Used by |
|---|---|---|
| `APP_NAME` | `Multi-Tenant AI Customer Agent` | API title in OpenAPI |
| `APP_PORT` | `8000` | Compose host port; container port remains 8000 |

For a local process, set environment variables before starting Uvicorn:

```powershell
$env:APP_NAME = "Preparation Demo"
```

The local application does not load `.env` files. Compose reads its variables
from the shell or a root `.env` file. Example content (no credentials):

```dotenv
APP_NAME=Multi-Tenant AI Customer Agent
APP_PORT=8000
```

Do not commit secrets or customer data. `.env` files are ignored by Git.
The root `.env.example` contains the non-sensitive example above. Local OpenCode
configuration grants only `gentle-orchestrator` read access to that exact filename
in this project; it does not grant write access or access to real `.env` files.

## Run with Docker

Prerequisite: a running Docker engine with Compose.

```powershell
docker compose config --quiet
docker compose up --build --wait --wait-timeout 60
```

The API is bound to `127.0.0.1:8000`, not to every host interface.
The container runs as UID/GID 10001 and includes runtime dependencies only.
The healthcheck calls `/health`; no database or cloud emulator is needed yet.

Stop and remove this Compose project's containers and network:

```powershell
docker compose down
```

Python dependencies, including transitives, are pinned in `requirements.txt`
and `requirements-dev.txt`. The `python:3.11-slim` base tag can receive patch
updates; this is not a byte-for-byte image lock. Dependency changes require
checking both Windows and the Linux container again.

## Checks

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m pip check
& $python -m ruff check --no-cache app tests
& $python -m ruff format --check --no-cache app tests
& $python -m pytest -q -p no:cacheprovider
```

The tests assert the HTTP status, JSON response, documented health route and
environment-configured API title. No external service is mocked or contacted.
Critical ownership, confirmation and idempotency rules do not exist in phase 0;
their mutation and persistence tests belong to the phases that introduce them.

### Observed verification — 2026-12-07

| Check | Result |
|---|---|
| Fresh Python 3.11.9 venv, install `requirements-dev.txt` | Exit 0 |
| `pip check` | No broken requirements |
| Ruff lint and format check | Passed; 3 Python files already formatted |
| Full pytest suite | 3 passed, 1 deprecation warning |
| Real Uvicorn process, health / OpenAPI / docs | HTTP 200; custom `APP_NAME` applied |
| Docker build and startup | Healthy; Python 3.11.18, UID 10001; health / OpenAPI / docs HTTP 200 |
| Independent environment verification | Own HTTP probes and dependency/Compose checks passed |
| `.env.example` | Native tool read verified both values; explicit Compose environment-file validation passed |
| Native review | Approved implementation candidate, no findings; exact acknowledgement completed |

Verification used an external temporary venv rather than a pre-existing
development environment, with host ports 18082 (local) and 18081 (Docker).
The test client emits a Starlette warning recommending `httpx2` instead of
`httpx`; it is not suppressed and did not fail the checks.
The reviewed implementation is commit `9fc3112`; its tree exactly matches the
immutable reviewed candidate. Subsequent closure edits only update documentation
and phase status. Native review is informational and does not authorize publishing.

## Architecture boundary

`app/main.py` is the FastAPI entrypoint and application factory. There are no
domain rules requiring ports or business modules yet. Future use cases must
remain independent of HTTP, provider SDKs and database clients, as required by
the proposal. Preparation does not implement those future use cases.
