---
name: epb-exact-restoration
description: Restore EPB assembly sections to compiler-generated C while preserving both pinned DOS GAME.EXE builds and their LE relocations.
---

# Both GAME.EXE releases

Follow the [working loop](../../../docs/RESTORATION-WORKFLOW.md#working-loop)
once per frozen batch. Load matching-decomp for the current question.
Start from `python tools/restore.py context <source-or-unit> --details`.

- Use [registration and storage](../../../docs/RESTORATION-WORKFLOW.md#registration-and-storage)
  for complete runtime sections or pinned historical CODE sections. Keep
  the NASM baseline or historical OMF section as the independent probe
  oracle. Arbitrary leaf slicing and startup replacement are unsupported.
- Derive widths, ABI, side effects, padding, interior entries, shared
  returns and table ownership for both releases. Watcom 10.5 startup
  identifies one member. Establish the game compiler independently.
- Probe bytes and complete relocation tuples in every placement. Preserve
  the oracle until another independent comparison exists. Confirm the
  production build selects the intended C sections without game assets or
  original executable inputs.
- Run `validate` for both complete images. `--exact` is the default and
  `--full` adds tooling tests. Check freshness with `doctor`, then
  [measure authored instructions](../../../docs/RESTORATION-WORKFLOW.md#authored-instruction-accounting).
  A focused probe alone earns no production credit.
