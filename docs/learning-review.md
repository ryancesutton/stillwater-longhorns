# Periodic Knowledge Checks

## Project closeout — November 30, 2026

Prerequisite learning objectives for the next capstone are complete; active work is moving there. This document retains historical implementation/test evidence, not a claim of completed production deployment or security mastery. See the [final checkpoint](checkpoint-summary.md) and [transition plan](post-demo-learning-plan.md).

VM project teardown completed November 30, as reported by Ry. Read-only checks confirmed SSH/Tailscale active, named project paths/accounts absent, and former site/DB ports no longer listening. Cross-VM app deployment and recovery were unfinished and are superseded by the capstone. Local/GitHub artifacts remain preserved; use the [runbook](deployment-runbook.md) for pending cleanup status.

## Current checkpoint — November 28, 2026

The local web/terminal app remains on `main`; deployment work is on `feature/vm-deployment`. Smaug's separate MCP service, actual runtime UID/restrictions, socket-access checks and dummy-file isolation checks passed. Code/dependencies are root-owned. Rivendell now runs MySQL 8.4 in Docker with fresh root-only deployment credentials, schema/views/accounts and successful permitted/denied authorization checks on the empty database. Its published port is loopback-only; Smaug cannot yet use it.

Still pending: restricted cross-VM transport, MCP-only credential delivery, data import and importer write/rollback checks on Rivendell, game-list routing through MCP, full app service deployment, real-secret isolation and backup/restore. A narrowly scoped deployment-automation identity is planned, not created. Current assistant SSH access uses `ry`; privileged steps remain human-executed. See the [security diagrams and evidence](security-controls-overview.md), [runbook](deployment-runbook.md), and [threat model](deployment-threat-model.md). Earlier dated entries below are historical.

Use this as a standing learning plan for future project sessions. Start with one short recall question; use 3–5 questions at major checkpoints. Ask one at a time, wait for an answer, and explain corrections using the relevant code. Looking at code/docs is encouraged. Prefer project architecture, implementation and security over unrelated protocol details.

## Topics to Rotate Across the Whole Project

| Topic | Understanding to verify | Code / evidence |
|---|---|---|
| Data ingestion and normalization | Retrieval vs loading; paired strings, UTC dates, missing vs zero | fetch/normalize scripts; source-validation.md |
| Provenance and SHA-256 | Retrieval metadata vs import history; hash integrity vs authenticity; dirty code version limits | metadata files, ingestion_runs, import_data.py |
| Relational modeling | Internal vs CFBD IDs, primary/foreign/composite keys; what each constraint cannot enforce | schema-draft.sql |
| Transactions and upserts | All dataset writes commit together; failure history survives rollback; repeat imports vs repeated attempts | import_prepared, importer-review.md |
| SQL injection | Validation checks acceptable values; bound parameters separate values from SQL syntax | game_tools.py, import_data.py |
| Authentication and authorization | Who connects vs what they may do; successful and denied cases | permissions.md, permission check scripts |
| Views and definers | View definition chooses data; restricted definer supplies underlying reads; MCP still needs view grants | mcp-views.sql |
| Credentials and OS isolation | Cryptographic generation, file locations, rotation vs file replacement; same-user access limits | credentials.md |
| Docker/network boundaries | Persistent volumes, loopback vs all interfaces, host/container ports; grants are separate from network reachability | compose.yaml |
| MCP roles | Host, client, server and model; ordinary lookup functions work without MCP | mcp_server.py, check_mcp_tools.py |
| MCP transport | Stdio launches a subprocess using pipes; no MCP HTTP listener; MySQL separately uses TCP | StdioServerParameters |
| Tool boundaries | Discovery vs dispatch; schema validation, name allowlist, bounded results, query timeouts | game_tools.py, briefing.py |
| Model vs agent vs orchestrator | Same LLM can serve two roles; application owns dispatch and handoff | model_api.py, briefing.py |
| Evidence and generated text | Valid schema/citation ID does not establish factual support; acknowledge missing data | writer schema, model-review.md |
| Budgets and logging | Call/token/input limits, timeouts vs actual billing, sanitized events, provider retention | Budget, Audit, model-review.md |
| Security evidence | Planned vs implemented vs tested; fake-model success vs real behavior; behavioral refusal vs enforced denial | tests and checkpoint reports |

## Areas to Revisit After Today's Discussion

- Transaction boundaries: earlier team upserts also roll back if a later statistics write fails in the same transaction.
- Parameterization: legitimate apostrophes stay intact; values are safe from becoming SQL syntax because they are bound, not because validation declared them valid. JDBC PreparedStatement is the familiar analogy.
- Views: the SQL definition chooses exposed columns/query; the definer’s grants permit the underlying reads. Locking the definer prevents login, not view evaluation.
- MCP client exists already for integration tests; the production orchestrator now also contains a client. Live research/writer calls now participate; their access still comes from the application, not the model itself.
- Stdio/TCP/serialization: keep the conceptual distinctions recognizable without requiring wire-format memorization.
- Private file permissions distinguish OS users, not programs sharing the same user.

After the Monday demo, slow down and trace one game end-to-end, then have the learner make and verify a small change. Understanding remains a separate goal from reaching the demo milestone.

## November 1 Review Notes

- Ry correctly identified fixed tool queries and independent view grants as deletion barriers, and explained why missing yards must not become zero.
- Revisit environment minimization versus OS isolation: withholding environment secrets does not block same-user file access.
- A claim is one factual statement with an evidence reference. Our two-claim minimum was a presentation rule, not a security boundary; accepting one supported claim handles sparse data without padding. Empty output and unknown references still fail.
- Ask Ry to distinguish deterministic code checks, live behavior observed in one fixture, and separately tested database enforcement. A passing injection attempt is not proof against all attacks.
- The small Python-served web UI is now implemented on its separate branch; next is abbreviated review and rehearsal near Monday afternoon. Continue one-question-at-a-time reviews.

## UI and Identity Review Topics

- Alias versus identity: BYU and Brigham Young can select the same imported team without changing CFBD names or IDs. A name is not a unique database identifier.
- Context and ambiguity: OSU has one matching opponent in this schedule; UW has two. Ask Ry how the application should behave when coverage expands or a team is played twice.
- Reviewed source configuration versus runtime web access: researching a static map does not give the agent internet tools or write permission.
- Browser checks versus server enforcement: users can bypass JavaScript; Python must still validate IDs, origin/token, request shape and usage limits.
- Client rendering: use textContent for untrusted model/source strings; never treat them as executable HTML.
- Review the UI feedback history in [web-ui.md](web-ui.md). Ry’s visual approval and HTTP integration tests are separate evidence from automated browser testing, which was unavailable.

Nickname review: distinguish a school identity from its nickname and mascot character. Ask why Cowboys/Pokes and Cougars need clarification in the same schedule, why Cougs and Coogs are not automatically interchangeable, and why a reviewed alias source does not prove global uniqueness. Tests include future Washington State/Cougs ambiguity. Browser search is still a convenience layer; Python and database controls remain independent.

## Glass-to-Metal Review Follow-up

- Revisit the exact execution trigger: the external research model returns a structured function-call proposal; the orchestrator validates it and initiates `await tools.call_tool(...)`. Await waits for that initiated request's response; the model does not directly execute Python or call the writer.
- Two agent stages do not mean two API requests. The observed four-request path is list proposal → get-data proposal → research completion → writer output, with local MCP calls and results between model requests.
- Revisit grants versus views, local request token versus authentication, citation linkage versus factual support, and hashing versus correctness. Ry correctly explained rollback, missing versus zero, least privilege, timeout billing risk and excluding secrets from logs; precision at these boundaries remains a review focus.
- Import idempotency uses unique constraints and upserts, not a pre-insert existence check. Dataset identities remain stable while import history/provenance can change.
- Use [glass-to-metal-review.md](glass-to-metal-review.md) to follow one Alabama game and keep ingestion separate from the live request path. Diagrams, code links and the [presenter outline](demo-outline.md) are prepared; full rehearsal remains.

## Latest Review Progress

Completed a step-by-step live-generation walkthrough. Ry correctly explained server-side dataset membership checks, independent tool validation, restricted MCP identity, parameterized-query protection, tool results becoming model input, evidence-only writer context, and citation linkage versus correctness. Revisit the model → orchestrator → MCP trigger and multi-turn API calls in the next abbreviated pass. Runtime token lifecycle and authentication/authorization distinctions were explained with code.

The writer now requests broader use of available statistics; this changes output guidance rather than tool/database access. Ry reported the result was better. Preserve sparse-data behavior and distinguish the latest richer-output sample from earlier live security fixtures when discussing test evidence.

## Abbreviated Review and Guided Rehearsal

Completed another one-question-at-a-time pass and guided verbal rehearsal. Suggested phrasing is compiled in [demo-study-script.md](demo-study-script.md). Continue refining citation linkage versus approved source identity, SELECT grants versus view definitions, and repeated research API turns versus local MCP calls. Ry identified same-user secret access as the main OS-isolation limitation; remember that MySQL itself is already containerized, and containerization must be configured to provide the intended isolation.

Ry's post-demo priority is VM deployment and its security review, then exploration of live web-assisted alias checks, with further features deferred. This does not enable runtime web access or establish VM readiness. A continuous timed/browser rehearsal remains unverified.

## November 18 — Guided Review and Threat Modeling

Ry independently explained request flow, restricted grants, rollback, upserts (term idempotent needed recall), missing versus zero, provenance, generation abuse, aggregate budgets, timeout/retry costs, and compromised trusted machines. Reinforce agent roles versus OS/database identities, attribution, injection versus SQL parameterization, attack entry prerequisites versus downstream containment, and sanitized versus raw errors.

Use normal operation → possible abuse → control → observable test. Supply candidate attack mechanisms before assessing unfamiliar system knowledge. Proposed exercise: fake credential + intercepted HTTP transport; verify authentication header only, no prompt/body/log leakage, including error paths. Not implemented yet. See the [initial threat register](deployment-threat-model.md).


## November 21 — OS Runtime Isolation and AI-Assisted Review

- Ry correctly explained same-owner access and that systemd, not the relay, establishes MCP's identity. Explained UID/GID, process versus code file, Unix sockets, stdio adapter, rootful daemon authority, and root ownership versus runtime execution. Revisit with short scenarios; do not equate introduced terms with independent implementation mastery.
- Behavioral guidance may fail while validation/authorization successfully deny harm. Usage-limit failure requires exceeding the budget, not merely repeated denied requests within it.
- Review AI-generated changes by authority and consequence: what changed, what can it access/execute, what can leave, how is failure detected/reversed? Inspect privileged commands, credential flows, authorization, listeners, persistence and dependencies first. Model agreement is not independent proof; verify actual OS/DB/network outcomes.
- Keep changes small enough for Ry to understand sensitive authority before executing them. Explain unfamiliar mechanisms before asking attack-path questions. Avoid a firehose of new terminology.
- Mentor exercise: at requirements/coding/review/testing/deployment/operations stages, replace a human with an agent conceptually; identify delegated authority, untrusted inputs, independent approval/enforcement, attribution, containment and recovery. Do not let an agent approve its own consequential changes by default.
- Tentative interview target mid-February 2027. Agreed cadence roughly 3–4 sessions/week, generally 60–90 minutes, adjusted to work/family. Start with available time and build/review/interview intent; end with recap and next step. No hiring/readiness guarantee. S3/new features remain secondary to identity and agentic fundamentals.
- Next recall: who selects MCP's UID; why socket access does not confer its identity; why root-owned code does not execute as root; what the current deployment checks do and do not establish.


## November 28 — Review evidence and next drill

Independent answers: OS versus DB permission layers, root-owned code preventing runtime modification, DB SELECT grants blocking deletion, lack of cross-VM DB configuration, password-file changes alone not revoking DB access, agent tool validation, and dangers of giving a deployer broad sudo. Partial answers requiring clarification: socket messaging does not transfer UID/groups; dummy-file tests prove specific read denials rather than all forbidden operations; credentials are root-only and Smaug has not received them. Do not overstate mastery or infer answers to unasked/unfinished questions.

Brief meeting drill, one question at a time: (1) current deployed versus pending paths; (2) service identity versus DB identity and who enforces each; (3) malicious instruction followed but tool/DB action denied; (4) credential theft containment and existing sessions; (5) replacing a human deployer with an agent and independent approval/authority. Give feedback before the next question, with concise meeting-ready phrasing when helpful.

Revisit the agentic glossary through concrete cases: guidance, indirect injection, trust boundary, tool allowlist, excessive agency, confused deputy, exfiltration, approval gate, execution budget, sandboxing, defense in depth and scoped evaluations. Deployment-assistant authority is separate from app-agent authority; read the new [diagram overview](security-controls-overview.md). All are learning topics, not claims every control is implemented.
