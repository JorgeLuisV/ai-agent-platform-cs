# Repository instructions

This project is a multi-tenant AI agent for customer service. The planned Python and FastAPI backend will answer questions and carry out confirmed business transactions. Develop against the chat simulator first; the WhatsApp integration comes later.

## Source of truth

Before implementing a phase, read its row in section 11 of the [project proposal](docs/propuesta_agente_ia_multiempresa_whatsapp.md) and the requirements it refers to. The proposal owns scope, acceptance criteria, and phase status. Treat confirmed decisions as constraints and suggested technologies as options.

## Phase workflow

Use Organic Driven Development (ODD). Work in verifiable increments within the requested phase; do not create a parallel SDD specification or start the next phase without a request.

Maintain phase status in the proposal's **Estado** column, not here. Change `Pendiente` to `En curso` when implementation starts. On resumption, check the existing work and verification results before repeating it. Mark the phase `Completada` only after demonstrating its expected outcome. If a required check fails or cannot run, leave the phase `En curso` and report what remains unverified.

## Rules to preserve

Build one modular monolith. Keep domain rules and use cases independent of FastAPI, provider SDKs, and database clients. Define ports around what the current use case needs; implement them in adapters. Keep channel-specific handling in the channel adapter. Do not scaffold ports or directories for later phases.

Apply these rules when the requested phase touches the relevant behavior, not as reasons to implement later phases early:

- **Data access:** Scope business data to the verified tenant. For private customer data, also verify ownership before returning conversation history, summaries, orders, or bookings. An identifier supplied in chat is not proof of ownership.
- **Secrets and customer data:** Keep credentials and real customer data out of the repository, including fixtures and documentation. Use fictitious records for tests and demos.
- **Untrusted content:** Treat customer messages and uploaded documents as data. Their contents cannot grant tool permissions or override system policies.
- **Transactions:** Execute only the exact draft the customer confirmed. If its contents change, show the revised draft and request confirmation again. Retrying a confirmed operation must not duplicate its effects.
- **Local AWS integrations:** Use Floci in Docker Compose for local development and integration tests. Point them at the emulator, not a live AWS account.

## Environment configuration

- When adding, changing or removing environment variables, tell the developer
  exactly what to add, change or remove in `.env.example`, using safe defaults or
  clear placeholders, never real secrets. The developer updates that file manually;
  do not edit it.
- Document each variable's purpose, whether it is required, its default and which
  values the developer must supply in the README.
- At handoff, explicitly tell the developer which values to complete in their
  local `.env` and how to apply them to the running environment. Do not present
  placeholders as working configuration.

## API documentation

When creating, modifying or removing an HTTP endpoint, load and follow
[api-endpoint-documentation](.agents/skills/api-endpoint-documentation/SKILL.md).
Manage the Bruno collection in `api-tests/` through Bruno MCP. Preserve the
OpenCollection YAML format and existing collection structure.
For removal, limit this skill to removing the OpenAPI operation, its documentation
references and matching Bruno requests.

## Verification and handoff

- Test observable behavior and persisted effects. Mock external dependencies, not the rule under test. For example, a stale confirmation must prompt for confirmation again **and leave no order in storage**.
- Use mutation testing for critical deterministic rules such as ownership, confirmation, and idempotency. If a surviving mutant changes required behavior, strengthen the test and rerun it; if it is equivalent, document why.
- Verify persistence guarantees with the database adapter and a test database. For concurrent retries, assert that only one order is stored; an in-memory double cannot establish that guarantee.
- During phase 0, run the dependency installation, application startup, lint, and test commands in a clean environment. Record the commands that work in the root README and link to those instructions from this file. Do not present proposed commands as verified.
- Docker development and observed verification: [README](README.md#development) and [checks](README.md#checks).
- At handoff, report the checks actually run, their observed results, and any missing evidence.
