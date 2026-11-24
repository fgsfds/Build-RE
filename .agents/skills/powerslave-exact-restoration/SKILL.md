---
name: powerslave-exact-restoration
description: Restore self-contained PowerSlave/Exhumed assembly first, then exact production C replacements, with pinned whole-executable verification.
---

Read repository AGENTS.md and docs/EXACT-BUILD.md once. Current stage is complete
assembly restoration before exact C conversion. The inherited builder remains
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
6. After complete independent assembly exists, create a separate C-conversion
   branch from the completed assembly and push C work there. Keep assembly
   restoration on `main`. Probe exact C with a separately
   established historical compiler pin. Compare full code and LE relocations;
   integrate into the real production path only after whole-file acceptance.
   Preserve assembly until its replacement qualifies. Behavior-only C is scratch.

Use the coordination skill for delegation and compiler-research for novel ABI
questions. Parent owns production acceptance and unsigned progress pushes.
