---
name: lot7p-exact-restoration
description: Recover matching Lot7P C on main and verify code, inline assembly, LE fixups and all five production images.
---

# Both editions and the shared launcher

Use [the workflow](../../../docs/RESTORATION-WORKFLOW.md#plan-a-batch) and
matching-decomp for the current unit. Keep the accepted assembly as an
independent control through [whole-image acceptance](../../../docs/RESTORATION-WORKFLOW.md#acceptance).

- Establish [compiler, flags and ABI](../../../docs/RESTORATION-WORKFLOW.md#pinned-compiler-profiles)
  for the module. Prove interior entries, truncation, carry, high products,
  register effects, stack cleanup and shared returns. Avoid undefined C.
- Trace storage through reader widths, strides and writes. Check the real
  object and public spelling. The current readonly mask example emits
  in `_TEXT`/CODE with a leading underscore. Check each new declaration
  separately. Keep machine instructions out of data arrays.
- Distinguish accepted C instructions, declared data and mixed or inline
  assembly. Check which build mode produced `C-ATTRIBUTION.JSON` and its
  file denominators. Use the [coverage rules](../../../docs/RESTORATION-WORKFLOW.md#measured-coverage)
  for displayed percentages. Count overlap once.

Update [reconstruction notes](../../../docs/RECONSTRUCTION.md) only for
durable findings. Follow [AGENTS.md](../../../AGENTS.md) for publication.
