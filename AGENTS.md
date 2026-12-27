# EPB-RE agent instructions

- Work in English on `main` unless directed otherwise. Keep `assembly` as the
  original assembly baseline. Bounded setup work leaves paused goals paused.
- Read [epb-exact-restoration](.agents/skills/epb-exact-restoration/SKILL.md)
  once per restoration task. Load relevant `matching-decomp` skills and
  references on demand. Use Python 3.12 and start with
  `python tools/restore.py context <source-or-unit> --details`.
- [Plan a batch](docs/RESTORATION-WORKFLOW.md#plan-a-batch) across game,
  engine and runtime code. Prefer readable, defined C, truthful ABI contracts
  and complete translation units. Use the [Ghidra workflow](docs/RESTORATION-WORKFLOW.md#ghidra-tools)
  when source is missing or misleading. Keep probes and logs in ignored `work/`.
- Preserve [binary provenance](docs/reconstruction.md#binary-dependencies)
  and supported hand assembly. Aim for 80% source recovery and 20% toolchain
  and [conventional build migration](docs/reconstruction.md#conventional-build-migration).
  Keep the exact build as default until both releases pass every promotion check.
- Serialize this checkout's windowless DOSBox Staging sessions. Confirm exit
  before the next launch. Leave other checkouts alone. Skip gameplay smoke.
- Probe complete sections while iterating. Freeze inputs and run
  `python tools/restore.py validate --build work/restoration-build` once per
  acceptance checkpoint. Use `--full` for tooling and periodic regressions.
  Both production `GAME.EXE` files must match byte for byte, including LE
  relocation sites, classes, targets and order. Never change the pins to pass.
- [Refresh coverage](docs/RESTORATION-WORKFLOW.md#working-loop) when attribution
  changes. Report standalone and inline assembly, retained assembly and
  precompiled CODE separately for each release. Follow the [documentation policy](#documentation-policy).
- Use [routing](docs/RESTORATION-AGENTS.md) and `epb-restoration-coordination`
  for independent research or review. Use `epb-compiler-research` for novel
  compiler or ABI hypotheses. Keep deterministic work, production edits,
  acceptance and publication with the integrator.
- Sign focused commits as fgsfds <4870330+fgsfds@users.noreply.github.com>
  with key `141D19E46490A9B1`. Include verification results. Publish only when
  authorized. [Watch CI](docs/RESTORATION-AGENTS.md#ci-observation) for the exact
  pushed SHA and resolve failures before publishing again.

## Documentation policy

- Default to no tracked docs change for a code batch. Save only facts that change
  a future restoration decision, prevent a known failed probe, or are necessary
  to reproduce/verify the build. Routine progress belongs in chat. A batch needs
  no docs entry unless it changes such a fact or a required generated snapshot.
- Give each fact one home: current metrics/evidence in
  [progress](docs/C-RESTORATION-PROGRESS.md), unresolved failures in
  [attempts](docs/C-RESTORATION-ATTEMPTS.md), reusable methods in the relevant guide,
  and implementation/ABI contracts beside source or verifiers. Link instead of
  repeating facts, including in skills. Prefer executable checks to prose that
  restates tested behavior. Keep inventory schemas free of narrative.
- Replace snapshots; never append batch histories. Keep plans, handoffs, session
  chronology, temporary environment issues, probe sequences and full logs in
  ignored `work/`; never copy chat transcripts or compaction summaries into tracked
  docs. Omit generic advice, speculation, exhaustive case lists,
  rolling test counts, per-batch byte totals and workflow benchmark narratives.
- Record a failed attempt only if it rules out a plausible approach or provides
  a reproducible mismatch and an evidenced next probe. Use 2-4 sentences: target,
  nondefault flags/variant, first meaningful mismatch, next probe and one evidence
  path if needed. Merge equivalent failures. Check current source/attribution
  before retaining a gap; inconclusive trials and routine errors stay in `work/`.
- Remove resolved blocker notes in the same change; do not archive success stories
  or failed variants that are now solved. Preserve only still-relevant constraints
  in their proper home. Update an unresolved note only when its next probe changes.
- Edit existing sections before creating files or appendices. A new finding should
  normally fit within 100 words; exceed this only for necessary commands, ABI/domain
  constraints, pinned provenance or licenses. Never add per-batch reports, duplicate
  checklists, summaries of summaries, or boilerplate entries saying nothing changed.
- Apply these rules to READMEs, skills, generated docs, code comments and subagent
  assignments/output. Do not hide batch reports in comments or script docstrings.
  Request actionable findings and evidence paths; allow "no durable finding"
  instead of requiring filler.
  Distill useful findings instead of pasting handoffs. Commit messages
  cover the change, reason, material validation and remaining limitations, without
  intermediate probes, resolved failures, repeated rules or prior accomplishments.
- Before committing, inspect the docs diff: every addition must answer a concrete
  future question unavailable in existing source/tests/docs. Remove stale or
  duplicate text and check affected links. Leave unchanged decisions and metrics
  alone. Docs-only cleanup should reduce narrative text; any net growth must supply
  missing actionable information, not additional policy or reporting ceremony.
  Delete any sentence whose removal would not change a future action, constraint
  or reproducible check.

## Historical source references

Use [source references](docs/BUILD-SOURCE-REFERENCES.md) for Build Engine
algorithms, types and compiler idioms. Check relevant changes in related projects
such as Deer-RE, Fate-RE, Blood-RE and Redneck-Rampage-RE for reusable work.
Preserve attribution and licenses, then prove both EPB placements independently.
