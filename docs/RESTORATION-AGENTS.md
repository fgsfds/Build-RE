# Restoration agents

Adapted from Fate-RE. The integrator owns compiler scheduling, shared
edits, acceptance, metrics, publication and CI observation. Use a helper
when one independent check saves work.

| Profile | Model and reasoning | Assignment |
| --- | --- | --- |
| [epb-helper](../.codex/agents/epb-helper.toml) | GPT-6 Luna, low | Check links, manifests or logs read-only |
| [epb-research](../.codex/agents/epb-research.toml) | GPT-6.2 Sol, high | One unresolved compiler/ABI hypothesis |
| [epb-review](../.codex/agents/epb-review.toml) | GPT-6.2 Sol, medium | Independent frozen C/ABI/verifier review; high only for a named hard ambiguity |

Use fresh context (`fork_turns="none"`) and the selected profile. Supply absolute cwd/runtime, one question, frozen source/tool paths, owned scratch, explicit budget, artifacts and stop rule. Keep packets at most 150 words plus paths. Reviewers receive raw evidence without the desired verdict. Researchers write only assigned scratch. Helpers and reviewers are read-only.
Verify their findings against the inputs. No child publication or further delegation.

Exactly one exclusive windowless DOSBox session owned by this checkout may run across parent and children; leave isolated builds in other repos alone. Stop at the first useful result, preserve its source, and release the lease only when DOSBox is absent. No gameplay smoke. On failure inspect the actual command and output before repairing a packet once or finishing directly. Bounded docs/configuration work and trials do not resume a paused goal.

## CI observation

After an authorized push, use GitHub API GET requests with pagination:

- `/repos/fgsfds/EPB-RE/actions/runs?head_sha={sha}&event=push&per_page=100&page={page}`
- `/repos/fgsfds/EPB-RE/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100&page={page}`

If a filtered run list is unexpectedly empty, paginate unfiltered runs and compare `head_sha`. Check exact SHA/event, `total_count`, all pages and expected workflow `Build and verify EPB` / job `build`. Inspect additional commit checks/statuses and report failures. Determine unknown required/optional policy before claiming overall success. An empty aggregate status list does not establish a pending required check. Pending, absent or skipped required checks remain unverified. Retain handles and poll at 30-60 second intervals with real clock deadlines; timeouts do not cancel jobs. Do not retry, cancel or comment as part of observation. A PR-only wrapper does not verify a push.

Compare frozen inputs and cache conditions. Separate dispatch-to-completion time from compiler time and fresh research from requalification. Profile sizes, prices and cumulative goal tokens do not demonstrate token savings.

Follow the [documentation policy](../AGENTS.md#documentation-policy) for assignments and findings.
