# Phase 1 — Agent core
Objective: implement only phase 1. Branch: `feat/phase-1-agent-core`; baseline: `b3b73ad056513551b21747f6892ac9afb03f6048`.
Delivery: ask-on-risk; forecast ~650 authored lines, one cohesive agent delivery. Runner: Docker Compose, pytest, Ruff.

## Specs

- **S1:** “Quiero que implementes únicamente la fase 1 (Núcleo del agente
  ) de docs/propuesta_agente_ia_multiempresa_whatsapp.md usando ODD, no SDD. Lee la propuesta y revisa el estado actual del repositorio (codegraph, engram, código) antes de modificarlo.” Phase scope: “Chat con una herramienta real”; “SDK LLM, *tool calling*, `get_product_availability`, validación, pruebas con dobles/mocks.” Implement a stateless HTTP chat, a provider port, OpenAI adapter and a real read-only lookup of fictitious product availability. No later phases.
- **S2:** “Si la fase ya figura como «Completada», verifica la evidencia antes de repetir trabajo. Si está pendiente, márcala «En curso» al empezar.” Correction: “Fue error mío, me refería a que cuando termines la fase uno debes marcar esa fase como completada, no la fase 0.” Preserve phase 0. Leave phase 1 En curso if required evidence is missing.
- **S3:** “Tienes terminantemente prohibido que ejecutes o mandes a subagentes a ejecutar tareas o investigaciones sin definir bien el alcance y tiempo de estas. Delimita solo a lo que necesitas en un tiempo prudente para optimizar el consumo de tokens y tiempo de desarrollo. Es obligatorio que indiques en el chat el tiempo estimado para la tarea que tu o los subagentes realizarán.” “Si necesitas instalar nuevas dependencias indícalo explícitamente y explica por qué.”
- **S4:** “Cuando me presentes un problema o una decisión abierta es obligatorio que sigas la siguiente estructura:
     • Explica de forma clara y precisa el problema.
     • Analiza el problema desde diferentes perspectivas y dame las mejores propuestas de solución.
     • Cada propuesta de solución debe incluir sus trade-offs
     • Indica qué solución recomiendas y por qué”
  “Hazme las preguntas que necesites para afinar lo que harás, de una en una. Dame opciones de respuesta y la posibilidad de añadir la mía.”
- **S5:** “Cuando requieras validar el funcionamiento de la aplicación desde el punto de vista del cliente, o necesites revisar y validar el frontend, usa la skill de ego-browser (ego lite ya está instalado)”
- **S6:** “Al terminar,  Elabora un resumen de lo que has hecho, el objetivo es ayudarme a comprender cómo funciona lo implementado en la fase que acabamos de completar, tanto desde el punto de vista funcional como técnico.
  Explícame el documento con lenguaje técnico sencillo: frases cortas, una idea por oración, voz activa y sin adornos. Conserva todos los datos importantes. Si resumir implica perder información, prioriza la precisión. No expliques cosas obvias.”
- **S7:** Provider choice: “OpenAI”. Automated proof uses doubles, not paid API calls. Credentials and live provider execution are not authorized.

## Tasks

- **T1** [S1–S4,S7] inline; complete; commit `ce35168`. RED: missing core/SDK imports, then 3 malformed SDK regressions returned 500. GREEN: 38 tests pass after boundary validation. Risk: item 2 (tool allowlist and untrusted arguments), item 5 (SDK dependency). No writer trigger: parent implemented the cohesive behavior.
- **T2** [S1–S7] inline; complete; implementation/docs commit `ce35168`; passive closure follows. README, browser, final packaging, independent verification and native review done. Command workers for long builds only. S6 delivered in final chat.

## Log

### L1 — Original request

Quiero que implementes únicamente la fase 1 (Núcleo del agente
) de docs/propuesta_agente_ia_multiempresa_whatsapp.md usando ODD, no SDD. Lee la propuesta y revisa el estado actual del repositorio (codegraph, engram, código) antes de modificarlo.

Forma de trabajo:
- Si la fase ya figura como «Completada», verifica la evidencia antes de repetir trabajo. Si está pendiente, márcala «En curso» al empezar.
- Marca únicamente la fase 0 como «Completada» cuando hayas terminado con todo lo relacioinado a ella. Si alguna comprobación falla o no puede ejecutarse, déjala «En curso» e indica qué falta.
- Tienes terminantemente prohibido que ejecutes o mandes a subagentes a ejecutar tareas o investigaciones sin definir bien el alcance y tiempo de estas. Delimita solo a lo que necesitas en un tiempo prudente para optimizar el consumo de tokens y tiempo de desarrollo. Es obligatorio que indiques en el chat el tiempo estimado para la tarea que tu o los subagentes realizarán.
- Si necesitas instalar nuevas dependencias indícalo explícitamente y explica por qué.
- Cuando me presentes un problema o una decisión abierta es obligatorio que sigas la siguiente estructura:
   • Explica de forma clara y precisa el problema.
   • Analiza el problema desde diferentes perspectivas y dame las mejores propuestas de solución.
   • Cada propuesta de solución debe incluir sus trade-offs
   • Indica qué solución recomiendas y por qué
- Cuando requieras validar el funcionamiento de la aplicación desde el punto de vista del cliente, o necesites revisar y validar el frontend, usa la skill de ego-browser (ego lite ya está instalado)
- Hazme las preguntas que necesites para afinar lo que harás, de una en una. Dame opciones de respuesta y la posibilidad de añadir la mía.

Al terminar,  Elabora un resumen de lo que has hecho, el objetivo es ayudarme a comprender cómo funciona lo implementado en la fase que acabamos de completar, tanto desde el punto de vista funcional como técnico.
Explícame el documento con lenguaje técnico sencillo: frases cortas, una idea por oración, voz activa y sin adornos. Conserva todos los datos importantes. Si resumir implica perder información, prioriza la precisión. No expliques cosas obvias.

### L2 — Evidence and decisions (2026-12-10)

Read proposal, current source through CodeGraph, README, dependencies and Git.
Engram observation 716 records successful phase-0 checks; current phase 0 remains
Completada. Existing 3 tests cover health, OpenAPI/docs and environment title.
Preserve unrelated untracked `.agents/`, `.atl/`, `.codegraph/`, `skills-lock.json`.
User corrected completion target to phase 1 and chose OpenAI explicitly.
Bounded read-only exploration completed; parent spot-checked create_app source.
Implementation estimate 25–35 minutes, independent verification 5–8 minutes.
SDK installation announced. Official SDK docs and PyPI metadata consulted.
No live API use, credential reads, remote operations, or future-phase features.
Single stateless demo catalog is a phase-1 fixture, not tenant isolation or persistence.
Engram mirror created as observation 742; refresh at task transitions.

### L3 — Implementation and verification

Parent wrote the agent, HTTP/OpenAI adapters, real fictitious stock lookup,
tests, dependency pins and README inline. No writer delegated.
SDK 3.66.0 resolved in a disposable Python 3.11 container without upgrading
existing pins. First resolution command had PowerShell quoting failure; the
corrected stdin-script command succeeded. No host packages changed.
Initial image build passed; tests observed import-time RED for absent core/SDK.
Initial GREEN: 32 focused tests, 35 total tests, pip check and formatting passed.
One lint E501 was corrected; parent lint/format checks then passed.

Independent verifier derived 27 passing core/HTTP probes, a valid real-SDK
two-tool flow, and malformed-provider probes. It found one blocker: numeric/list
content or null arguments returned 500 instead of safe 502.
Parent added its 3 public-interface regressions and observed all 3 fail.
Adapter field-type validation fixed them: 3 focused and all 38 tests passed.
Final normalization was a no-op; Ruff lint/format passed on current source.
Independent blocker-only recheck passed all 4 probes, including valid two-tool
flow. No new sweep. Two scratch guard mutants (allowlist, exact argument shape)
were killed by existing public HTTP tests. No transaction/database rules exist.

Runtime image built and served health/OpenAPI 200 and unconfigured chat 503.
SDK import/version verified; pytest/Ruff absent from runtime.
Ego-browser opened actual Swagger UI on loopback 18081, enabled POST /chat,
submitted a fictitious availability request and displayed expected 503 with
safe missing-configuration message. Browser space and temporary container closed.
Temporary browser scripts removed. Verifier scratch existed only in --rm
containers, which removed it on exit. No live OpenAI call was authorized/run.
Provider behavior is verified through the actual installed SDK and mock HTTP;
live model quality, account access and paid execution are not claimed.

Prior health/docs/custom title tests remain green. No existing CLI options
changed, so the CLI differential check does not apply.
Current unit is ~822 authored changed lines including verbatim ODD tracking,
tests and docs. Keep the cohesive model→tool→reply behavior together instead
of splitting non-working code/tests/docs commits to meet the advisory heuristic.
No publishing requested; ask-on-risk delivery strategy remains unused.
Rollback boundary: remove only phase-1 agent/adapters/tests and restore wiring,
dependency additions, Compose variables and phase-1 documentation.
Remaining: final rebuilt packaging, local work-unit commit, native assessment
and any provider-issued candidate consent; final status and explanatory handoff.

### L4 — Final packaging

Final development/runtime image builds and pip check both passed.
Final runtime imports/routes passed; OpenAI 3.66.0 present, pytest/Ruff absent.
Real Uvicorn returned health/OpenAPI 200 and unconfigured chat 503, then shut down.
First harness expected exit 0 after intentional SIGTERM; corrected one setup
assertion to accept -15 with clean shutdown evidence, then probe passed.
No retained containers or repository scratch. pip cache warning is non-failing.
Parent spot checks: current-source Ruff lint/format and all 38 tests passed.
All implementation checks are green. Native assessment/review remains pending.

### L5 — Native review and closure

Implementation unit: `ce35168a185f2efc821c7f76f17061d7a120a6b6`,
857 additions / 18 deletions (875 authored lines). No push/PR.
Initial assess/preflight required canonical untracked selection. Explicitly
excluded original unrelated assets using the returned inventory; no files lost.
Assessment: high / high_risk with item-2 escalation. START classified medium
and retained four selected lenses; neither result was downgraded by the parent.
User initially chose skip, interrupted its command before any output, then
requested a compact native question because raw commands hid the options.
The new single-select answer was “Revisar este cambio”.
Read-only STATUS confirmed unchanged target and no active review before grant.
Only the exact granted invocation completed; no successful decline is claimed.

Native lineage `review-cff67a4a83962419`, target
`sha256:b8c6f29aaa22a1811bb943a9711f5d17acdd36330b76af924b94a2b8c58eee03`.
Four immutable-tree lenses completed. Risk/resilience/readability: no findings.
Reliability: two WARNING advisories, not blockers:
- R3-001: add distinct-call-ID budget tests to independently pin the four-tool ceiling.
- R3-002: add configured get_agent wiring coverage for timeout/retries/endpoint/model.
These are later-work suggestions, not an open correction or a reason to rerun
this approved review. No native correction was requested.
Exact acknowledgement returned `gentle-ai.review-acknowledged/v1`,
action acknowledged, authority burned. No trailing STATUS.
Reviewed boundary advances to implementation commit ce35168.

Only passive status/evidence documentation changes follow the reviewed unit.
Phase 1 marked Completada; phase 0 remains Completada; phases 2–6 stay Pendiente.
All required deterministic checks passed. No required check remains failed or
pending. Live OpenAI/account/model-quality verification was not run, by design:
phase 1 explicitly calls for mocked provider tests. It is not claimed as proved.
Final handoff explains functional/technical flow, limitations, commands/results
and the two advisory coverage gaps. Engram mirror refreshed at closure.
