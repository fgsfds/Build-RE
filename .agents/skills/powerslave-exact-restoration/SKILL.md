---
name: powerslave-exact-restoration
description: Restore self-contained PowerSlave/Exhumed assembly with pinned whole-executable verification and pause at full independence.
---

Read repository AGENTS.md and docs/EXACT-BUILD.md once. Current stage is complete
assembly restoration. The user requests pausing at 100% independent recreation,
without proceeding to C. The inherited builder remains
reference-assisted; do not label a matching output a self-contained build.

1. Check branch/status and choose bounded routines using Watcom debug symbols.
   Pin the release and reference SHA before analysis. Preserve source attribution.
2. Reconstruct readable instructions with symbolic branches and data bindings in
   src/. Do not emit raw instruction bytes or copy binary spans. Keep experiments
   under ignored work/ and version differences explicit.
3. Register new spans and bindings in tools/build_powerslave.py,
   tools/verify_source.py, and tools/inputs/source-spans.json. Derive expected
   sizes/hashes from verified references, never the candidate alone. Compare LE
   relocation sites and targets as well as code when adding address operands.
4. Run `python -B tools/verify_source.py`, then freshly build all three releases:
   `python -B tools/build_powerslave.py <references> --out work/verified-executables`.
   The builder checks pinned whole-file hashes and byte identity. Keep originals
   distinct from outputs. Tooling changes also need focused regression checks.
5. Record exact restored bytes with an explicit denominator and remaining copied
   payload/debug/stub dependencies in docs/RECONSTRUCTION.md. Do not include
   loader reserialization or opaque data in instruction-restoration percentages.
6. At 100% independent assembly recreation, verify all three complete-file pins
   and audit that building reads no original executable or copied payload/stub
   intervals. Then pause the goal as the user requested. Keep assembly on
   `main`, following the user's explicit authorization to merge the assembly
   branch and continue restoration there.
   Do not create a C-conversion branch or begin a C rewrite.

Use the workflow skill for serialized validation and direct CI monitoring,
and compiler-research for novel ABI questions. Work without subagents.
The primary assistant owns acceptance and unsigned progress pushes.
