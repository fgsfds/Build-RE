# Restoration agents

Adapted from Fate-RE's seven role profiles and three skills. Authoritative
profiles live in [`.codex/agents/`](../.codex/agents/). This is workflow
configuration; it neither proves restoration coverage nor resumes paused work.

| Profile | Model / effort | Bounded assignment |
| --- | --- | --- |
| powerslave-scout | gpt-6-luna / low | Read-only candidate triage |
| powerslave-probe | gpt-6-luna / medium | Specified mechanical experiments |
| powerslave-verify | gpt-6-luna / low | Frozen artifact and attribution checks |
| powerslave-writer | gpt-6-luna / medium | Assigned docs/config/scripts/tests |
| powerslave-ci-monitor | gpt-6-luna / low | Exact pushed-SHA push-workflow status |
| powerslave-research | gpt-6.2-sol / high | Novel compiler and ABI hypotheses |
| powerslave-review | gpt-6.2-sol / medium | Independent exactness and ABI review |

Use [coordination](../.agents/skills/powerslave-restoration-coordination/SKILL.md)
for task packets and ownership and
[exact restoration](../.agents/skills/powerslave-exact-restoration/SKILL.md)
for production acceptance. Read
[compiler research](../.agents/skills/powerslave-compiler-research/SKILL.md)
only for a concrete compiler question. Routine review uses medium effort;
escalate to high only for a specific difficult ABI or C validity ambiguity.

Give each child fresh bounded context, exact owned paths and a unique ignored
scratch directory. Parent retains shared manifests, inventories, compiler
scheduling, final acceptance, unsigned commits and pushes. Zero to two useful
children is the default, never a worker quota. Stop workers on explicit pause.

After each active-work push, monitor every workflow/check for the exact SHA
across events and pagination. Poll pending runs every 30-60 seconds within a
bounded budget. Report failure links and a short error excerpt immediately.
Missing/skipped/pending checks are unverified. Monitor performs no mutations;
parent fixes and verifies each correction SHA separately.

PowerSlave currently uses verify_source.py and build_powerslave.py, documented
in [EXACT-BUILD.md](EXACT-BUILD.md). Fate's restore.py, C registries, attribution
utilities and Watcom compiler pin are not present here. Assembly independence
is the current scope. Pause at 100% independent assembly recreation with all
complete-file pins matched; do not proceed to C. This user instruction supersedes
the earlier separate-branch C phase. The reference-copying builder remains an
incremental oracle until all dependencies are removed.
