# PowerSlave-RE agent instructions

Adapted from the Fate-RE restoration workflow for the `c-restoration` branch.

- Keep code, documentation, and reports in English. Work on `c-restoration`;
  never modify `main` for C-phase work. Author:
  `fgsfds <4870330+fgsfds@users.noreply.github.com>`. Push verified progress
  with **unsigned commits** (`git -c commit.gpgsign=false commit`).
- Exact restoration uses [powerslave-exact-restoration](.agents/skills/powerslave-exact-restoration/SKILL.md);
  read it once per task. Keep `tools/build_source_only.py` and
  `tools/verify_source.py` passing at 100% across all three targets
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`).
- Prefer readable, defined C. Production C replacements must remain
  byte-identical across all three releases, including LE relocation classes,
  sites, and targets. Behavioral equivalence or matching prefixes alone are
  insufficient.
- Use pinned Watcom in windowless DOSBox, serialize compiler launches owned by
  this checkout, and confirm exit before another launch. Do not interfere with
  isolated builds in other repos. Skip gameplay smoke tests for the current
  restoration goal.
- Keep probes and full logs in ignored `work/`. Freeze source/tool inputs during
  gates. Follow [workflow](docs/RESTORATION-WORKFLOW.md) for exact/full
  validation, C coverage reporting, and separate inline-assembly attribution.
- Work without subagents, as the user requested. Custom agent profiles have been
  removed; do not spawn or resume subagents. The primary assistant owns
  production edits, registrations, gates, small docs updates, commits, and CI
  observation.
- After an authorized push, monitor all checks for the exact SHA to completion.
  Pending, skipped, absent, or inaccessible required checks are unverified;
  preserve live handles across waits. Never post comments or dispatch/retry CI
  without authorization.
- Follow the [documentation rules](#documentation-rules) below; do not grow docs
  as a side effect of every restoration commit.
- Consult `work/refs/NBlood/source/exhumed/src/` (PCExhumed) and
  `work/refs/PowerslaveGDX` when helpful. Preserve attribution/licenses; source
  similarity never overrides PowerSlave's instructions or relocations.
- For allocation-history research, use the verified distinctions in
  [compiler buffer constraints](docs/COMPILER-BUFFER-MODEL.md). Fate's Watcom
  10.5 pin is not evidence for PowerSlave; use PowerSlave's own pinned compiler.
- A bounded docs/configuration request does not resume a paused restoration goal.

## Documentation rules

- Add a fact only if it changes a future restoration decision, prevents a known
  failed probe, or is needed to reproduce/verify the current build. Otherwise omit
  it. Identify the concrete future question it answers; if source, tests, or an
  existing command already answer it, link there instead of adding explanatory prose.
- Do not copy chat updates, plans, session chronology, temporary environment
  issues, or successful probe sequences into tracked docs. Keep them in ignored
  scratch when needed. Record hypotheses only as a brief next probe tied to an
  evidenced unresolved blocker; omit speculative tips and generic advice.
- Give each fact one home: current metrics/evidence in
  [progress](docs/C-RESTORATION-PROGRESS.md), unresolved failures in
  [attempts](docs/C-RESTORATION-ATTEMPTS.md), reusable methods in the relevant
  guide. Link to that home from skills and other docs instead of copying the text.
- Replace the progress snapshot; never append batch histories. Put completed-work
  summaries and validation results in commits, detailed logs/replays in ignored
  `work/`, and implementation/ABI contracts beside the source or verifier.
- Keep each failed-attempt note to roughly 2-4 sentences: target, nondefault
  flags or variant, first meaningful mismatch, next useful hypothesis, and one
  evidence path when needed. Merge related failures; do not enumerate equivalent
  spellings.
- Update an attempt only when evidence changes the next probe. Check current
  source/attribution before calling a gap unresolved; delete resolved notes.
  Preserve exact constraints that still matter, not their successful-fix history.
- Omit rolling test/fixture counts, per-batch byte totals, long instruction
  dumps, exhaustive case lists, repeated acceptance caveats, and workflow
  benchmark narratives. Refer to executable tests, inventories, and reports for
  those details.
- Prefer editing an existing section over adding a document or appendix. Do not
  update docs on every commit when the decisions, instructions, and metrics are
  unchanged.
- Default to no tracked documentation change for a code batch. Add only the
  smallest durable rule or blocker delta; a request to report progress does not
  authorize storing the report in docs.
- Apply these rules to READMEs, skills, generated docs, and code comments. Do
  not hide batch reports in comments or script docstrings.
- Keep commit messages to the change, its reason, and material validation or
  remaining limitations. Omit resolved failures, intermediate probes, repeated
  project rules, and previously reported accomplishments.
- Before committing, review the docs diff for duplication, stale claims, and
  unnecessary growth; check affected links. Keep essential ABI/domain
  constraints, reproducible commands, pinned provenance, and licenses even when
  shortening. Delete any sentence whose removal would not change a future
  action, constraint, or reproducible check.
