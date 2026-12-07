# Restoration agents

| Profile | Model and reasoning | Assignment |
| --- | --- | --- |
| [deer-research](../.codex/agents/deer-research.toml) | GPT-6.2 Sol, high | One unresolved compiler/ABI hypothesis |
| [deer-review](../.codex/agents/deer-review.toml) | GPT-6.2 Sol, medium | One focused C/ABI or verifier review |

Delegate independent judgment or useful overlap. Keep ready probes, deterministic
checks, triage, CI observation and small docs edits with the integrator.

## Assignment and ownership

Use fresh context (`fork_turns="none"`) and the selected profile's model/reasoning.
Supply one question, absolute checkout/runtime, frozen inputs, owned scratch,
variant budget, outputs and stop rule within 150 words plus paths. Give reviewers
raw evidence without an intended verdict; use read-only APIs or bounded excerpts.
Allow no durable finding instead of requiring a report entry.

The integrator owns production edits, gates, attribution and authorized publication.
Researchers edit assigned scratch only. Follow [coordination](../.agents/skills/deer-restoration-coordination/SKILL.md)
for the compiler lease; freeze inputs during gates and stop at the first useful
result. Confirm promised artifacts exist. On pause stop launches and observe a
live compiler until exit, or return its handle. Bounded docs/config work leaves
a paused restoration goal paused. Use [workflow](RESTORATION-WORKFLOW.md) for discovery and acceptance.

## CI observation

For an authorized push, query the GitHub API for the exact pushed SHA/event and
jobs in the current attempt; follow pagination:

```text
GET /repos/fgsfds/Deer-RE/actions/runs?head_sha={sha}&event=push&per_page=100&page={page}
GET /repos/fgsfds/Deer-RE/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100&page={page}
GET /repos/fgsfds/Deer-RE/commits/{sha}/check-runs?per_page=100&page={page}
GET /repos/fgsfds/Deer-RE/commits/{sha}/statuses?per_page=100&page={page}
```

Verify the SHA and push event, then observe [Build and verify Deer](../.github/workflows/build.yml)
and its `build` job. If filtered runs are unexpectedly empty, paginate unfiltered
runs and compare `head_sha`; a PR-only wrapper does not verify a push.
Retain live run/job handles and poll every 30-60 seconds until terminal or a real
clock deadline. Observation timeouts do not terminate jobs or authorize retries,
cancellation or comments. At a deadline report handles and latest states.

Pending, missing or skipped expected checks leave verification incomplete. An
aggregate pending status with zero contexts supplies no pending-check evidence.
Report extra failures and establish their required/optional policy before claiming
success for all checks.
