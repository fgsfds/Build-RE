---
name: deer-exact-restoration
description: Apply matching-decomp to Deer-RE's bundled and historical source profiles and their DOS/4G relocations.
---

# Exact C restoration

Read [AGENTS.md](../../../AGENTS.md) and use the
[restoration workflow](../../../docs/RESTORATION-WORKFLOW.md). Use the installed
matching-decomp `match-binary` skill for source recovery and
`verify-reconstruction` for object, fixup and attribution checks.

1. Confirm the branch, local changes and the pinned original. Use
   `restore.py doctor`, `plan` and `context` to choose complete units.
2. Recover the calling convention and data types from callers, the supplied
   historical source and bound instructions. Probe in a private `work/` directory.
3. Compare compiler output, control flow, OMF addends and LE targets before
   integration. Check the entire enclosing public for shared paths. Keep the
   production owner until the replacement qualifies.
4. Select the [build profile](../../../docs/RESTORATION-WORKFLOW.md#source-profiles). Use focused batches during development. Finish once with the full clean
   image and tests. Keep declared data, assembly, inline helpers, guards and
   reused binaries separate from native C. Check the generated Markdown tables.
5. Follow [exact verification](../../../docs/EXACT-BUILD.md) for the standard
   CI command and alternate DOSBox runner. Leave game smoke disabled.
