# Restoration work and CI

Use [deer-helper](../.codex/agents/deer-helper.toml) for low-cost read-only
checks of bounded lists, links or logs. Give it the exact revision and paths.
Use [research](../.codex/agents/deer-research.toml) for one novel compiler or
ABI question in assigned scratch, or [review](../.codex/agents/deer-review.toml)
for an independent check of frozen inputs. Read only the selected profile.
Supply the absolute checkout and runtime, one question, evidence required,
a budget and a stop rule. Give reviewers raw evidence without a proposed verdict.

The integrator verifies returned paths and findings and owns the
[build](RESTORATION-WORKFLOW.md), shared edits, scheduling, acceptance,
metrics and publication. Serialize all compiler jobs in this checkout.
On pause stop launches, observe any live job and release its slot on exit.
No delegation is required.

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
