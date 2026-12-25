# Restoration work and CI

Use the [batch workflow](RESTORATION-WORKFLOW.md) directly. The optional
[research](../.codex/agents/deer-research.toml) and
[review](../.codex/agents/deer-review.toml) profiles support independently
assigned questions. Follow the same matching-decomp evidence requirements
for all work. Keep production edits, compiler scheduling, acceptance and
publication with the integrator. Give researchers isolated scratch. Share
only frozen inputs during a review.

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
