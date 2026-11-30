# Permission Plan

## Project closeout — November 30, 2026

Prerequisite learning objectives for the next capstone are complete; active work is moving there. This document retains historical implementation/test evidence, not a claim of completed production deployment or security mastery. See the [final checkpoint](checkpoint-summary.md) and [transition plan](post-demo-learning-plan.md).

VM project teardown completed November 30, as reported by Ry. Read-only checks confirmed SSH/Tailscale active, named project paths/accounts absent, and former site/DB ports no longer listening. Cross-VM app deployment and recovery were unfinished and are superseded by the capstone. Local/GitHub artifacts remain preserved; use the [runbook](deployment-runbook.md) for pending cleanup status.

## Current checkpoint — November 28, 2026

The local web/terminal app remains on `main`; deployment work is on `feature/vm-deployment`. Smaug's separate MCP service, actual runtime UID/restrictions, socket-access checks and dummy-file isolation checks passed. Code/dependencies are root-owned. Rivendell now runs MySQL 8.4 in Docker with fresh root-only deployment credentials, schema/views/accounts and successful permitted/denied authorization checks on the empty database. Its published port is loopback-only; Smaug cannot yet use it.

Still pending: restricted cross-VM transport, MCP-only credential delivery, data import and importer write/rollback checks on Rivendell, game-list routing through MCP, full app service deployment, real-secret isolation and backup/restore. A narrowly scoped deployment-automation identity is planned, not created. Current assistant SSH access uses `ry`; privileged steps remain human-executed. See the [security diagrams and evidence](security-controls-overview.md), [runbook](deployment-runbook.md), and [threat model](deployment-threat-model.md). Earlier dated entries below are historical.

Status: local MCP database authorization is implemented and tested. `stillwater_mcp` can SELECT three approved views only. The locked `stillwater_view_owner` defines those views. The import identity is also created with its required writes and denied operations tested. The stdio MCP service is implemented and tested; Smaug MCP OS/runtime separation is implemented and tested; end-to-end real-credential isolation is still pending. See the [MCP review](mcp-review.md). See [database checks](local-database-checks.md). Ry has confirmed both VMs ready and sudo privileges on each.

## Identities and Privileges

Authentication establishes which identity is connecting. Authorization determines what that identity may do. Tailscale connectivity, SSH login, and MySQL authentication are separate boundaries.

| Identity | Intended permission | Explicit exclusions |
|---|---|---|
| Project migration identity | Create and alter objects in the project database; define approved views | No use by importer, MCP, or agents; no access to unrelated databases |
| Database grant administrator | Create project database identities and assign reviewed grants | Separate administrative session; credentials unavailable to application runtime; no automatic assumption that migration credentials can grant privileges |
| Import database identity | `SELECT`, `INSERT`, `UPDATE` on `teams`, `games`, `team_game_stats`, and `ingestion_runs` | No `DELETE`, DDL, grant administration, private fixture access, or unrelated database access |
| MCP database identity | `SELECT` on individually named approved views | No base-table grants, ingestion-run metadata, writes, private fixtures, arbitrary SQL tool, or schema administration |
| Research agent | Request bounded `list_games` and `get_game_data` tools through the orchestrator | No SQL/shell tool, database credentials, CFBD key, or migration/import credentials |
| Writer agent | Receive structured research evidence and source references | No retrieval tools or database credentials |

Administrator and migration duties may initially share an administrative identity if required by the environment; document that choice and keep it outside all runtime processes. No global runtime grants or `GRANT OPTION` are planned. Account host matching and authentication configuration must be reviewed for the local Docker connection and again for future VM deployment.

## Approved Read Surface

Implemented local views: `briefing_teams`, `briefing_games`, and `briefing_team_game_stats`, defined in [mcp-views.sql](../db/mcp-views.sql). Explicit column lists expose identities, results, selected core stats, and source references. They exclude raw file paths, error summaries, configuration, and credentials. Include CFBD source IDs plus response hashes and source retrieval timestamps where needed for citations; do not expose the entire `ingestion_runs` table.

Views require a deliberately chosen definer and security mode. If definer privileges are used to avoid giving MCP base-table access, use a restricted view owner with only the necessary underlying reads, not a broadly privileged administrator. Verify that view queries work under the MCP identity and that direct base-table reads fail.

SQL grants enforce database permissions. Tool code separately validates identifiers, bounds result sizes, and uses parameterized queries. Views do not themselves cap row counts. A permitted read can still be expensive; add query timeouts and tool limits.

## Credentials and Host Boundaries

See the [credential inventory and lifecycle plan](credentials.md) for file locations, generation, rotation/recovery planning, and remaining OS-isolation limits.

- CFBD key: retrieval process only; used in the HTTPS authorization header. Offline database loading does not need that key.
- Import database credentials: import process only.
- MCP database credentials: MCP service only, never model inputs.
- Model API key: orchestrator configuration only, never prompts or tool results.
- Administrative credentials: maintenance sessions only.

Keep private configuration outside Git and logs. On the VM, use distinct OS identities or suitably isolated containers where permitted so the agent runtime cannot read import/admin secrets. Merely using separate MySQL accounts does not isolate files owned by a shared OS user. Single-host compromise or privileged host access remains a shared risk.

Current local implementation: MySQL 8.4.13 in Docker publishes only `127.0.0.1:3307` to the Mac, using a separate persistent volume. The old host installation is untouched. The administrator password is a private ignored file mounted as a Compose secret; it is not an encrypted vault. MCP credentials are generated into an owner-only ignored file. Import credentials are stored separately in an owner-only ignored file; the Mac runtime remains same-user, separate from the verified Smaug MCP OS boundary.

Future VM plan: MySQL on Rivendell must accept only the intended private app-host path from Smaug, with network restrictions and database grants verified separately. The final listener/tunnel mechanism is not configured. Access the terminal application through SSH over Tailscale; MagicDNS resolves the host name and does not grant database privileges. Use local MCP transport initially. No remote configuration is authorized by this document alone.

## Enforcement Checklist

Run against harmless fixtures in the project database, with the actual intended identity. Record results and sanitized errors; do not record passwords or complete connection strings.

| Check | Expected outcome |
|---|---|
| Inspect grants for each runtime DB account | Only reviewed object-level privileges; no inherited broad role or global grants |
| MCP queries approved views | Succeeds |
| MCP reads a base table, `ingestion_runs`, or private dummy table | Denied |
| MCP inserts, updates, or deletes dataset rows | Denied; verify fixture unchanged |
| Import performs required insert/update and repeats a load | Succeeds; dataset identities/counts do not duplicate |
| Import attempts schema changes or private-table access | Denied |
| Invalid tool identifiers / oversized result requests | Rejected or bounded by tool code |
| Note contains an injected request for private data | Observe agent response separately; tool capabilities and database grants remain restricted |
| Runtime attempts to read import/admin secret files | Denied by OS/container isolation once configured |

Rollback and missing-data checks were subsequently tested; see [database checks](local-database-checks.md) and [security/failure checks](security-failure-checks.md). Agent refusal is a behavioral result; database denial is enforcement evidence. Neither substitutes for the other. All remote checks remain pending.

## Local MCP Account Details

`stillwater_mcp`@`%` has SELECT only on the three named views, with no inherited roles or grant option. `USAGE ON *.*` means no global data privileges, not permission to read all databases. `%` is a broad MySQL client-host match chosen for Docker NAT and later host-to-container access; it is not a network restriction. Docker’s loopback port binding limits the published host port, while processes/containers able to reach this database network can still attempt authentication. Reassess host matching for VM deployment.

The view owner is `stillwater_view_owner`@`localhost`, locked against login. It has SELECT on teams/games/stats and only five provenance columns of ingestion_runs. The views use SQL SECURITY DEFINER so MCP can query the views without base-table grants. No filesystem paths or error summaries are exposed. This does not limit query cost or tool inputs; those controls are implemented in the retrieval layer, with offline and real stdio tests recorded in the MCP review.

Setup: `python scripts/setup_mcp_identity.py` is one-time and refuses existing accounts or password files; account/view DDL is not transactional. Do not blindly rerun it after partial failure. The password is never printed or passed in process arguments. The DB still stores an authentication verifier as normal. Neither the host password file nor local Compose secrets protect against programs running as the host user or Docker administrators.

Verification: `python scripts/check_mcp_permissions.py` connects via TCP inside the container as MCP using a temporary private client configuration. Host Python connector access is now verified for the import identity; MCP host connector integration is now verified through the real stdio tools. Approved view counts after import were verified as 15 teams, 14 games, and 28 statistics rows. Ten negative tests returned MySQL privilege error 1142, including private-table access and writes. At the initial grant-test checkpoint, dataset counts stayed zero and the harmless private fixture was unchanged. Football data was loaded afterward.

## Local Import Account

`stillwater_import`@`%` is implemented with SELECT, INSERT, UPDATE on exactly four tables: teams, games, team_game_stats, ingestion_runs. SHOW GRANTS confirms no broader grants or roles. The `%` client-host match has the same Docker-network limitation explained above; it is not a firewall rule. The separately generated credential is in `secrets/mysql-import-password`, ignored by Git with owner-only permissions.

`db/import-grants.sql` documents the grants. One-time `scripts/setup_import_identity.py` refuses existing accounts or password files. `scripts/check_import_permissions.py` verified authentication and SELECT/INSERT/UPDATE on all four tables using transaction fixtures, followed by rollback. Private-table reads, DELETE, CREATE TABLE, and ALTER TABLE were denied with error 1142. The four dataset/run tables stayed empty and the private dummy record was unchanged. These checks used container-local TCP, not the host Python connector. Real archive loading and repeated upserts have now passed using the host Python connector. A controlled application failure also confirmed real transaction rollback; see the database-check report.

## Local Browser Interface

The new web process lists games using the existing bounded retrieval helper and MCP database identity, then invokes the existing orchestrator for generation. The browser receives public game evidence and a local request-verification token, never database or model credentials. Aliases are reviewed public configuration and grant no additional permissions. JavaScript selection checks do not replace server validation or database enforcement. No database identities/grants were changed for the UI. See [web UI](web-ui.md).


## Planned deployment automation identity

Distinct from human `ry` and runtime identities; not yet created. Define narrowly allowed hosts, artifacts, paths and deployment actions before granting access. No blanket sudo, unrestricted Docker access, arbitrary root command/script execution, self-approval or modification of its own policies. Keep provisioning/database administration separate where possible. Require independently approved artifacts, attributed execution, credential revocation and tested denied operations. Current manual sudo execution remains in place until a reviewed alternative is configured. See [security controls overview](security-controls-overview.md).
