# Multi-Tenant AI Customer Agent

A Python/FastAPI backend for building configurable customer service agents.
Start with the local chat simulator: it connects OpenAI or Groq to a read-only product
availability tool backed by a fictitious catalog.

The current application is stateless and intended for local development. Tenant
isolation, persistence, RAG, transactions and WhatsApp are not implemented yet.
See the [project proposal](docs/propuesta_agente_ia_multiempresa_whatsapp.md#11-plan-incremental-de-implementación)
for scope and implementation status.

## Development

You need a running Docker engine with Compose and internet access for the first
build. No host Python installation or API key is needed to start the server or
run the deterministic tests. Interactive chat requires credentials for the selected
model provider.

### Start the development server

Run from the repository root in PowerShell:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml config --quiet
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build --wait --wait-timeout 60
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or check process liveness:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response: `{"status":"ok"}`. This does not check external services.
The examples use the default host port, `8000`; adjust URLs if you change it.

**Use both Compose files for development.** Plain `docker compose up` starts
the runtime configuration, which has no source mounts, reload or test tools.

### Apply changes during development

Edit files in your host editor. The development container mounts `app/`, `tests/`
and `pyproject.toml` read-only; it does not mount the whole repository or `.env`.

| Change | Action |
|---|---|
| Python files under `app/`, including OpenAPI metadata | Save, wait for automatic reload, then refresh Swagger UI. No rebuild |
| Tests or check settings in `pyproject.toml` | Rerun the relevant [check](#checks) |
| Dependencies or `Dockerfile` | Rerun the [startup command](#start-the-development-server) with `--build` |
| `.env` or shell variables | [Recreate the service](#configuration); Python reload is not enough |
| Compose definitions | Rerun the startup command with both files |

### Stop development

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
```

## Configuration

Compose reads variables from your host shell or a root `.env` file. Shell values
take precedence. The application does not load `.env` itself.
Use [`.env.example`](.env.example) as the template for your local file; never
commit credentials or real customer data.

| Variable | Purpose | Required | Default |
|---|---|---|---|
| `APP_NAME` | Application title in OpenAPI | No | `Multi-Tenant AI Customer Agent` |
| `APP_PORT` | Host port; container port stays `8000` | No | `8000` |
| `CHAT_PROVIDER` | Select `openai` or `groq` | No | `openai` |
| `OPENAI_API_KEY` | Credentials sent only to OpenAI | When using OpenAI chat; supply your own key | Unset |
| `OPENAI_MODEL` | OpenAI model supporting function tools | When using OpenAI chat; supply an accessible model ID | Unset |
| `GROQ_API_KEY` | Credentials sent only to Groq | When using Groq chat; supply your own key | Unset |
| `GROQ_MODEL` | Groq model: `openai/gpt-oss-20b` or `openai/gpt-oss-120b` | No | `openai/gpt-oss-20b` |
| `LLM_REASONING_EFFORT` | Optional override, validated for the selected provider/model | No | Blank: use the defaults below |

For Groq, create an account on [Groq Console](https://console.groq.com/), stay on
the Free plan if you do not want paid usage, and create a key under
[API Keys](https://console.groq.com/keys). In your **local `.env`**, set:

```dotenv
CHAT_PROVIDER=groq
GROQ_API_KEY=REPLACE_WITH_YOUR_REAL_GROQ_KEY
GROQ_MODEL=openai/gpt-oss-20b
LLM_REASONING_EFFORT=low
```

Replace the key placeholder before testing. Groq defaults to `low`; overrides
allow `low`, `medium` or `high`, not `none`. Higher effort can consume more output
tokens; the per-completion cap remains 512. Free-plan request and token limits
apply: one chat message can require multiple provider requests.

For OpenAI, set `CHAT_PROVIDER=openai` and supply `OPENAI_API_KEY` and
`OPENAI_MODEL`. GPT-6 Luna uses `none` and only permits that override. Other
OpenAI model IDs preserve their existing request settings and require the override
to remain blank. Clear `LLM_REASONING_EFFORT` when switching providers unless its
value is valid for the destination model.

Missing credentials or invalid provider/model/effort settings return HTTP 503
without contacting a provider. Health, API documentation and tests need no real
credentials. Endpoints are fixed per provider; credentials never fall back to
another provider.

After changing `.env` or shell variables, apply them from your host terminal:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --wait
```

Compose recreates the development container when its configuration changes.
No image rebuild is needed for environment-only changes. A Python reload or
restart of the existing container does not update its environment.

## Try the chat

With the development server running and provider configuration applied:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/chat `
  -ContentType "application/json" `
  -Body '{"message":"Check availability for laptop-demo."}'
```

You can also submit the JSON through **Try it out** on `POST /chat` in
[Swagger UI](http://127.0.0.1:8000/docs).

> [!WARNING]
> Chat sends messages and tool context to the selected provider. OpenAI usage
> requires API credit; Groq Free usage consumes its request/token allowance.
> Paid plans can incur charges.
> There is no authentication or per-user quota. Keep the service on loopback;
> do not expose it as a production service.

A successful response contains `reply` and `tools`, the actual lookups executed
by the backend. For a lookup of `laptop-demo`, the response can look like this;
the model's wording varies:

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

The fictitious catalog has `laptop-demo` (5 units) and `headset-demo` (out of
stock). Other IDs return `not_found`. Inspect `tools` for the authoritative
lookup result; the model's final wording is not a guarantee of factual accuracy.
Each message starts fresh, with no conversation history or stored effects.

## API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Process liveness: HTTP 200 and `{"status":"ok"}` |
| `POST /chat` | Stateless reply and read-only tool results |
| [`GET /docs`](http://127.0.0.1:8000/docs) | Interactive reference, request constraints, response schemas and error examples |
| [`GET /openapi.json`](http://127.0.0.1:8000/openapi.json) | OpenAPI schema |

Chat accepts only `message`: a nonblank string of at most 4,000 characters.
Errors use HTTP 422 for validation, 503 for missing provider configuration,
502 for provider/model/execution failures and 504 for provider timeouts.
See Swagger UI for the full contracts rather than duplicating them here.

## Checks

Run from your host terminal at the repository root, with the development
container running:

```powershell
# Dependency compatibility.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m pip check

# Deterministic tests; no provider calls or API credits.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m pytest -q

# Lint.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m ruff check app tests

# Formatting, without modifying files.
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec -T api python -m ruff format --check app tests
```

Tests replace the model/network, not the product availability rule. They do not
establish live model quality or access to your provider account.

## Verify the runtime image

This optional packaging check is separate from daily development.
Stop development first: both configurations share the same service and default
host port.

```powershell
docker compose config --quiet
docker compose up --build --wait --wait-timeout 60
```

Check `/health` and `/docs`, then stop runtime:

```powershell
docker compose down
```

The runtime image has no test/lint tools, source mounts or reload. Code changes
require rebuilding it. Return to the [development startup command](#start-the-development-server)
before editing the application.

## Architecture boundary

| File | Responsibility |
|---|---|
| `app/main.py` | Create the FastAPI application and connect routes |
| `app/chat_http.py` | Validate HTTP input, wire the provider and map errors |
| `app/model_settings.py` | Validate provider, credentials, model and reasoning configuration |
| `app/agent.py` | Model port, tool validation, demo lookup and bounded execution loop; no framework or provider SDK imports |
| `app/openai_adapter.py` | Translate agent messages to the OpenAI-compatible SDK |

Implementation decisions and historical verification results are recorded in the
[Docker workflow logbook](odd/tasks/docker-development-workflow.md),
[initial setup logbook](odd/tasks/phase-0-preparation.md) and
[agent core logbook](odd/tasks/phase-1-agent-core.md).
