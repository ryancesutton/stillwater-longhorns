# Checkpoint: Local Data and Database Boundaries

## Project closeout — November 30, 2026

**The prerequisite learning objectives for the next capstone are complete; active work is moving to that capstone.** This is completion of the introductory learning phase, not a claim of security mastery, production readiness, or completion of every original feature/deployment goal.

Stillwater remains a reference for data ingestion/provenance, MySQL grants, bounded MCP tools, research/writer orchestration, negative testing, and Linux service-identity separation. The local app is working; partial VM deployment evidence is retained below. Full cross-VM app deployment, remote data import, real secret delivery and backup/restore were not completed and are superseded by the capstone transition, rather than silently marked done.

Ry authorized removing both VM projects, including the static site and database. Ry reported successful cleanup on both hosts November 30. Read-only checks confirmed SSH/Tailscale active, the named project paths and service users absent, and former site/DB ports no longer listening. Container/volume deletion is supported by Ry’s successful privileged script execution, not independent unprivileged Docker inspection. Local/GitHub project files are retained. Historical commands and installed-state claims below are references, not current capstone setup instructions.

Capstone priorities: interview readiness and understanding/hardening during the build over feature throughput; at least eight hours/week; biweekly mentor checkpoints; human-reviewed PRs and independently enforced consequential release/security approvals. New repository/chat handoff and detailed charter are next-session work. Application selection and the exact completion date remain undecided; late March/April is the desired target, while a full six months from the initial discussion extends into late May. See the [learning and transition plan](post-demo-learning-plan.md) and [teardown status](deployment-runbook.md).

## November 28: Rivendell MySQL Milestone and Review Pause

Ry installed Docker on Rivendell and ran the one-time MySQL 8.4 installer. Supplied output confirms schema/accounts/views created, three approved empty-view reads succeeded, six MCP forbidden operations and three importer forbidden operations were denied, importer authentication/table reads succeeded, and published port configuration is loopback-only at 3307. Fresh deployment credentials stay root-only on Rivendell. No secret values were displayed or copied from the Mac.

The dataset is not imported. Smaug-to-Rivendell access, MCP credential delivery, importer write/rollback checks on Rivendell and backups remain pending. Smaug's managed MCP runtime was verified in the previous checkpoint; the full app is not deployed. A comprehensive deployment/identity/agentic review is underway before app-user/process setup. Use the [credential notes](credentials.md) and [deployment runbook](deployment-runbook.md); distinguish observed enforcement from planned controls and model behavior.

## November 21: Historical MCP Deployment Checkpoint

Completed the first real OS/runtime identity boundary on Smaug: separate locked non-login service accounts, six dummy-secret access checks, Linux/Python staging tests, then administrator-owned MCP code/venv and a systemd-managed local socket. The installed service passed real two-tool discovery, unknown-tool rejection, actual `longhorns_mcp` UID/no-new-privileges/zero-effective-capabilities verification, and denial of ordinary `ry` socket access. Socket enabled/active and static-site service active were independently confirmed over SSH. No paid calls or real credentials were involved.

The first installer attempt stopped before changes due to an invalid template-unit preflight query; corrected, tested read-only and retried successfully. Details, result limits and rollback are in the [deployment runbook](deployment-runbook.md). Full local regression at the transport milestone: 43 Python tests plus existing JavaScript search checks; Linux transport/configuration tests: two passed. No new full-suite run was needed for this documentation-only closeout.

Next: MySQL on Rivendell, private connection controls and deployment-specific credential access; route web game-list retrieval through MCP before claiming the app has no database credential. Full app deployment, real secret isolation, recovery and human login remain pending. Containerization remains an alternative to the current separate service. Do not rerun the one-time installer on the installed target.

Learning focus: OS identity versus agent role, venv versus permissions, root ownership versus root execution, sockets/adapters, rootful Docker authority, and independent behavioral/enforcement evidence. Session preference: one main concept with practical evidence and short recap, around 3–4 sessions/week, 60–90 minutes as available, targeting a tentative mid-February 2027 interview. Mentor priorities remain identity/agentic security and human-to-agent substitution across software delivery. See [learning review](learning-review.md).

Older entries below are historical and superseded where they describe unready VMs or unimplemented MCP runtime isolation.

## November 18: Historical Deployment and Learning Checkpoint

Guided review is complete; the [initial deployment threat model](deployment-threat-model.md) covers six scenarios, current/proposed controls and verification gaps. Mentor feedback prioritizes identity security for agents alongside agentic security. Use normal operation → possible abuse → control → test; introduce unfamiliar system mechanisms before knowledge checks.

Both VMs are available and owner-authorized for installation/configuration. Ry confirmed unrestricted sudo on Smaug and Rivendell. The plan is app/MCP on Smaug and MySQL on Rivendell; Smaug's separate static site is already live and must be preserved. Rivendell specs were supplied by Ry; current Smaug configuration, network policies, runtime isolation and backup/recovery are not yet inspected or verified. Direct SSH inspection from this session stopped at short-hostname resolution; no remote command or configuration change occurred.

Follow the [staged deployment runbook](deployment-runbook.md). The MCP container/service mechanism and restricted launch authority must be selected after inspection. The web game-list currently accesses the DB directly, so isolating the DB credential requires adapting that path too. Runtime code is still local-only; no deployment is complete. Email/password registration with optional Google sign-in is future work, not implemented. S3 and live alias lookup remain deferred behind identity/agentic security and deployment verification.

Older demo checkpoints below are historical; they do not override this section. Existing PDF summaries remain snapshots of their preparation date.

## Working Version on Main

The working web UI and terminal fallback have been merged into `main`. Future improvements should branch from this checkpoint. Mentor handoff PDFs are preserved in `output/pdf/`; the condensed learning-plan PDF is also saved to Ry’s Desktop. Earlier branch-status and rehearsal notes below describe historical checkpoints.

## Post-Demo Plan for Review

See the [post-demo learning and security engineering plan](post-demo-learning-plan.md), prepared November 2, 2026. Proposed next step: targeted review, a one-page threat model, and a small denial test with Ry implementing the change. Initial consolidation estimate is 5–8 review hours plus 4–6 hands-on hours, adjusted by demonstrated understanding. Follow with process/credential isolation, web/API fundamentals, vulnerability management, detection and recovery; later introduce S3/IAM and web-assisted alias checks with explicit scope and permissions. Deployment remains conditional on VM answers. The plan is not yet implemented; older sections below retain historical demo checkpoints.

## Working Today

The local workflow can retrieve CFBD data, preserve original responses and metadata, normalize Texas 2023 records, and load MySQL using a restricted import identity. The database contains 15 teams, 14 games, and 28 team-game statistics rows. MySQL 8.4.13 runs in Docker with persistent storage and its host port bound only to `127.0.0.1:3307`.

Repeated imports retained dataset counts and internal IDs. A controlled application exception during a real import rolled back prior dataset changes and recorded failed import attempts. Recorded provenance currently identifies dirty working-tree code; the commit alone does not reproduce those exact runs.

MCP database access is restricted to three views. Its own authenticated queries succeeded, including populated view counts, while private/base-table reads, writes, and schema changes were denied. A separate locked identity supplies the views’ underlying read privileges. The import account's required reads/writes succeeded, while private reads, deletes, and DDL were denied. These are real database enforcement results, not agent behavior tests.

## Major Concepts

| Concept | Application here |
|---|---|
| Authentication vs authorization | Prove account identity separately from checking its permitted operations |
| Least privilege | Separate administrator, importer, MCP reader, and locked view definer |
| Views | Saved queries expose approved columns and provenance without base-table access |
| Parameterized SQL | Source values are passed separately from developer-owned SQL structure |
| Transactions | Dataset changes and success status commit together, or dataset changes roll back |
| Idempotent dataset import | Unique source IDs and upserts prevent duplicate identities; attempts still get new history rows |
| Provenance | Source request, retrieval time, original bytes/hash, and importer version trace records to inputs |
| Missing vs zero | `None`/SQL `NULL` preserves unavailable data instead of inventing a zero |
| Independent controls | Python validation and database constraints/grants enforce different boundaries |
| Secret lifecycle | Cryptographic generation, private storage, restricted consumers, rotation/recovery planning |

## Evidence and Limits

All 41 offline tests now pass; dependency consistency and whitespace checks passed. Live MySQL checks are recorded in [local-database-checks.md](local-database-checks.md). This is not a complete security audit or dependency vulnerability scan. Network-loss recovery remains simulated, and schema constraints were sampled rather than exhaustively tested.

Source accuracy checks cover the schedule and selected box-score fields, not every statistic. Return statistics are excluded after a documented discrepancy. Credentials are private plaintext files accessible to the host user; OS isolation and secret recovery are not implemented/tested. See [credential inventory](credentials.md).

## Next Session

Bounded MCP tools and the sequential research → writer workflow are implemented. A live Texas–Alabama sample passed factual spot checks; live missing-statistics and injected venue-text cases passed after fixing an overly strict two-claim minimum. The writer now accepts 1–6 supported claims; empty briefings and unknown references remain rejected. See [security/failure checks](security-failure-checks.md), [sample briefing](sample-briefing.md), and [model review](model-review.md).

OpenAI `gpt-6-luna` with low reasoning effort is selected and live account access is verified. The November 1 evaluation used 16 requests and 29,567 reported tokens across four runs, including two stopped missing-stat runs. These observations do not prove general factual accuracy or injection resistance.

The initial Python-served web UI is implemented on `feature/local-web-ui`, retaining the terminal fallback. See [web UI](web-ui.md) for startup, boundaries, and remaining browser review. Rehearse closer to the Monday afternoon local presentation; VM deployment remains deferred.

Use [learning-review.md](learning-review.md) for periodic whole-project checks. Continue explaining security changes before implementation and pointing to their code. Review both permitted and denied cases, and use short recall questions to check understanding.

UI follow-up: Ry approved the initial appearance. Longhorns replaced visible Stillwater branding; scrolling now occurs on generation/results or saved-sample actions, not dropdown selection. Bounded query parsing supports season game order and opponent names, now including sourced aliases with ambiguity handling. No new dependencies, database grants, model tools, or runtime web access were added. See [UI review history and security](web-ui.md) and [alias research](team-aliases.md). Ry has since reported testing generated briefings and approved richer output; automated browser and systematic responsive/keyboard verification remain unverified.

The demo search now supports sourced mascot/team-nickname variants, with 102 query checks plus an input-order assertion passing. Cowboys/Pokes/Cougars remain ambiguous in the actual imported season. Cougs and Coogs are distinct reviewed spellings; broader coverage requires collision review. Python suite remains 41 tests. See [UI behavior](web-ui.md) and [alias sources](team-aliases.md).

Ry has approved the current UI feature set as sufficient for the demo. Refresh now starts at the top; selecting a game stays in place. The intensive live-path review is complete; a presenter outline and three Mermaid diagrams are prepared. Next is abbreviated review and rehearsal. Keep feature scope fixed while preparing the presentation. UI work is on `feature/local-web-ui`; main retains the previous terminal checkpoint until an explicit merge.

## Latest Checkpoint

The writer now prefers broader use of supplied statistics across 5–6 claims, without changing the 1–6 validator, tool access, grants, schema or usage budgets. A live Alabama evaluation produced five claims whose figures matched the retrieved evidence, using four requests and 8,684 reported tokens. The 41-test suite passed after the prompt revision. Earlier live injection and missing-stat fixtures were not rerun for this revision. Ry reported the output improved.

The [glass-to-metal review](glass-to-metal-review.md) and [demo outline](demo-outline.md) are prepared. Repeat a short walkthrough, then rehearse near the presentation. Same-user secret-file access, no public/user-authenticated deployment, sampled factual evaluation, and no hard dollar cap remain explicit limits. Main has not been merged with the UI feature branch.

Subsequent abbreviated review and guided verbal rehearsal are complete. The [study script](demo-study-script.md) compiles suggested wording from each segment; a continuous timed/browser rehearsal remains separate. Post-demo priorities clarified by Ry: VM deployment with environment-specific security work, then exploring live web-assisted alias checks. Runtime aliases remain static; no remote actions or new model/web capabilities were implemented. Further features remain deferred.


## November 28 — Mentor Meeting Handoff

The [security controls overview](security-controls-overview.md) diagrams the working local app and the partially deployed VMs separately, with evidence limits and pending links. Plan a dedicated narrowly scoped automation identity rather than using human `ry` indefinitely; no such identity, short-lived deployment credentials or release pipeline exists yet. Current independent sudo execution remains a human gate, not proof of script safety. See the permission plan and runbook for follow-up.

Rivendell installer source and two offline safety tests are included in this checkpoint alongside Ry's reported real DB authorization results. Test results must not be confused: fake-Docker tests verify installer handling, while actual MySQL denied operations verify grants. More review is planned before the meeting, focusing on evidence precision, OS/DB identity differences, socket communication versus authority, credential lifecycle and agent proposal versus enforced execution.

November 28 pre-commit validation: all 45 offline Python tests passed, including the two Rivendell installer safety cases. Local Markdown links and whitespace checks passed. Mermaid source diagrams were prepared; automated diagram rendering was not available in this session.


## Final Learning-Phase Handoff

Completed prerequisite exposure and applied demonstrations: historical data validation/normalization, provenance/hashes, transactions/upserts, independent DB identities/views/grants, MCP client/server/tool validation, model roles versus execution control, evidence/output limits, scoped injection tests, resource/logging limits, threat-model drafting, SSH key authentication and real Linux identity/runtime checks. Evidence is scenario-specific; ongoing foundational learning and interview practice remain capstone priorities.

Unfinished Stillwater deployment tasks are superseded by the new capstone. Teardown scripts and four offline cleanup safety tests are retained, with no claim of successful remote deletion. New capstone packet should carry Ry's background, demonstrated versus prompted understanding, agreed cadence, mentor's human-to-agent SDLC substitution exercise, narrow automation identity requirement, and human PR/release checkpoints. Do not copy secrets or assume a new chat inherits this conversation. No new capstone repository, GitHub Project, issues, or workflow has been created here.
