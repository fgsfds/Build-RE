# Exact C restoration

Restore on `c-restoration`. The existing production build must reproduce both pinned executables, including LE relocation sites, classes, targets and order. Watcom 10.5 is a research compiler; its startup provenance does not establish the compiler for every game object. See [reconstruction](reconstruction.md).

Follow the repository [documentation policy](../AGENTS.md#documentation-policy) for note scope, brevity and evidence placement.

## Choosing a matching C implementation

Historical source and the pinned binary are complementary evidence; existing assembly is not a required starting point. Recover missing or misleading source directly from the binary, using callers and data consumers to establish boundaries, types and ABI. At the first mismatch distinguish load width/promotion, live-register allocation, scheduling, encoding and OMF symbol/addend errors. Read the relevant [stopped attempt](C-RESTORATION-ATTEMPTS.md) before another bounded probe.

## Ghidra tools

Prefer [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle) when available, with its LE/LX loader, DosToolbox and GhidraMCP/ReVa integrations. Check the installed components rather than assuming a bundle version or loader is present.

1. Hash the original `GAME.EXE` and select retail/update against [versions.json](../tools/inputs/versions.json). A reconstructed executable is suitable only after independent verification against that pin; keep the analysis reference separate from changing build output.
2. Import the executable with `lx-loader`, not BinaryLoader. Verify x86 little-endian32, object bases, permissions, entry point and relocated operands against the selected version. Use DosToolbox for DOS stub/interrupt context; do not mistake the stub's16-bit view for the32-bit LE program.
3. For a registered unit or runtime source, run `python tools/restore.py context <source-or-unit> --details`. For an unregistered historical object, consult [OMF layout](../tools/inputs/omf/layout.json) and its pinned module. Distinguish virtual addresses from object-relative bindings; compare loaded references with the original on-disk bytes and typed LE fixups.
4. Start with a string, filename, dispatch slot or interrupt and follow cross-references through callers and consumers before naming code or fields. Derive widths, strides, bounds and units from accesses; trace script continuations and timer reset/state transitions. Match versions by normalized signatures only as a lead, then verify each image's hash and call paths.
5. Use GhidraMCP/ReVa for bounded function, caller, reference and data queries. Keep endpoints on localhost: script tools execute inside Ghidra. Export only relevant pseudocode, bytes and evidence to ignored `work/`; label inferred names/types as hypotheses.

An installed Ghidra with an LE/LX loader is the fallback when the bundle is unavailable. BinaryLoader is only for extracted raw spans with a recorded load base and relocation state, never the complete LE executable; such spans may omit callers or continuations. Optional REA/LLM drafts follow the same evidence rules and require a supported input format.

EPB currently has no `context --reference`, `--dependencies`, `--ghidra-dir`, mapped-image exporter or `FateContext.java`. Do not copy Fate's headless packet commands, image names or offsets into this checkout. Use the verified LE import above until an EPB exporter is separately implemented and validated.

Treat pseudocode as a hypothesis; only the placement and whole-image gates below qualify a C replacement.

## Working loop

1. Read `AGENTS.md`, the relevant repository skill, [stopped attempts](C-RESTORATION-ATTEMPTS.md), and the target's original callers/data consumers.
2. Run `context`, derive the actual ABI/bounds/relocations, and keep a bounded hypothesis in ignored `work/<batch>/`. Retain source, flags, input/tool hashes, objects, logs and first meaningful differences. Stop after three failed variants per hypothesis or the first useful answer.
3. Register only a complete runtime section or complete pinned historical CODE section. Prefer defined C and truthful register contracts; preserve returning error handlers, faults, alias/store order and partial-register state. Count necessary machine boundaries as assembly.
4. Run the complete placement probe, then rebuild both production images for acceptance. A size match, matched prefix or old output hash is insufficient.
5. Refresh measured coverage when attribution changes; save an unresolved note only if it changes the next probe. Follow the documentation policy rather than adding a batch report. Commit/sign per `AGENTS.md`; after an authorized push, follow [CI observation](RESTORATION-AGENTS.md#ci-observation).

```text
python tools/restore.py context <source-or-unit> --details
python tools/restore.py compile --build work/<batch>
python tools/restore.py probe <unit> --build work/<batch>
python tools/restore.py validate --full --build work/restoration-build
python tools/restore.py doctor --build work/restoration-build
python tools/restoration_coverage.py --build work/restoration-build
```

`validate` always rebuilds/checks both golden sizes and SHA-256 values from `tools/inputs/versions.json`, plus LE records. `--full` also runs tooling tests; use it for tooling changes and periodic regression gates. `doctor` checks a passing report against current inputs/outputs. None runs gameplay smoke. Serialize compiler sessions owned by this checkout; use the shared windowless DOSBox Staging runner and wait for its process to terminate before another launch. Leave isolated builds in other repos alone. Routine setup does not resume a paused goal.

## Registration and storage

The authoritative registry is [restoration-units.json](../tools/data/restoration-units.json). Copy a relevant real entry after independently deriving the new target:

- `source`: C path under `src/`, without `.c`; `name`: unique DOS alias, at most eight lowercase characters; `flags`: target-specific compiler profile.
- Runtime placement: `source` identifies the NASM oracle; `address` disambiguates repeated placements. Outer `section` selects the compiled section.
- Historical placement: `omf.sha256`, `omf.section` and `address` identify the original complete CODE section. Outer `section` still selects the compiled section. Original objects remain hash-checked probe oracles.
- `bindings`: LE object number and object-relative offset, not a virtual address. Own global/private entry bindings must agree with compiled offsets. Caller searches must cover both address conventions.
- `instruction_ranges`: ordered `[offset,length]` pairs covering only audited instructions; gaps are tables/padding. No arbitrary leaf slices, startup overlays or unqualified multi-section composition.
- `data_sections`: pairs of compiled/original section indices. Nonrelocated DATA must match bytes, size, class/name and all independently derived base/symbol bindings. Original DATA remains in the image. Relocated DATA is unsupported; retain it in its original owner when possible.
- `bss_sections`: opt-in pairs of original/compiled BSS sections. Require matching complete public/private definitions and zero extents, no relocations, an unambiguous native base, and an extent wholly beyond file-backed pages inside the original virtual object. This adds no storage and proves no C-level bounds or alias safety.

A referenced owned nonempty DATA/BSS section cannot bypass its ownership gate through a local-symbol fixup. Inspect the actual schema in `tools/c_restoration.py`; do not copy Fate addresses or infer unsupported features.

## Authored-instruction accounting

For complete historical CODE or an explicitly addressed runtime section, a placement's `inline_assembly` has exactly:

| Field | Meaning |
| --- | --- |
| `sources` | Every transitive source/header SHA-256, with CRLF normalized to LF. |
| `declarations` | `path:aux_name` hashes from `tools/inline_audit.py`. |
| `code_sha256` | Complete unbound compiled CODE hash. |
| `ranges` | Ordered `{offset,bytes,declaration}` records; include entire relocation operands. |

Manually map every authored declaration/site and distinguish compiler routing from literal instructions. Pins must cover all declarations, stay inside instruction ranges and never cut an operand. Source/header/code changes require fresh review and pins. Unsupported/raw/computed assembly stays conservatively unqualified; native continued/semicolon-free pragmas are still detected. Runtime audits also require `instruction_ranges`; their instruction/data totals must agree with the native NASM listing. Unaudited mixed replacements retain conservative whole-section accounting.

Coverage separates compiler C, standalone assembly, authored inline assembly, unaudited mixed risk, data/padding and opaque historical CODE. `c_from_omf` is already included in `c`. Neither original object provenance nor a partial research ledger grants C credit.

## Useful compiler rules

- Qualify flags per module. `/5r /s /ot /or /bt=dos /mf /r` matches the game random utility; `/mf` also preserves its original OMF group frames where `/ms` only matched final bytes. `/ol` matters for MPU polling loops. `/of+` forces EBP; `/of` alone does not.
- `inp/outp/inpw/outpw` and `_disable` have matched native instructions. `_enable` adds CLD. Word-output engine substitution is qualified separately; byte setup still differs.
- Register-only aux identities emit no authored instructions, but do not reserve a register across C temporaries. Prove each producer, all consumed bits and every intervening operation/callee. A byte result is not an initialized full word. Never assign/read a C scalar in different arguments of one call.
- Initialized unions/byte views can preserve partial-register phases. Do not invent high bits, unused operands, false clobbers or return types to influence allocation. EBP input auxiliaries are rejected in the recorded probes.
- `__based(__segname("_CODE"))` selects current CODE; literal `_TEXT` creates another section and can introduce selector setup. CODE literals remain data. `#pragma data_seg("CONST","DATA")` can place named literals, subject to the normal ownership gate.
- Preserve actual stack/FPU/FLAGS contracts. Paired PUSHF16/CLI/POPF16 boundaries change ESP by -2/+2 and require a fixed valid frame, balanced child calls, no unsafe ESP-relative C access while biased, and restoration on every returning path. Keep live DOS carry inside an audited boundary.
- Compiler-widened loads do not alone prove a C overread: a valid halfword access within an eight-byte union can become a masked DWORD load. Conversely, early machine mismatch does not justify an oversized `memcmp` source span.

## Evidence and tools

Coverage changes update the current snapshot, not a batch history. Timing estimates use recorded C totals and actual completion times, including zero-credit research, tests and CI overhead; subtract recorded pauses only. A docs-only update creates no restoration timing sample.

The build cache checks transitive sources/headers, flags, compiler/runner identities, commands, timezone, logs and object hashes; failed compiles cannot reuse an earlier success. Inputs must stay stable through acceptance. Headers are flattened by DOS basename; conflicts and unresolved/computed includes fail. Compare code/relocations rather than assuming whole OMF files are timestamp-stable.

NASM, Watcom, W32RUN and DOSBox identities/licenses are pinned in [inputs.sha256](../tools/inputs.sha256). The recovery/runner tooling was adapted from Fate-RE `c89786694055b284ea2d57598e44ebbc02cb3bf9`; normal builds need no original Watcom media. Keep detailed logs in `work/`, successful contracts beside source, failed next-step clues in [attempts](C-RESTORATION-ATTEMPTS.md), and shared-engine reproduction in [source references](BUILD-SOURCE-REFERENCES.md).
