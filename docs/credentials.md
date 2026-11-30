# Local Credential Inventory and Lifecycle

## Project closeout — November 30, 2026

Prerequisite learning objectives for the next capstone are complete; active work is moving there. This document retains historical implementation/test evidence, not a claim of completed production deployment or security mastery. See the [final checkpoint](checkpoint-summary.md) and [transition plan](post-demo-learning-plan.md).

VM project teardown completed November 30, as reported by Ry. Read-only checks confirmed SSH/Tailscale active, named project paths/accounts absent, and former site/DB ports no longer listening. Cross-VM app deployment and recovery were unfinished and are superseded by the capstone. Local/GitHub artifacts remain preserved; use the [runbook](deployment-runbook.md) for pending cleanup status.

## November 28 — Rivendell deployment credentials

Ry supplied successful DB setup/authorization-check output. Fresh deployment passwords are generated on Rivendell with `secrets.token_hex(32)` and kept under root-only `/etc/longhorns-db` (directory 0700, password files 0600): `mysql-root-password`, `mysql-mcp-password`, and `mysql-import-password`. This is plaintext protected by OS permissions, not an encrypted vault. No credentials are delivered to Smaug yet; local Mac credentials below are separate and were not copied.

Only the root password file is mounted read-only into the DB container for initialization. Administrative SQL travels on stdin; generated runtime passwords enter account creation through that channel. Runtime permission checks pass passwords through stdin into temporary mode-restricted client files removed after each check. Password values are not printed or put in command arguments. MySQL maintains its own authentication verifier. Root/Docker administrators remain privileged; file permissions do not protect secrets from them.

Rotation must coordinate a MySQL password change with the consumer's stored file; existing sessions may require termination. No rotation/recovery test or credential backup is completed. MCP-only secret delivery and OS runtime access tests with real credentials remain future work. See the [runbook](deployment-runbook.md).

## Current checkpoint — November 28, 2026

The local web/terminal app remains on `main`; deployment work is on `feature/vm-deployment`. Smaug's separate MCP service, actual runtime UID/restrictions, socket-access checks and dummy-file isolation checks passed. Code/dependencies are root-owned. Rivendell now runs MySQL 8.4 in Docker with fresh root-only deployment credentials, schema/views/accounts and successful permitted/denied authorization checks on the empty database. Its published port is loopback-only; Smaug cannot yet use it.

Still pending: restricted cross-VM transport, MCP-only credential delivery, data import and importer write/rollback checks on Rivendell, game-list routing through MCP, full app service deployment, real-secret isolation and backup/restore. A narrowly scoped deployment-automation identity is planned, not created. Current assistant SSH access uses `ry`; privileged steps remain human-executed. See the [security diagrams and evidence](security-controls-overview.md), [runbook](deployment-runbook.md), and [threat model](deployment-threat-model.md). Earlier dated entries below are historical.

No secret values belong in this document. Paths below are relative to the repository root.

| Identity | Credential file | Intended consumer |
|---|---|---|
| MySQL `root` | `secrets/mysql-root-password` | Local schema/account administration through `db-admin.sh` |
| MySQL `stillwater_import` | `secrets/mysql-import-password` | Offline importer and local integration checks |
| MySQL `stillwater_mcp` | `secrets/mysql-mcp-password` | MCP service and permission checks |
| MySQL `stillwater_view_owner` | None; locked against login | Definer privileges for the three approved views |
| OpenAI model API | `secrets/openai-api-key` | Orchestrator authentication only; never MCP environment or prompt content |
| CFBD | `secrets/cfbd-api-key` | Source retrieval scripts only |

Database passwords were generated locally with Python `secrets.token_hex(32)`: 32 cryptographically random bytes encoded as 64 hexadecimal characters. The language model supplied the generator code, not the password values. Generated values were not displayed in chat or command output. The CFBD key was supplied by the project owner through a hidden prompt.

## Storage and Limitations

Files are ignored by Git and have owner-only read/write permissions (`600`); the secrets directory uses `700`. MySQL stores its own authentication verifier. The root file is mounted into Docker using a Compose secret; import and MCP files are read by their respective local processes. Runtime code must not use the administrator secret or CFBD key.

These are plaintext files, not an encrypted secret manager. Programs running as the Mac user and sufficiently privileged Docker/host administrators can access secrets. Git ignore rules do not enforce process isolation or remove already tracked secrets. Separate database grants are tested; the Mac runtime still shares an OS user. Smaug has separately tested MCP identity/socket boundaries, but real credential delivery and end-to-end isolation remain pending. A host compromise can cross these boundaries.

The credential owner should know where each file is stored and how access is revoked, even without memorizing values. Do not paste values into chat, terminal command arguments, screenshots, prompts, or logs. Keep any credential backup in a private password manager or encrypted storage, separate from public project documentation; backup/recovery has not been configured or tested.

## Rotation and Recovery Plan — Not Yet Automated or Tested

1. Stop the affected consumer and identify the exact MySQL account, including its host component.
2. Generate a replacement cryptographically random password into a private temporary file without printing it.
3. Use an authorized administrative session to change the account password, then replace the matching consumer credential file with owner-only permissions. Treat this as coordinated work: changing only the file does not update MySQL.
4. Reconnect the consumer and verify its identity and permissions. New authentication should work with the replacement; old credentials should no longer establish a new session. Existing authenticated sessions may remain, so terminate/reconcile them as appropriate.
5. Remove superseded credential copies and update private backups. If any step fails, reconcile server and file state before restarting consumers; do not blindly rerun account-creation scripts.

Changing `MYSQL_ROOT_PASSWORD_FILE` or restarting the container does not rotate an already initialized database account. If a runtime file is lost but administrator access remains, reset that runtime account rather than trying to recover its password from MySQL. Loss of administrator access requires a separately reviewed recovery procedure; do not delete the database volume as a shortcut.

If a credential is exposed, revoke/rotate it at the provider/database first. Removing it from a file or Git commit alone does not revoke it. CFBD key rotation/revocation is managed through CFBD, not MySQL.

## LLM-Assisted Identity Setup Checklist

- Review identity, purpose, grants, and storage location before creation.
- Generate secrets with an OS-backed cryptographic generator, outside model-generated text.
- Keep values out of prompts, source files, process arguments, and logs.
- Inspect actual grants and test allowed and denied actions as the intended identity.
- Record implemented controls and limits separately from planned isolation.
- Review credential access again before MCP/agent runtime or VM deployment.

Current setup scripts are one-time administrative helpers and can partially complete because account/view DDL is not transactional. They refuse existing accounts/files; use state inspection and a deliberate recovery plan instead of deleting credentials to force a rerun.
