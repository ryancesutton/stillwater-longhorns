# Identity and Agentic Security — Meeting Overview

## Project closeout — November 30, 2026

Prerequisite learning objectives for the next capstone are complete; active work is moving there. This document retains historical implementation/test evidence, not a claim of completed production deployment or security mastery. See the [final checkpoint](checkpoint-summary.md) and [transition plan](post-demo-learning-plan.md).

VM project teardown completed November 30, as reported by Ry. Read-only checks confirmed SSH/Tailscale active, named project paths/accounts absent, and former site/DB ports no longer listening. Cross-VM app deployment and recovery were unfinished and are superseded by the capstone. Local/GitHub artifacts remain preserved; use the [runbook](deployment-runbook.md) for pending cleanup status.

Updated November 28, 2026. **I = identity/security authority; A = agentic behavior and action constraints.** Some controls serve both. Solid arrows show an implemented path within the stated environment; dashed arrows are explicitly pending deployment connections. These diagrams are not a claim of complete security.

## Working application — local Mac

```mermaid
flowchart TD
    Browser["Browser or terminal"] --> Request["I/A: Server validates game ID and request<br/>Browser additionally uses host, origin and request-token checks"]
    Request --> Orchestrator["A: Orchestrator controls execution<br/>Call, time, token and tool limits"]
    Orchestrator --> Research["A: Research model proposes a tool call<br/>No database credentials in model context"]
    Research --> Dispatch["A: Application allowlist and argument validation<br/>Only approved proposals are dispatched"]
    Dispatch --> MCP["A: MCP registers two bounded tools<br/>Strict input validation and parameterized queries"]
    MCP --> DB["I: MySQL authenticates MCP account<br/>SELECT on three approved views only"]
    DB --> Evidence["A: Application selects structured evidence<br/>Retrieved text has no instructional authority"]
    Evidence --> Writer["A: Writer receives evidence without tools<br/>No credentials in prompts"]
    Writer --> Output["A: Validate output structure and known references<br/>Does not prove factual correctness"]
    Output --> Result["Browser or terminal receives briefing"]
```

The browser's initial game-list request currently calls the bounded Python DB helper directly, using the MCP DB credential. Generation uses real MCP. Routing game-list retrieval through isolated MCP is required before the deployed web process can be described as having no database credential. Model roles are not separate OS identities. The request token is not human authentication; login is not implemented. Usage limits are not a hard dollar ceiling.

## Actual VM deployment — partial, independently checked boundaries

```mermaid
flowchart TD
    Admin["I: Ry uses SSH key for administrative login<br/>Sudo password remains a separate gate"]
    Admin --> Manager["I: Administrator-owned systemd definition<br/>Selects MCP user and runtime restrictions"]
    subgraph Smaug["Smaug: MCP installed, web app not deployed"]
        App["I: longhorns_app identity exists<br/>Full app process remains pending"]
        Socket["I: Unix socket owned by root<br/>App group may connect, ordinary ry denied"]
        Process["I: MCP runs as longhorns_mcp<br/>Actual UID, no-new-privileges and zero effective capabilities verified"]
        Code["I: Root-owned code and dependencies<br/>Runtime cannot normally modify installation"]
        Adapter["Unprivileged stdio adapter<br/>Forwards MCP bytes without changing identity"]
        App -. "Full app wiring pending" .-> Adapter
        Adapter --> Socket
        Socket --> Process
        Code --> Process
    end
    Manager --> Process
    Process -. "Cross-VM path and credential delivery pending" .-> Listener
    subgraph Rivendell["Rivendell: MySQL installed, dataset empty"]
        Listener["I: Published DB port is loopback-only<br/>No Smaug database access configured"]
        Database["I: MySQL accounts and grants tested<br/>Approved views readable, forbidden operations denied"]
        Secrets["I: Fresh root, MCP and import passwords<br/>Root-only host files, no values displayed"]
        Storage["Persistent Docker volume<br/>Backup and restore testing pending"]
        Listener --> Database
        Secrets --> Database
        Database --> Storage
    end
```

The adapter/socket route was tested with the deployment verification client executing as `longhorns_app`, not the full deployed web application. MCP starts on a permitted connection; an idle socket does not imply a continuously running MCP process. Root/sudo/Docker administrators retain privileged access. Docker authority is not granted to the app/MCP identities.

## What evidence supports the claims?

| Control | Concept | Evidence and limit |
|---|---|---|
| Separate Linux identities and file permissions | I: least privilege and process separation | Six dummy-file reads: own files allowed, cross-service and ordinary `ry` reads denied. Not a real-credential isolation test. |
| Managed MCP user and socket | I: controlled execution and local authorization | Real MCP discovery, actual process UID/restrictions, unknown tool rejection and ordinary `ry` socket denial passed on Smaug. |
| Database account/view grants | I: independent database authorization | On Rivendell, three approved empty-view reads passed; six forbidden MCP operations returned 1142. Import table reads passed; private read/DELETE/DDL denied. Import writes not yet tested there. |
| Tool checks and parameterization | A/I: bounded authority and SQL-injection resistance | Existing application tests and real MCP unknown-tool tests; parameters separate values from SQL syntax. Not protection against all malicious prose. |
| Selected writer evidence and no tools | A: reduced capability and context exposure | Local workflow tests; earlier sampled injection evaluation. Reference validity is not factual accuracy. |
| Usage bounds, timeouts and sanitized events | A: resource control and observability | Local implementation/tests. Not persistent per-user quotas, complete detection, or a guaranteed spending cap. |
| Root-only deployment password files | I: secret handling | Installer generated fresh credentials and reported successful authentication checks. Plaintext permission-protected files, not an encrypted vault. Rotation/restore untested. |

See [runbook](deployment-runbook.md), [threat model](deployment-threat-model.md), [credentials](credentials.md), and [historical agent evaluations](security-failure-checks.md).

## Deployment assistant — a separate trust boundary

Today, the assistant's SSH connections authenticate as `ry`; privileged deployment scripts are reviewed and executed by Ry through sudo. Human execution is a gate, but not proof that generated scripts are safe.

**Planned, not created:** a narrowly scoped automation identity distinct from `ry`, the app user and the MCP user. It should have only approved project deployment authority, no blanket sudo or rootful Docker control, no access to real customer data/runtime secrets unless explicitly necessary, and no ability to approve its own changes or edit its enforcement policy. Define target hosts/paths/actions and artifact approval before implementation. An allowlisted root wrapper must not accept arbitrary commands or agent-writable scripts as trusted input. Investigate short-lived credentials, approval-bound artifacts, audit attribution, revocation and negative permission tests. No pipeline/protected environment is configured yet.

A mature delivery pattern is agent proposal → independent checks/review → exact approved artifact → restricted deployment execution → monitoring/recovery. This is a proposed evolution, not current enterprise-grade assurance. Primary references: [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), [OWASP agent controls](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html), [deployment approval gates](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), and [short-lived workflow credentials](https://docs.github.com/en/actions/concepts/security/openid-connect).

## Next steps after the meeting review

1. Design/test the restricted Smaug-to-Rivendell DB path and MCP-only credential delivery.
2. Import archives and verify populated reads, repeatability and rollback on Rivendell.
3. Route the browser game-list path through isolated MCP, then deploy the app as its dedicated user.
4. Verify real secret boundaries, restart/recovery behavior, backup/restore and static-site preservation.
5. Design the narrow automation identity as a separate reviewed exercise; do not grant broad privileges as a shortcut.

Containerization remains an alternative. Email/password login with Google as an alternative is future work; neither human authentication nor per-user attribution is implemented. S3 and runtime alias research remain deferred.

Diagram source is prepared for Mermaid-enabled Markdown preview; automated rendering was not available in this session.
