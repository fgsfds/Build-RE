# Matching C restoration workflow

Continue C restoration on `c-restoration` using 64-bit Python and pinned tools.
Use windowless DOSBox, serialize compiler launches owned by this checkout, and
confirm exit before another launch. Leave isolated builds for other repos alone.
Skip gameplay smoke for the current restoration goal.

Work with the primary assistant only; do not spawn or resume subagents.

## Choosing a matching C implementation

Use historical source (such as PCExhumed in `work/refs/NBlood/source/exhumed/src/`
or `work/refs/PowerslaveGDX`) and the pinned binaries as complementary evidence;
current assembly is not a required starting point. If source is missing or
misleading, decompile the target routine directly from the binary and recover
its boundaries, types, ABI, and control flow from callers and data uses.
Ghidra drafts and behavioral matches are hypotheses; production needs exact
instructions and LE relocation classes, sites, and targets across all three
releases (`powerslave-us-retail`, `exhumed-eu-retail`,
`powerslave-1996-09-24-modified`).

At the first mismatch check load width/promotion, preceding live registers,
branch destinations, and OMF symbol/addend. Distinguish allocation, scheduling,
and encoding failures. Read [Watcom techniques](WATCOM-IDIOMS.md) and
[unresolved attempts](C-RESTORATION-ATTEMPTS.md) before another probe. Never use
undefined C, false clobbers, or arbitrary opcode patches to force a match.

## Discover and probe

- Inspect target spans and relocations in `tools/inputs/source-spans.json` and
  symbol addresses in `tools/inputs/debug-metadata.json`.
- Keep C probes in ignored `work/` (e.g. `work/c-probe/`) and hash-verified
  reference binaries separate from output.
- Parse compiled `.obj` files with `tools/omf_sections.py` and `tools/omf_fixups.py`,
  link against `tools/inputs/debug-metadata.json` for all three releases, and
  compare every byte and relocation site/target against the pinned spans.
- Update `docs/C-RESTORATION-PROGRESS.md` only when the C coverage snapshot or
  compiler pin changes, and `docs/C-RESTORATION-ATTEMPTS.md` only for active
  unresolved blockers.

## Ghidra tools

Prefer the [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle)
when available: it packages Ghidra 12.2 with `lx-loader`, GhidraDosToolbox,
GhidraMCP, and ReVa. Load the hash-verified original LE executable (`PS.EXE` /
`EXHUMED.EXE`) with `lx-loader`; verify segment bases, object permissions, and
relocation sites/targets against `tools/inputs/source-spans.json` and
`tools/inputs/debug-metadata.json`. Use DosToolbox for DOS stub/interrupt
context. If the bundle is unavailable, use installed headless Ghidra; use
BinaryLoader only for extracted raw spans, not the LE executable.

Use GhidraMCP/ReVa for bounded function, caller, reference, and data queries.
Keep their endpoints on localhost; script tools execute inside Ghidra. Export
only needed pseudocode, callers, relevant data, and on-disk bytes to ignored
`work/`. Ghidra output guides hypotheses; Watcom and relocation-aware checks
(`tools/c_restoration.py`) decide acceptance. Optional LLM/cloud decompilers are
not required.

REA is optional and does not load LE/LX. Use it only for extracted raw x86 spans
or comparison inputs it supports; its decompilation and references are hints,
not LE-aware results. Do not use it to establish relocation classes, function
boundaries, or byte matches. For unsupported inputs, use Ghidra on the original
LE file and the repository's relocation-aware metadata. Keep Ghidra drafts, REA
output, and guessed types out of acceptance records until callers, bytes, and
typed fixups agree.

## Integrate and accept

1. Register verified C modules in `src/c/` and `tools/inputs/c-units.json`.
2. Run `tools/c_restoration.py` to compile and verify all registered C units
   against all three releases.
3. Run `tools/verify_source.py`, `tools/build_source_only.py --out work/source-only-executables`,
   and `python -m unittest discover -s tools/tests`.
4. Commit unsigned (`git -c commit.gpgsign=false commit`) as
   `fgsfds <4870330+fgsfds@users.noreply.github.com>`, push to `origin/c-restoration`,
   and monitor all push-triggered CI workflows for the exact full SHA.

Follow the [documentation rules](../AGENTS.md#documentation-rules) when saving findings.
