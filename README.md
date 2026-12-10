# Multi-Tenant AI Customer Agent

A Python/FastAPI backend for learning how to build configurable, multi-business
AI customer service agents. Development follows Organic Driven Development (ODD),
starting locally with Docker and a chat simulator before WhatsApp integration.

> [!NOTE]
> **Phase 1 — Agent core is complete.** Docker is the development and test
> environment. The new stateless chat connects OpenAI to one read-only product
> availability tool. Databases, tenant isolation, RAG, conversation memory,
> transactions and WhatsApp remain outside this phase.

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
| [`POST /chat`](http://127.0.0.1:8000/docs) | Stateless message and observable tool results; requires provider configuration |

`/health` does not check readiness of external services. If you change the
Compose host port, use that port in these URLs.

## Configuration

| Variable | Default | Used by |
|---|---|---|
| `APP_NAME` | `Multi-Tenant AI Customer Agent` | API title in OpenAPI |
| `APP_PORT` | `8000` | Compose host port; container port remains 8000 |
| `OPENAI_API_KEY` | Unset | OpenAI SDK; `/chat` returns 503 without provider configuration |
| `OPENAI_MODEL` | Unset | Explicit choice of a Chat Completions model supporting function tools |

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

Tests preserve health, OpenAPI/docs and environment-configured API title behavior.
Agent tests substitute the model, not the availability rule. SDK integration tests
use a mock HTTP transport. No test contacts OpenAI or consumes API credits.
Ownership, transaction confirmation and idempotency do not exist in this phase;
their persistence tests belong to the phases that introduce them.

> [!NOTE]
> **Historical phase-0 warning:** Starlette recommended `httpx2` for its test
> client. Phase 1 includes `httpx2` through the OpenAI SDK; the final phase-1
> test run no longer emitted that warning. `pip check` can still emit a
> non-failing container cache-permission warning.

### Docker workflow verification

Recorded Docker checks passed: dependency validation, all 3 tests, Ruff lint and
format checks, live reload without rebuilding, and runtime startup/packaging
checks. These are recorded results, not a live CI status.

Detailed results and history are available in the
[Docker workflow logbook](odd/tasks/docker-development-workflow.md) and the
[original phase-0 logbook](odd/tasks/phase-0-preparation.md).

## Architecture boundary

`app/main.py` creates the FastAPI application and connects the chat router.
`app/chat_http.py` validates HTTP input and maps failures to HTTP responses.
`app/agent.py` owns the model port, message types, tool validation, availability
lookup and bounded execution loop. It imports no framework or provider SDK.
`app/openai_adapter.py` translates those messages to the OpenAI SDK.

## Phase 1: chat with a real tool

### Run a message

The test suite runs without credentials. Interactive chat requires your own
OpenAI API key and a tool-capable model available to your account. Set
`OPENAI_API_KEY` and `OPENAI_MODEL` in your host environment, then recreate the
Compose service using the development command above. Do not put keys in source
code, screenshots, test fixtures or shell commands committed to Git.
The application reads only those two settings; it does not load a local `.env`.
Compose forwards them to the container.

> [!WARNING]
> Real chat sends the message and tool context to OpenAI and can incur charges.
> The endpoint has no authentication or per-user quota yet. Keep it on loopback
> for local development. Do not expose it as a production service.

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/chat `
  -ContentType "application/json" `
  -Body '{"message":"Check availability for laptop-demo."}'
```

Alternatively, open `/docs`, expand `POST /chat`, select **Try it out**, and send
the same JSON. A successful response has this shape; the model's wording varies:

```json
{
  "reply": "There are 5 units available.",
  "tools": [
    {
      "name": "get_product_availability",
      "result": {
        "product_id": "laptop-demo",
        "status": "found",
        "available": true,
        "quantity": 5
      }
    }
  ]
}
```

### What executes

1. HTTP accepts one nonblank string, at most 4,000 characters. Extra fields are
   rejected. Clients cannot supply system messages, tools or authorization.
2. The agent sends server-owned instructions and the customer message to the model.
3. The model may request `get_product_availability` with one string `product_id`.
4. The backend checks the allowlist, call identifiers and exact argument shape.
   It queries the local fictitious catalog, not a model-generated stock value.
5. The agent returns the result to the model using the matching tool-call ID.
6. HTTP returns the final answer and the backend's actual tool results.

| Fictitious product | Quantity | Meaning |
|---|---|---|
| `laptop-demo` | 5 | Available |
| `headset-demo` | 0 | Known product, out of stock |
| Any other identifier | Not supplied | `not_found`, not an invented quantity |

The catalog is a fixed, single-business demo source. It is not a database, a
stock synchronization service, or multi-tenant isolation. The lookup is real
application logic; only the model/network are replaced during tests.

Each request starts fresh. Nothing persists between messages. The model can
answer a greeting without calling a tool. Prompts ask it to use the tool for
availability; prompts alone cannot guarantee factual final wording. Inspect
`tools` for the authoritative lookup result.

### Bounds and failures

Each message permits at most four model requests and four tool executions.
The SDK uses a 15-second request timeout, no automatic retries, and a 512-token
completion limit. The timeout bounds SDK operations, not the entire HTTP request.
Invalid tool names, malformed/extra arguments, duplicate call IDs, empty model
answers and exhausted execution limits fail closed. No write tools exist.

| HTTP status | Meaning |
|---|---|
| 200 | Final reply; `tools` lists executed lookups |
| 422 | Invalid customer request |
| 503 | Missing API key or model setting |
| 502 | Provider failure, invalid model output, or execution limit |
| 504 | Provider timeout |

Provider errors do not expose credentials, raw upstream bodies or customer
messages. Tool-result traces are returned only for successful requests. This
phase does not add persistent audit logs, account authentication, cost accounting,
or a live-provider evaluation dataset.

Implementation and observed checks: [phase-1 ODD logbook](odd/tasks/phase-1-agent-core.md).

Recorded phase-1 results: 38 tests passed; Ruff lint/format and both Docker
images' dependency checks passed. Runtime startup and Swagger submission through
ego-browser passed. Two selected guard mutants were killed. Independent
verification cleared the malformed-provider blocker. Native review was approved
and acknowledged, with two non-blocking test-coverage advisories recorded in the
logbook. No live OpenAI request was made; model quality and account access remain
unverified, separate from the deterministic phase-1 proof.
