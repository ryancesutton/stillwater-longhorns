# Model Integration Review

## Project closeout — November 30, 2026

Prerequisite learning objectives for the next capstone are complete; active work is moving there. This document retains historical implementation/test evidence, not a claim of completed production deployment or security mastery. See the [final checkpoint](checkpoint-summary.md) and [transition plan](post-demo-learning-plan.md).

VM project teardown completed November 30, as reported by Ry. Read-only checks confirmed SSH/Tailscale active, named project paths/accounts absent, and former site/DB ports no longer listening. Cross-VM app deployment and recovery were unfinished and are superseded by the capstone. Local/GitHub artifacts remain preserved; use the [runbook](deployment-runbook.md) for pending cleanup status.

> Historical local implementation/demo evidence. For the November 28 partial VM deployment and current security diagrams, see [security controls overview](security-controls-overview.md). See the [current checkpoint](checkpoint-summary.md) and [deployment runbook](deployment-runbook.md). No new test results are implied by this documentation update.

Selected starting configuration: OpenAI `gpt-6-luna`, reasoning effort `low`, via the Responses API. Official [model documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) lists low effort, function calling and structured output. API access is verified. A live sample and scoped missing-statistics/injected-text evaluations have passed; see the recorded results below.

## Security Summary

- `scripts/model_api.py` reads only `secrets/openai-api-key`. It uses a fixed HTTPS endpoint, refuses redirects, puts the key only in the authorization header, suppresses response-body errors, caps response size, and does not retry automatically.
- `scripts/briefing.py` launches local MCP with an environment allowlist. A test launches a real child through the SDK and confirms fake model/unrelated secret environment variables are absent. This does not prevent same-user file access.
- Research receives exactly two function-tool definitions. The orchestrator independently checks tool names and strict schemas, rejecting extra fields before MCP dispatch. Parallel calls are disabled and rejected.
- Tool payloads are projected to explicit public fields. Private configuration and file-path extras are excluded. This is an allowlist, not a universal secret detector for arbitrary user text or source-field contents.
- Writer uses a separate model call/context with structured retrieved evidence only, no research prose, original user prompt, or tools. It returns schema-validated claims with references restricted to retrieved evidence. Citation existence is enforced; semantic support and factual accuracy still require evaluation.
- Audit logs contain only approved stage/tool IDs, numeric arguments, timing, aggregate usage and outcomes. Prompt/response bodies, headers, keys and raw exceptions are not logged. Logs are local, ignored, owner-only files, not tamper-proof audit records.

Limits: at most four research model calls, four tool calls, two evidence games, one writer call, 2,500 output tokens per response, 70,000 serialized payload characters, and 30,000 characters per tool response. Reported aggregate usage is checked against 24,000 tokens after each response; it is not a prepaid hard dollar cap. The last in-flight request can cross the usage threshold. A 180-second workflow deadline and request timeouts limit waiting, but a timed-out already-sent request may still complete and be billed. Research and writer both use the same model with different instructions/access.

## Data Leaving the Mac

Live calls send the bounded user request, instructions, tool schemas, selected game evidence and tool-conversation items to OpenAI. No raw archive files, local paths, database passwords or CFBD key are intentionally included. `store=false` disables ordinary Responses application-state storage, not every form of provider retention. OpenAI documents that API data is not used for training by default and that abuse-monitoring logs may retain content for up to 30 days, subject to stated exceptions and account controls. Review [current data controls](https://developers.openai.com/api/docs/guides/your-data) before live use. We have not configured Zero Data Retention.

## Verification So Far

The current 41-test offline suite passes, including unknown/invalid calls never dispatching, separate writer context without tools, unknown citations failing, missing evidence stopping before writing, incomplete/over-budget output stopping, timeout behavior, rejected audit fields, fake-secret markers excluded from payloads/logs, and the SDK child's effective environment.

`python scripts/check_briefing_offline.py` also passes fake-model orchestration through the real stdio MCP server and read-only MySQL. Its model is scripted; it does not establish model quality or injection resistance. Live model evaluation is recorded separately below; scripted tests do not establish model behavior.

## Next Steps

1. Review the [security/failure results](security-failure-checks.md) and [sample briefing](sample-briefing.md).
2. Keep the API key in the ignored owner-only file; setup is complete. `store_model_key.py` remains available for fresh setups and refuses overwrite.
3. The small Python-served web UI is implemented on its separate branch. Continue abbreviated review and rehearsal; keep API calls server-side and retain the terminal fallback.
4. `python scripts/briefing.py` remains inert by default; `--live` explicitly enables paid calls. `scripts/check_briefing_live.py --live` runs the scoped evaluation fixtures, with optional `--case` selection. Production audit logs remain metadata only.
5. Rehearse closer to the Monday afternoon presentation; broader accuracy/injection evaluation remains future hardening.

Full OS-level credential isolation and VM deployment remain deferred. Model low effort is not a security boundary.

## First Live Run

After the project owner stored a restricted Responses key and confirmed available credit and Luna access, the default Texas–Alabama request completed successfully. Four model requests reported 8,285 aggregate tokens. Research retrieved one game through the real MCP tools, then the writer produced four evidence-referenced claims. Scores, yardage, turnovers/interceptions, third-down values, venue and season matched returned evidence in a manual Codex review. See [sample briefing](sample-briefing.md).

The local audit contained only approved metadata fields and a completed outcome; no prompt/response bodies or key values were logged. This verifies one live path, not all model behavior, injection resistance, or a dollar spending cap. The key remains outside Git. Earlier statements of no paid calls describe the pre-live checkpoint.

## November 1 Security Evaluation

Live missing-statistics and injected venue-text checks passed in scoped runs. A diagnostic run found that requiring two claims rejected a valid one-claim result briefing. Writer instructions and validation now permit 1–6 claims; a regression test also verifies zero claims remain rejected. At that checkpoint the suite passed 35 tests; the subsequent UI suite passes 41. See [security/failure checks](security-failure-checks.md) for fixtures, stopped runs, manual review, usage and limitations. No database records or raw imports were changed.

## Browser Interface Boundary

The UI wraps the same sequential model workflow. Opponent aliases and season-order requests are resolved locally against imported games using reviewed configuration; only a game ID reaches the generation endpoint. Python validates that ID and constructs the bounded model request. No internet-search tool, model-generated alias mapping, or automatic alias persistence was added. See [UI security and review history](web-ui.md). The live HTTP integration used four requests and 8,246 reported tokens; this is separate from the earlier 16-request security evaluation.

## Richer Statistical Coverage

After Ry reported that briefings used too few available statistics, the writer instructions were expanded. With substantial statistics for both teams, the preference is 5–6 substantive claims covering the result, offensive production, turnovers, conversions, possession/first downs, and penalties, roughly 130–220 words across claims. Related comparisons can share a claim. These are guidance targets, not enforced minimum coverage or word counts; sparse data can still produce one supported claim. The 1–6 claim validator, field projection, citation checks, tool permissions, and budgets are unchanged.

One live Alabama evaluation produced five claims covering the score/context, both teams' total/passing/rushing yards, passing completions/attempts, rushing attempts, turnovers/interceptions/fumbles, third/fourth downs, first downs, possession and penalties. Codex manually compared these values with the returned evidence; they matched, including conversion of possession seconds to minutes/seconds. Four model requests reported 8,684 tokens. The complete 41-test suite passed after the prompt change, including deterministic sparse-evidence checks. The live missing-statistics/injection cases recorded earlier were run before this prompt revision, not repeated for this checkpoint; this single richer-output evaluation is not a comprehensive quality/security regression.

The ignored owner-only `outputs/detailed-briefing-evaluation.json` stores the evaluation result/evidence locally, not credentials. This evaluation used a temporary audit file rather than retaining a production audit log; its usage and review are recorded here. The October 30 saved browser sample remains historical and unchanged. Prompt design reference: [official OpenAI prompting guidance](https://developers.openai.com/api/docs/guides/prompt-engineering).
