# Multi-Tenant AI Customer Agent

A Python/FastAPI backend for learning how to build configurable, multi-business
AI customer service agents. Development follows Organic Driven Development (ODD),
starting locally with Docker and a chat simulator before WhatsApp integration.

> [!NOTE]
> **Phase 0 — Preparation is complete.** Docker is the development and test
> environment. The application currently provides a
> liveness endpoint, environment configuration, Docker, lint and initial tests.
> Chat, LLMs, databases, RAG, transactions and WhatsApp are not implemented yet.

Scope and phase status live in the
[project proposal](docs/propuesta_agente_ia_multiempresa_whatsapp.md#11-plan-incremental-de-implementación).
The [Docker workflow logbook](odd/tasks/docker-development-workflow.md) records
the current update; the [original phase-0 logbook](odd/tasks/phase-0-preparation.md)
preserves the earlier implementation and verification.

## Development

Prerequisites: a running Docker engine with Compose and an internet connection
for the first image build. No host Python installation, API keys, AWS account or
paid service is needed.

From the repository root:

```powershell
# Validate the development configuration.
docker compose -f docker-compose.yml -f docker-compose.dev.yml config --quiet

# Build and start development; wait for health checks.
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build --wait --wait-timeout 60
```

Open <http://127.0.0.1:8000/health> to check the running application, or use the
[API documentation](http://127.0.0.1:8000/docs).

Edit `app/` and `tests/` in your editor. The container reads those directories and
`pyproject.toml` through narrow, read-only bind mounts; it does not mount the whole
repository or your environment files. Python changes under `app/` trigger
Uvicorn's polling reload without rebuilding the image. Tests and configuration
changes are picked up when their commands run again.

The development image includes the existing pinned test/lint tools and runs as
UID/GID 10001. Tool caches stay inside the container, not in the repository.
Rebuild with the startup command after changing requirements or the Dockerfile.

Stop and remove the development containers and network:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
```

## Verify the runtime image

This checks packaging, not a second development environment. Stop the development
service first, then build the default runtime target:

```powershell
# Validate the runtime configuration.
docker compose config --quiet

# Build and start runtime; wait for health checks.
docker compose up --build --wait --wait-timeout 60
```

The runtime image contains only application/runtime dependencies: no pytest,
Ruff, source mounts or automatic reload. It runs as UID/GID 10001 and publishes
only on loopback. Check the endpoints below, then stop it:

```powershell
docker compose down
```

Both configurations use host port 8000 by default; do not run them concurrently
on that port. There is no need to rerun the entire suite in native Windows Python.

## API

With the development or runtime service running, check the API:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response: `{"status":"ok"}`.

| Endpoint | Purpose |
|---|---|
| [`GET /health`](http://127.0.0.1:8000/health) | Process liveness; returns HTTP 200 and `{"status":"ok"}` |
| [`GET /docs`](http://127.0.0.1:8000/docs) | Interactive API documentation |
| [`GET /openapi.json`](http://127.0.0.1:8000/openapi.json) | OpenAPI schema |

`/health` does not check readiness of external services. If you change the
Compose host port, use that port in these URLs.

## Configuration

| Variable | Default | Used by |
|---|---|---|
| `APP_NAME` | `Multi-Tenant AI Customer Agent` | API title in OpenAPI |
| `APP_PORT` | `8000` | Compose host port; container port remains 8000 |

Set variables before starting or recreating either Compose service:

```powershell
$env:APP_NAME = "Preparation Demo"
```

The application does not load `.env` files itself. Compose reads its variables
from the shell or a root `.env` file. Use [`.env.example`](.env.example) as the
template if you create a local `.env`:

```dotenv
APP_NAME=Multi-Tenant AI Customer Agent
APP_PORT=8000
```

After changing `.env` or shell variables, apply the new configuration from the
repository root in your host terminal:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --wait
```

Compose recreates the development container when its configuration changes.
Restarting the existing container or reloading Python does not update its
environment variables. No image rebuild is needed for these changes.
Shell variables take precedence over `.env` values.

Check the application title, then refresh `/docs`:

```powershell
(Invoke-RestMethod http://127.0.0.1:8000/openapi.json).info.title
```

The result should match `APP_NAME`. Use your configured `APP_PORT` in the URL
if it differs from 8000. `/health` reports liveness, not the application title.

> [!WARNING]
> Never commit secrets or customer data. Keep `.env.example` limited to
> non-sensitive example values; local `.env` files are ignored by Git.

The [project-local OpenCode configuration](.opencode/opencode.json) adds only
`gentle-orchestrator` read access to the exact `.env.example` filename. It adds
neither write permissions nor rules for real `.env` files.

Python dependencies, including transitives, are pinned in
[`requirements.txt`](requirements.txt) and
[`requirements-dev.txt`](requirements-dev.txt). The `python:3.11-slim` base tag
can receive patch updates; this is not a byte-for-byte image lock. Dependency
changes require checking the development image and smoke-testing the rebuilt
runtime image.

## Checks

Run these commands in your host terminal (PowerShell on Windows), from the
repository root, with the development container running. Each command uses
`exec` to run its check inside the `api` container; do not enter a container shell.

```powershell
# Check dependency compatibility.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m pip check

# Run tests.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m pytest -q

# Check lint rules.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m ruff check app tests

# Check code formatting.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m ruff format --check app tests
```

The format command checks without rewriting the read-only source mounts. Edit
files through your host editor. No Docker socket or privileged container is used.

The tests assert the HTTP status, JSON response, documented health route and
environment-configured API title. No external service is mocked or contacted.
Critical ownership, confirmation and idempotency rules do not exist in phase 0;
their mutation and persistence tests belong to the phases that introduce them.

> [!NOTE]
> **Known test warning:** Starlette recommends `httpx2` instead of `httpx` for
> its test client. The deprecation warning is not suppressed and did not fail
> the recorded checks. `pip check` also emitted a non-failing cache-permission
> warning.

### Docker workflow verification

Recorded Docker checks passed: dependency validation, all 3 tests, Ruff lint and
format checks, live reload without rebuilding, and runtime startup/packaging
checks. These are recorded results, not a live CI status.

Detailed results and history are available in the
[Docker workflow logbook](odd/tasks/docker-development-workflow.md) and the
[original phase-0 logbook](odd/tasks/phase-0-preparation.md).

## Architecture boundary

`app/main.py` is the FastAPI entrypoint and application factory. There are no
domain rules requiring ports or business modules yet. Future use cases must
remain independent of HTTP, provider SDKs and database clients, as required by
the proposal. Preparation does not implement those future use cases.
