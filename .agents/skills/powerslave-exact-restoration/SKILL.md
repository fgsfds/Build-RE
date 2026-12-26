---
name: powerslave-exact-restoration
description: Verify readable PowerSlave and Exhumed C against all three DOS releases and preserve exact source-only executable builds.
---

# Exact PowerSlave restoration

Read [AGENTS.md](../../../AGENTS.md) and the relevant sections of the
[workflow](../../../docs/RESTORATION-WORKFLOW.md) once. Use matching-decomp
`match-binary` for candidate selection and `verify-reconstruction` for OMF
and LE comparisons. Keep the pinned local build and verifier authoritative.

- Prefer whole units and readable, defined C. Resolve the manifest's span and
  function selections for each release. Preserve assembly input to the
  [independent constructor](../../../docs/INDEPENDENT-BUILD.md).
- Compare each instruction and reachable entry including wrappers, shared
  tails and tables. Follow symbolic OMF fixups through to the LE site, class,
  width, addend and target. Check page splits and selector-only records.
  A matching size, site count or prefix cannot establish equivalence.
- Use the [compiler research skill](../powerslave-compiler-research/SKILL.md)
  for ABI or allocation questions. Keep probes separate from tracked inputs.
  Register verified code in `src/c/` and [c-units.json](../../../tools/inputs/c-units.json).
- Follow [acceptance](../../../docs/RESTORATION-WORKFLOW.md#acceptance) once
  per frozen batch. Check [source attribution](../../../docs/C-RESTORATION-PROGRESS.md#measured-coverage)
  separately from full executable identity and independent WLINK placement.
