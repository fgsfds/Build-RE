# EPB-RE agent instructions

- Keep instructions, restoration notes and reports in English.
- Work on the requested restoration branch (`c-restoration` for this setup).
- Use fgsfds <4870330+fgsfds@users.noreply.github.com> and sign commits with key `141D19E46490A9B1`, following the user's repository policy. Do not inherit Fate-RE's unsigned-commit exception. Publish only when authorized.
- For exact C restoration, read [epb-exact-restoration](.agents/skills/epb-exact-restoration/SKILL.md) once per task and follow relevant references as needed.
- Keep triage, ready probes, deterministic checks, CI observation and small documentation edits with the integrator. Delegate only an independent compiler hypothesis or meaningful C/ABI/verifier question; see [routing](docs/RESTORATION-AGENTS.md) and the selected TOML profile.
- Keep probes under ignored `work/` directories. Assign disjoint scratch and routines when delegating. The integrator owns production edits, acceptance, inventories, metrics and publication.
- Prefer ordinary compiler-generated C over handwritten inline assembly. Use defined integer, pointer and ABI semantics.
- C replacements must enter the existing production build and preserve both pinned `GAME.EXE` releases byte for byte, including LE relocation sites, classes, targets and ordering. Do not create a separate C-only production executable or change expected hashes to accept a mismatch.
- The Watcom 10.5 compiler is a pinned research tool, not proof of the original compiler for all EPB game objects. Preserve the documented provenance and unknowns in [reconstruction](docs/reconstruction.md).
- Run `python tools/restore.py validate --build work/restoration-build` for acceptance. It rebuilds current production sources and verifies both executables. Hashing old output alone is insufficient. Use `--full` for tooling changes and periodic regression checkpoints.
- Use `context` and `probe` for bounded evidence. If source is missing or misleading, follow the [Ghidra workflow](docs/RESTORATION-WORKFLOW.md#ghidra-tools) to recover a candidate from the verified binary. Drafts and focused probes are not whole-image acceptance; EPB still requires complete-section registration.
- Follow the [documentation policy](#documentation-policy) when recording restoration evidence and progress.
- Keep commits focused and include verification results.
- Keep reusable skills under `.agents/skills/`. Use `epb-restoration-coordination` for delegation and `epb-compiler-research` for novel compiler/ABI hypotheses. Default to 0-2 useful children within host limits, with bounded fresh context and profile settings; no worker quota.
- Serialize compiler sessions owned by this checkout; run DOSBox Staging windowlessly, confirm exit before another launch, and skip game smoke. Leave isolated builds in other repos alone. Bounded docs/configuration work does not resume a paused restoration goal.
- After an authorized push, observe CI for its exact SHA through paginated push-run/job APIs. Pending or absent required checks are unverified. Report additional failures and resolve unknown required/optional policy before claiming overall success.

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

Consult [source references](docs/BUILD-SOURCE-REFERENCES.md) for Build Engine algorithms, types and compiler idioms. Similarity never replaces exact binary and relocation verification; preserve attribution and licenses.
