# Post-Demo Learning and Security Engineering Plan

## Project closeout — November 30, 2026

**The prerequisite learning objectives for the next capstone are complete; active work is moving to that capstone.** This is completion of the introductory learning phase, not a claim of security mastery, production readiness, or completion of every original feature/deployment goal.

Stillwater remains a reference for data ingestion/provenance, MySQL grants, bounded MCP tools, research/writer orchestration, negative testing, and Linux service-identity separation. The local app is working; partial VM deployment evidence is retained below. Full cross-VM app deployment, remote data import, real secret delivery and backup/restore were not completed and are superseded by the capstone transition, rather than silently marked done.

Ry authorized removing both VM projects, including the static site and database. Ry reported successful cleanup on both hosts November 30. Read-only checks confirmed SSH/Tailscale active, the named project paths and service users absent, and former site/DB ports no longer listening. Container/volume deletion is supported by Ry’s successful privileged script execution, not independent unprivileged Docker inspection. Local/GitHub project files are retained. Historical commands and installed-state claims below are references, not current capstone setup instructions.

Capstone priorities: interview readiness and understanding/hardening during the build over feature throughput; at least eight hours/week; biweekly mentor checkpoints; human-reviewed PRs and independently enforced consequential release/security approvals. New repository/chat handoff and detailed charter are next-session work. Application selection and the exact completion date remain undecided; late March/April is the desired target, while a full six months from the initial discussion extends into late May. See the [learning and transition plan](post-demo-learning-plan.md) and [teardown status](deployment-runbook.md).

Prepared November 2, 2026 for Ry to review. This is a proposed next-phase plan, not a record of completed controls or authorization for remote/cloud changes. Updated November 18: the mentor specifically prioritizes agentic identity security. VM setup is authorized and readiness confirmed; see the current deployment checkpoint below.

## November 28 Progress and Cadence

Managed MCP runtime is installed on Smaug and identity/socket checks passed. Rivendell MySQL/schema/accounts are now installed with empty-data read/denial checks. Credentials remain root-only on Rivendell; cross-VM transport, import, full app and recovery remain pending. Use the [current checkpoint](checkpoint-summary.md) rather than interpreting original phase estimates as remaining work. Current mechanism is a separate systemd service; containerization remains an alternative, not a requirement already implemented.

Tentative interview target: mid-February 2027. Aim for 3–4 sessions/week, typically 60–90 minutes as available, with one main concept, applied evidence, and a short recap. Use late November/December for deployment and foundations, January for identity/agentic exercises, and early February for scenario practice and weak areas. Adjust with mentor feedback; estimates do not guarantee readiness. Introduce new Linux/network mechanisms gradually and revisit glossary terms through exercises.

## Current Sequence and Learning Focus

Guided review is complete and the [initial threat model](deployment-threat-model.md) is drafted. Next: read-only VM inspection → identity/secret/network design → staged deployment → positive/negative checks → deeper identity and agentic-security exercises. Smaug hosts managed MCP alongside the static site; Rivendell hosts the initialized MySQL database. The full app, cross-VM path and dataset import are still pending.

Pair concepts and current primary-source industry context with applied learning: authentication/authorization, human versus workload identities, delegation, credential lifecycle and attribution; separately cover prompt injection, tool misuse, evidence/output checks and resource limits. Roles do not automatically create security identities. Explain unfamiliar OS/network/web mechanisms before asking Ry to invent attack paths.

When implementing MCP container isolation, point out image contents, runtime user, credential-only mounts, stdio wiring, network limits and launch authority. Do not assume Docker socket/group access is a narrow privilege. Verify allowed DB reads and denied access to other dummy secrets independently.

Email/password registration with Google sign-in as an alternative is planned for after initial deployment/security work; provider/framework, account linking, sessions and recovery are not selected or implemented. S3 and web-assisted aliases remain later work behind the identity/agentic focus.

## Objective

Use the working Longhorns app to move from explaining security concepts to independently implementing, testing, operating, and evaluating controls. Keep learning depth, product improvements, and infrastructure practice as distinct session goals. Avoid adding features simply to fill time while deployment answers are pending.

The project already offers relevant practice in least privilege, parameterized queries, transactions, provenance, restricted model tools, evidence handoff, negative testing, and communication. The next gaps to address are threat modeling, Linux/process isolation, credential lifecycle, vulnerability management, detection, and recovery.

Current model and database tests establish behavior on tested cases, not general security or job readiness. The latest writer prompt received a live factual spot check and the existing tests; earlier live injection/missing-statistics evaluations predate that prompt revision.

## Phase 1: Consolidate the Current System

**Initial estimate:** 5–8 hours of focused review over one or two weeks, alongside 4–6 hours of small hands-on exercises. Adjust based on demonstrated understanding; these hours are not a job-readiness guarantee.

1. Trace one live briefing and one import end-to-end using the code and [architecture review](glass-to-metal-review.md).
2. Revisit the distinctions that need precision:
   - Model proposal versus application-controlled execution and MCP dispatch.
   - Tool results versus model responses; two roles versus multiple API turns.
   - Authentication, authorization, and cross-site request protection.
   - Database grants versus view definitions; validation versus parameterization.
   - Minimal environment versus OS isolation.
   - Citation linkage versus factual support; hashing versus source/transformation correctness.
   - Repeatable dataset identities versus new import history; rollback versus uncertain commit outcomes.
3. Move beyond repeated recall. For each selected boundary, Ry should:
   - Explain it without reading the presentation script.
   - Locate its implementation, using documentation freely.
   - Predict what happens when it fails or is bypassed.
   - Make a small change and inspect the diff.
   - Produce meaningful evidence that permitted and denied behavior work as intended.
4. Track progress as **introduced → explained → demonstrated → independently applied**, with evidence. A correct verbal answer alone does not establish independent implementation skill.

A useful first exercise is adding a meaningful malformed-tool-argument case, predicting the rejection point, and verifying that dispatch never occurs. Use dummy secrets and disposable fixtures; do not break the working database or expose real credentials for exercises.

## Phase 2: Threat Model and Prioritize Risks

**Next session proposal:** about 90 minutes of targeted review, then draft a one-page threat model and implement one denial test with Ry driving the change. Completing the exercise may require another session.

- Identify assets: credentials, dataset integrity, private configuration, model spending, generated output, and availability.
- Identify actors and entry points: browser callers, imported source text, model responses, tool results, dependencies, local processes, and future remote users.
- Mark trust boundaries and permitted actions using the actual code, not only intended architecture.
- Rank five plausible abuse cases by impact and likelihood, noting assumptions and existing controls.
- Select one risk for mitigation and define how success and failure will be verified.

Deliverables: a small threat model, prioritized risk register, and a tested change. A risk entry should include affected assets, attack path, existing control, remaining exposure, owner, next action, and evidence.

## Phase 3: Strengthen Foundations and Operations

The order below is a priority guide, not a requirement to finish every topic before learning the next. Continue small explain → try → inspect → verify → review diff → commit loops.

| Priority | Topic | Practical exercise / evidence |
| --- | --- | --- |
| First | Linux and process isolation | Understand users/groups, file permissions, process ownership, services and container mounts; demonstrate that one service identity cannot read another's dummy secret. |
| First | Credential lifecycle | Rotate a disposable DB credential, verify the old credential fails, update its consumer, and document recovery without printing secrets. |
| Next | Web/API security | Deepen HTTP, origins, sessions, CSRF, XSS, authorization and TLS; inspect requests and directly test denied requests against the local app. |
| Next | Secure development and vulnerability management | Add suitable automated checks, investigate a dependency finding for actual relevance, remediate it, and verify the fix. |
| Next | Detection and response | Choose useful sanitized security-event categories and rehearse a suspected key exposure; decide how to detect, contain, revoke, recover, and document it. |
| Next | Backup and recovery | Restore a backup into a disposable database and verify counts, relationships and source traceability. |
| Throughout | Agent security evaluations | Expand injection and tool-result-tampering cases, resource-exhaustion checks, factual evaluations, and regression checks after prompt/model/tool changes. |

Keep these distinctions explicit:

- Metadata logs help explain executions; they are not automatically a detection/alerting capability.
- Pinned dependencies and passing tests are not a vulnerability-management process.
- Separate DB identities do not isolate same-user processes or secret files.
- A security finding is not finished until it is prioritized, addressed or consciously accepted, verified, and communicated.
- Learn Python error handling, async control flow, context managers and tests through these exercises; connect them to familiar Java/MySQL patterns rather than memorizing SDK internals.

## Deployment Decision Point

VM answers and readiness are confirmed: see [mentor answers](mentor-setup-questions.md). Follow the [deployment runbook](deployment-runbook.md) for the split Smaug/Rivendell plan. Inspect resources, existing services, identity isolation, networking and recovery before applying changes. Preserve the local fallback and Smaug static site.

## Later Extension A: Private S3 Import Archives

S3 is a phase-two infrastructure exercise, not a prerequisite for the app. Original import archives provide a concrete use case.

Before implementation:

- Confirm whose AWS account is authorized, ownership, budget, cleanup and data-use constraints.
- Introduce IAM identities, role trust, permission policies, temporary credentials and denied-access testing before uploading data.
- Choose authentication deliberately: the friend's VM is outside AWS, so an EC2 instance role cannot simply be assumed available.
- Design private storage, Block Public Access, narrow resource permissions, encryption requirements, audit visibility, retention/versioning and recovery.
- Verify permitted archive access and denied public/unrelated access; never upload credentials or silently redistribute raw CFBD data.

Keep RDS, Athena, cross-account architecture and infrastructure-changing agents deferred unless separately justified and approved within the task scope.

## Later Extension B: Web-Assisted Alias Checks

Ry’s stated feature priority after deployment/security work is exploring live alias checks. Current aliases remain reviewed static configuration; no runtime web capability has been added.

Before enabling lookup, threat-model the new untrusted input and tool surface. Decide allowed sources, request/size/time limits, source references, ambiguity handling, what may be persisted, and which changes require human review. The model may propose an identity; application code must still map it to permitted imported records. Never let downloaded instructions grant tools, credentials or write access.

Develop representative success, ambiguity, poisoned-source and no-result cases before treating the feature as reliable. Further product features remain deferred.

## Documentation Improvements to Make Incrementally

- Establish one authoritative current-state summary and clearly label historical checkpoints.
- Consolidate diagrams: the older project-outline diagram can imply direct research-to-MCP/writer communication; the detailed review correctly places application validation and evidence handoff between them.
- Add the competency tracker and risk register described above.
- Build a concise operational runbook for startup, shutdown, rotation, backup/restore and suspected compromise.
- Prefer clear planned/implemented/tested status and linked evidence over repeatedly appending conflicting progress notes.

## Career Alignment and Scope

This plan is most directly aligned with application security and AI-agent security engineering. Current role examples include design reviews, code review, security automation, vulnerability management and incident support; agent-specific work adds delegated identity, sandboxing and untrusted tool outputs. Some researched postings are senior roles: use their duties to understand the work, not as an immediate hiring checklist or a promise of readiness in six months.

Ask the mentor which responsibilities will dominate the potential role: application security, infrastructure security, detection/response, or building security automation. Adjust later exercises accordingly. Continue producing small, reviewable engineering artifacts rather than collecting technologies without a purpose.

## Research References

Reviewed November 2, 2026. Job listings and product guidance can change. Use these as references and verify details when applying them.

- [NIST NICE Framework Resource Center](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center): cybersecurity work, knowledge, skills and role-based learning.
- [OpenAI application security role](https://openai.com/careers/security-engineer-application-security-seattle/): examples of secure design, assessment, automation, vulnerability management and incident support duties.
- [Anthropic agent-focused application security role](https://job-boards.greenhouse.io/anthropic/jobs/4502508008): examples of agent boundaries, delegated credentials, sandboxing and security automation; a senior-role example, not an entry-level baseline.
- [OWASP ASVS](https://asvs.owasp.org/): use selected verification requirements as a learning checklist, not a claim of compliance.
- [OWASP LLM risks](https://genai.owasp.org/llm-top-10/) and [agentic application guidance](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/): risk categories for expanding model/tool functionality.
- [AWS IAM security practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) and [S3 security practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html): identity and private-storage considerations for the later cloud exercise.


## Additional priority: deployment automation authority

Introduce a dedicated narrow automation identity after defining its exact deployment actions and approval/artifact boundaries. Keep it distinct from human `ry` and runtime identities. Do not grant blanket sudo/Docker access. Learn constrained execution, short-lived credential options, independent approval, audit attribution, revocation and denial tests. This is planned and should not delay the current mentor-focused review. Use [security controls overview](security-controls-overview.md) to explain the boundary between the coding/deployment assistant and the app's research/writer agents.

## November 30 — Capstone human checkpoints (handoff requirement)

Ry explicitly requires human PR review and appropriate human checkpoints throughout the new capstone SDLC. Carry this requirement into its charter, repository instructions, GitHub issues and delivery design. These controls are requirements, not configured protections in the current repository.

- Agents may draft stories/designs, code, tests and PRs. A human reviews/approves PRs before merge; agents must not approve their own work or bypass the gate. Define protected branches, required checks and independent approval permissions during repository setup.
- Human acceptance of requirements and material architecture/threat-model decisions establishes the authorized scope before consequential implementation.
- Changes to identities/privileges, secret handling, network exposure, dependencies with significant trust implications, and destructive data/schema operations require explicit review appropriate to their risk.
- Production releases require an independent human approval of the specific artifact, target and consequential parameters, supported by passing automated checks. The executing identity cannot modify its own approval policy or substitute a different artifact after approval.
- Establish human checkpoints for production-impacting experiments, incident escalation and risk acceptance. Design bounded, preauthorized emergency/rollback procedures rather than assuming every recovery action must wait for a new manual decision.
- Enforce gates in repository/pipeline/access policy, not just agent prompts. Record who proposed, reviewed, approved and executed changes. Human approval complements testing, least privilege, monitoring and recovery; it does not prove correctness by itself.

Specific tooling, approval roles, GitHub plan capabilities and exception policies remain to be selected. This is a risk-based delivery design, not a claim that every industry uses the same checkpoints or that the project meets a regulatory standard. Routine low-risk work within approved scope need not acquire an extra manual gate at every command.
