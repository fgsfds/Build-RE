---
name: powerslave-compiler-research
description: Research byte-identical Watcom C replacements for PowerSlave/Exhumed assembly, with defined C semantics and exact LE relocation evidence across all three releases.
---

# Exact compiler research

All paths below are repository-relative. This shared skill supplements, rather
than replaces, `.agents/skills/powerslave-exact-restoration/SKILL.md`.

## Start from evidence

1. Confirm the task is active and the candidate compiler setup is isolated in
   `work/`. Do not assume Fate's Watcom 10.5 pin applies to PowerSlave; use
   PowerSlave's own verified compiler pin.
2. Inspect the target assembly in `src/`, the span/relocation expectations in
   `tools/inputs/source-spans.json`, symbol addresses in
   `tools/inputs/debug-metadata.json`, and any relevant note in
   `docs/C-RESTORATION-ATTEMPTS.md`.
3. Consult `docs/WATCOM-IDIOMS.md` and `docs/COMPILER-BUFFER-MODEL.md` as needed,
   and cross-reference `work/refs/NBlood/source/exhumed/src/` or
   `work/refs/PowerslaveGDX` with attribution; similar source does not establish
   byte identity.
4. Record the compiler flags, source/object hash, expected complete spans, and
   LE sites/targets before changing a candidate.

## Design a falsifiable probe

- State the semantic operation, suspected compiler decision, expected
  instruction change, and a bounded experiment budget (normally 1 probe, at most
  3 distinct variants).
- Prefer a whole readable C routine when feasible.
- Separate algorithm differences from ABI, allocation, scheduling, and encoding
  differences. Inspect the first meaningful instruction/LE mismatch, not merely
  an earlier changed branch displacement.
- Try small standalone idioms before repeatedly perturbing a large function.
  After 3 failed distinct variants, stop and summarize in `work/` (or update
  `docs/C-RESTORATION-ATTEMPTS.md` if it is a durable blocker). Do not repeat
  equivalent expression spellings or previously rejected flag matrices.

## Preserve C validity

- Model signedness, word widths, truncation, wrapping, pointer/object bounds,
  alignment, and volatile memory accesses explicitly.
- Never use signed overflow or an out-of-range C shift to imitate x86 behavior.
- Empty ABI auxiliaries may constrain registers without emitting instructions;
  document their input/output and conservative clobber contracts. Do not hide
  required behavior behind a false constant/result or untracked stack effects.
- Treat partial registers, outgoing arguments, custom stack cleanup,
  nonreturning continuations, and shared returns as explicit ABI questions.

## Verify

1. Run the probe in `work/<unique-name>` using the pinned windowless DOSBox +
   Watcom compiler. No game smoke.
2. Compare all assigned spans and LE sites/targets across all three releases.
   Partial prefixes, matching relocation counts, object size, or behavior-only
   results do not qualify.
3. Save candidate source, commands, flags, logs, hashes, and the first mismatch
   under `work/` before restoring an unsuccessful edit.
