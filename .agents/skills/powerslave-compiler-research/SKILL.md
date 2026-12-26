---
name: powerslave-compiler-research
description: Investigate PowerSlave and Exhumed Watcom code generation, ABI questions and mismatches across all three DOS releases.
---

# Compiler research

Use the [workflow](../../../docs/RESTORATION-WORKFLOW.md#match-and-iterate)
and matching-decomp's `match-binary` skill for an active restoration task.
Open `compiler-forensics` for a compiler or toolchain question. Check the
[PowerSlave pins](../../../tools/inputs/c-units.json) before reusing a
sibling project's idea.

- Capture the relevant target ranges, caller contracts, symbols and fixups.
  Compare the first meaningful mismatch and predict what a change should do.
  Batch distinct tests of that prediction. Switch targets when further
  variants stop adding evidence.
- Model width, signedness, truncation, wrapping, alignment, pointer bounds and
  volatile accesses explicitly. Never depend on signed overflow or invalid
  shifts. Preserve partial-register effects, outgoing arguments, cleanup,
  shared returns and nonreturning paths.
- An empty ABI auxiliary may express a truthful register contract. Document
  inputs, outputs and clobbers. Reject false results, invented clobbers and
  hidden stack effects. Count emitted assembly separately.
- Use the [compiler environment](../../../docs/RESTORATION-WORKFLOW.md#compiler-environment)
  and the [exact checks](../powerslave-exact-restoration/SKILL.md). Keep
  commands, sources, object hashes and the first divergence in ignored
  `work/`. Record a [blocker](../../../docs/C-RESTORATION-ATTEMPTS.md) only
  if it changes the next experiment.
