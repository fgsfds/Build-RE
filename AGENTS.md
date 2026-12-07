# Lot7P-RE agent instructions

- Keep code documentation and reports in English. Work on `c-restoration` for
  C conversion; never modify the default branch. Author: fgsfds
  <4870330+fgsfds@users.noreply.github.com>; sign with `141D19E46490A9B1`.
  Follow existing user authorization for publication.
- Use [lot7p-exact-restoration](.agents/skills/lot7p-exact-restoration/SKILL.md)
  once per restoration task. Read only the relevant source, blocker and
  [workflow](docs/RESTORATION-WORKFLOW.md) sections, including its
  [Ghidra workflow](docs/RESTORATION-WORKFLOW.md#ghidra-tools) for unfamiliar code.
- Prefer readable, defined C. Preserve the accepted assembly baseline and exact
  instructions, LE sites, objects, targets and record widths. Behavioral
  equivalence or source similarity alone is insufficient.
- Production uses `tools/build_game.py` and the static build manifest. Qualify
  complete replacements and rebuild all four games and the shared launcher
  against pinned hashes. Keep the isolated source-only build passing without
  originals or the reference parser/verifier.
- Use pinned Watcom in windowless DOSBox. Serialize launches owned by this
  checkout, including children, and confirm exit before another launch. Leave
  other repos' isolated builds alone. Skip gameplay smoke for the current goal.
- Keep probes and full logs in ignored `work/`; freeze source/tool inputs during
  gates. Follow the workflow for acceptance and separate C instructions, C data,
  inline assembly and unclassified bytes. Update coverage only from accepted evidence.
- [Research/review profiles](docs/RESTORATION-AGENTS.md) serve independent questions.
  Default to 0–2 useful children with bounded fresh context. The integrator owns
  shared edits, registries, gates, small docs updates, commits and CI observation.
  Load coordination/compiler research only when applicable.
- After an authorized restoration push, observe checks for the exact SHA using
  the routing guide. Pending or missing required checks are unverified; retain
  live handles across waits. An empty status list is not a running check.
- Consult the [historical sources](docs/RECONSTRUCTION.md#historical-sources)
  before repeating source research. Preserve attribution/licenses; shared Build
  or audio code never overrides Lot7P's instructions or relocations.
- Bounded docs/configuration work does not resume a paused restoration goal.

## Documentation rules

- Default to no tracked docs change for a code batch. Save only facts that change
  a future restoration decision, prevent a known failed probe, or reproduce a
  necessary build/check. Routine progress belongs in chat or ignored `work/`.
- Give each fact one home: README for current coverage/build entry points;
  [attempts](docs/C-RESTORATION-ATTEMPTS.md) for unresolved failures; the relevant
  guide for reusable methods; source/verifiers for implementation and ABI
  contracts. Link instead of repeating facts, including in skills.
- Replace snapshots; never append batch histories. Keep plans, handoffs, session
  chronology, temporary environment problems, probe sequences and full logs in
  scratch. Do not copy chat transcripts or compaction summaries into tracked
  docs. Omit speculation, rolling test counts and per-batch byte totals.
- Record a failed attempt only when it rules out a plausible approach or gives
  a reproducible mismatch and an evidenced next probe. Use 2–4 sentences: target,
  unusual flags/variant, first meaningful mismatch, next probe and one evidence
  path if needed. Merge equivalent failures; routine errors stay in scratch.
- Remove resolved blocker notes in the same change. Keep remaining constraints
  in their proper home; update unresolved notes only when the next probe changes.
- Edit existing sections before creating files or appendices. New findings
  normally fit within 100 words, except necessary commands, ABI/domain bounds,
  pinned provenance or licenses. Prefer executable checks to prose inventories.
- Apply these rules to READMEs, skills, generated docs, code comments and agent
  assignments/output. Request actionable findings and evidence paths; allow
  "no durable finding". Distill handoffs instead of pasting them.
- Before committing, inspect the docs diff and links. Remove stale/duplicate
  text and leave unchanged metrics alone. Each addition must answer a concrete
  future question; docs cleanup should shrink narrative unless it supplies
  missing actionable information. Use Git history for chronology.

## Provenance

Adapted from the user-designated Fate-RE checkout. See
[AGENT-GUIDANCE-ORIGIN.md](docs/AGENT-GUIDANCE-ORIGIN.md).
