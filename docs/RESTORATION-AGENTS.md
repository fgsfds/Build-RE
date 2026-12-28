# Restoration agents

The integrator owns triage, compiler scheduling, shared edits, final checks,
attribution, publication and CI observation. Use a helper for independent
read-only work when the saved effort warrants it.

| Profile | Model / effort | Scope |
| --- | --- | --- |
| [Helper](../.codex/agents/lot7p-helper.toml) | GPT-6 Luna / low | Bounded link, manifest or log checks, read-only |
| [Research](../.codex/agents/lot7p-research.toml) | GPT-6.2 Sol / high | One unresolved compiler, ABI or allocation hypothesis; owned scratch only |
| [Review](../.codex/agents/lot7p-review.toml) | GPT-6.2 Sol / medium | Frozen C/ABI or verifier question; read-only APIs |

Use high review effort only for a named hard ambiguity. Read only the
selected profile. For multiple assignments see [coordination](../.agents/skills/lot7p-restoration-coordination/SKILL.md).
Default to zero to two useful children within host limits; report unavailable routes.

## Handoff

Start with fresh context (`fork_turns="none"`). In at most 150 words plus paths,
supply goal state, absolute repo/runtime paths, one question, frozen inputs,
owned scratch, a variant budget, required evidence and a stop rule. Give reviewers
raw evidence without a preferred verdict. Verify the returned artifacts exist.

Hold one exclusive compiler/DOSBox lease across this checkout's integrator and
children; leave other repos' isolated builds alone.
Freeze shared inputs during gates, run jobs windowlessly, and reap each owned
process before the next. On pause, stop new launches and observe any live handle
until it exits; an observation timeout is not process completion. Documentation
or configuration work does not resume a paused restoration.

## CI observation by the integrator

After an authorized active-work push, use the connected GitHub API or authenticated
CLI for the exact SHA:

```text
/repos/{owner}/{repo}/actions/runs?head_sha={sha}&event=push&per_page=100&page={page}
/repos/{owner}/{repo}/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100&page={page}
/repos/{owner}/{repo}/commits/{sha}/check-runs?per_page=100&page={page}
/repos/{owner}/{repo}/commits/{sha}/status?per_page=100&page={page}
```

Follow pagination; verify run SHA/event and expected workflows/required checks.
If a filtered list is unexpectedly empty, paginate unfiltered runs and compare
`head_sha`; also inspect the commit checks/status routes.
Retain run/attempt/job handles, polling live jobs every 30–60 seconds to a clocked
deadline. No Actions workflows are currently tracked: empty lists are not a pass,
and aggregate `pending` with zero contexts identifies no running check. Pending,
absent or skipped required checks remain unverified. Do not retry/cancel/comment
without authorization. Check any correction SHA separately. Configuration-only
changes do not start restoration or a CI watch.
