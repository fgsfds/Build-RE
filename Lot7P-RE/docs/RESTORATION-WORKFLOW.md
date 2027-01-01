# Matching C restoration workflow

Work in `Lot7P-RE` on `main` with Python 3.12. The original assembly history
is on `Lot7P-RE/assembly`. Keep reference files outside production inputs.

## Matching-decomp

Load the relevant installed skill and its specific guide. Keep the plugin
out of construction. Local pins and checks determine acceptance.
For these PowerShell examples, set `$skill` to the loaded `SKILL.md` path.

```powershell
$scripts = (Resolve-Path -LiteralPath (Join-Path (Split-Path -Parent $skill) '../../scripts')).Path
$rekit = Join-Path $scripts 'rekit.py'
python -B $rekit --help
```

For a reusable issue, follow the plugin's `references/maintenance.md`.
If the plugin is unavailable, use local checks and flag missing evidence.

## Project checks

Keep the accepted assembly as independent evidence. Verify both editions
of each game and both copies of the shared MZ launcher. Count `75.EXE` once
in [combined measurements](#measured-coverage). Check the build mode and
denominators in `C-ATTRIBUTION.JSON`. Only verified C instructions count.
Check actual segment and public spelling for each declaration. The current
readonly mask uses `_TEXT`/CODE and a leading underscore.

Use [pinned profiles](#pinned-compiler-profiles) and a focused
`batch --reuse-checks` before [acceptance](#acceptance) with `batch --finish`.
Check [Deer-RE](../../Deer-RE/README.md) and
[Fate-RE](../../Fate-RE/README.md) at checkpoints. See
[guidance origins](AGENT-GUIDANCE-ORIGIN.md).

Use the [TekWar and Witchaven comparisons](RECONSTRUCTION.md#tekwar-and-witchaven)
for matching Build routines. Check the caller, data layout and ordered
bindings before adapting code. Preserve the original notices. These
optional references add no build inputs or source credit.

To reproduce the comparison, point `$tekwar` and `$whaven` at the pinned
trees with original file bytes, and `$binaries` at the DOS archive's
`binaries` directory. The [standalone checker](https://github.com/fgsfds/Fate-RE/blob/bd8d66ba2df291ff7b4780438cc1d3ecf661f80c/tools/compare_capstone_build.py) uses
matching-decomp's `omf-candidates`. It records each public, its
address and its resolved operands in ignored reports.

```powershell
python -B ../Fate-RE/tools/compare_capstone_build.py tools/capstone_build.json $binaries $tekwar $whaven --rekit $rekit --reports work/capstone-build
```

## Focused attempts

With matching-decomp 2.5.248 or newer, run one lookup per family.

```powershell
python -B tools/restore.py context available_stack_bytes src/game/buffer_emit_byte.asm --rekit $rekit
```

Pass only a trusted installation. The command loads its reporting helper,
prints short rows and saves full JSON in ignored `work/contexts/`. Failed
selectors remain visible and return nonzero. Omit `--rekit` for native JSON.
Refresh after edits. With matching-decomp 2.5.250, identical display text
can refer to an earlier summary. Check the saved records independently.

Run small or exhaustive families in one pass. For a single flag profile
where one match is enough, the plugin's `probe --pilot auto` runs all
inputs below 64 and samples 16 otherwise. Put the control first. Resume
without the pilot for full coverage. Count startup and resume time together.
Keep the full gate on frozen inputs. Check cheap independent pins first
and never reuse a focused result as acceptance evidence.

Each row lists every version, program, file position and source range.
Open the snapshot for defines and fixups. Use the exact assembly path
when a C source supplies multiple owners. Use `tools/probe_c.py` for a
single private candidate with the pinned flags.

For an isolated fixed-profile family use the plugin's `references/probes.md`.
Start with a control and up to 15 spread variants. Use `omf-review` on
standalone CODE+BSS objects or `diff` for a single pair. Add
`--brief work/reports` for short output. Inspect full typed fixups before
integration. Keep the project's pinned compiler runner and release checks.

## Plan a batch

Copy your local paths into ignored `work/restore.json`. Relative paths start in
`Lot7P-RE`. Use independent pinned originals, including both copies of
`75.EXE`. See [tool recovery](TOOLCHAIN-RECOVERY.md) for the Watcom siblings.

```json
{
  "references": "work/originals",
  "nasm": "work/nasm/nasm.exe",
  "wcc386": "work/watcom105/binw/wcc386.exe",
  "wcc386_901": "work/watcom901/binw/wcc386.exe",
  "wcc386_95b": "work/watcom95b/binw/wcc386.exe",
  "dosbox": "work/dosbox-staging/dosbox.exe",
  "native": "work/watcom105-full"
}
```

`native` is the optional Watcom 10.5 root with the pinned DOS link tools
in `BINW`. Set it for the published WMAKE / WLINK measurement. Without it
the source build works and the checkpoint records no native-link credit.

```powershell
python tools/restore.py doctor --rekit $rekit
python tools/restore.py context available_stack_bytes
python tools/restore.py batch available_stack_bytes --reuse-checks
python tools/restore.py batch --finish
```

Check the current Deer and Fate sources and [historical references](RECONSTRUCTION.md#historical-sources).
Choose complete game, engine and library units. Compare plausible measured
profiles together. Keep reusable tests close to each ABI or fixup rule.
Use focused checks between edits, then freeze a group of matches for one
fresh checkpoint. Aim for 500–1,000 new compiler bytes, a coherent module
or linker milestone, or 60–90 productive minutes. Stop earlier for risk,
owner direction or quota limits. Separate newly recovered source from
repeated placements across editions.

## Choosing a matching C implementation

Use historical source and the pinned binary as complementary evidence. When
source or assembly obscures the operation, decompile the original and recover
ABI, types and control flow from callers and data. Keep accepted assembly for
exact comparison; drafts remain hypotheses. Consult relevant
[attempts](C-RESTORATION-ATTEMPTS.md) and
[porting pitfalls](RECONSTRUCTION.md#c-porting-pitfalls) before another probe.

## Ghidra tools

Prefer [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle) when
available: `lx-loader` handles LE/LX, GhidraDosToolbox supplies DOS context, and
GhidraMCP/ReVa support bounded caller, reference and data queries. Keep bridge
endpoints on localhost; script tools execute inside Ghidra. Save projects and
exports in `work/ghidra/<release>/<program>/`.

1. Identify the original by `tools/verify.py:TARGETS`. Import `LAART000.DAT` or
   `LTART000.DAT` with the LE loader despite the `.DAT` extension. Check object
   bases, permissions, BSS and relocation sites/targets against the
   [layout](RECONSTRUCTION.md#executable-layout), `tools/le.py` and edition data.
2. Locate spans in `tools/verify.py:ENGINE_HELPER_LAYOUTS` and
   `tools/game_build_manifest.json`; existing C/profile bindings are in
   `tools/build_c.py`. Distinguish file, object-relative and loaded addresses.
3. Trace callers/consumers before assigning names or types. Verify widths,
   stride, bounds, shared returns, partial registers, flags and memory order.
   Compare on-disk operands with the relocated view; retain LE record typing.
4. Use DosToolbox for DOS stub/interrupt context. The shared `75.EXE` is 16-bit
   MZ and needs its matching loader/language rather than the games' LE map.

Headless Ghidra can import the original through an installed LE loader.
For extracted raw game spans, use BinaryLoader with `x86:LE:32:default` and
an explicit loaded base; raw imports do not apply LE relocations. Lot7P's `restore.py context` reports file placements and compiler bindings.
Use the edition's LE layout for the corresponding loaded addresses.

REA is optional and does not load LE/LX. Use supported inputs or extracted raw
spans for a second static view. Its pseudocode/references establish neither
boundaries nor relocation classes or byte equality. Watcom and the acceptance
gates below decide production credit.

## Acceptance

1. Check the branch and working tree. Identify references by `tools/verify.py:TARGETS`.
2. Trace a complete routine/data span, callers, ABI, interior entries, shared
   returns, padding and all intersecting LE writes. Establish C types and bounds.
3. Run a bounded private probe with pinned tools. Check successful batch status
   and the entire compiler log before reading an object; even a late error after
   a zero-error summary invalidates it.
4. Integrate only the complete matching replacement into `tools/build_c.py`.
   Extend strict OMF extraction and reference qualification with meaningful
   rejection tests for newly accepted forms. Check declarations against existing
   C callers, definitions and shared headers.
5. Freeze source/tool/test inputs. Qualify all affected editions, run appropriate
   tests, and build all five current-source outputs in an isolated tree containing
   neither originals nor `verify.py`/`le.py`. Require every pinned whole-file hash.
6. Audit code/data/inline-assembly attribution, update current coverage, and prove
   the committed inputs equal the verified inputs. Sign and publish as directed
   by [AGENTS.md](../../AGENTS.md); verify the remote SHA and observe
   [exact-SHA CI](#publication).

No prefix, equal-size object, old build, synthetic fixture or private probe grants
production credit. Keep the assembly baseline until its replacement qualifies.
Do not copy unknown bytes/fixups from originals into production or rewrite emitted
instructions to force a match.

`python tools/restore.py validate` runs the isolated build, reference
qualification and attribution. `batch --finish` also runs the tests and
refreshes the README. Use `--build work/<batch>` for a named fresh evidence
directory. A focused batch takes registered source stems and qualifies them
against every affected original. Reuse is limited to matching inputs during
iteration. Acceptance recompiles every translation unit. Within a fresh build,
publics with the same source path, source bytes, headers and profile share one
compiler invocation. Each still gets its own extraction and evidence. Identical
LE images share an immutable decoded page table. Each qualification reads
the manifest and each requested reference image once. These inputs expire
when the call finishes or fails. Page scans include both sides of a crossing
dword. Out-of-page records force a full scan. Every placement gets its own
operand, byte and relocation checks.

## Historical linking

Keep `build_game.py` as the default. With `native` configured, `validate`
and `batch --finish` run a separate WMAKE build. `tools/build_native.py`
stages source and pinned tools, emits a DOS makefile and lets WLINK choose
the layout. The link consumes no original, placement manifest, prior objects
or reference libraries. Run no game or trial executable.

The Python-generated recipe is an intermediate step. For final acceptance
use checked-in WMAKE rules and ordered WLINK responses. Rebuild all four
games and the shared MZ launcher from source twice in empty directories.
Trace every selected member, including startup and embedded stubs. Require
zero precompiled code and no Python staging, manual placements, copied
relocation lists, packing or post-link edits. Verify WLINK's native LE
records in the games and the launcher's own MZ relocations. Compare all
five files and run the existing regression checks independently.

`verify_native.py` checks the LE objects, page map, loader records, OMF
contents, map ownership and all 256 vectors. Every instruction outside
a symbolic operand must match exactly. Resolve each field and relative
target in the linked layout and independently in every original placement.
Check record width in each layout, including writes across a page boundary.
For this response file, contributions arrive in address order per object.
Follow [EPB's WLINK rule](https://github.com/fgsfds/EPB-RE/blob/eb83600202bd6a9c99fa7612c89fa515a4d26bc1/tools/le.py)
on each page. Fill 512-byte blocks with whole seven- or nine-byte records.
Emit the newest block first and preserve the order inside each block.
Require the exact page directory and physical record sequence in the
trial. Check every original image independently, including loader order.
See `native/linked.json` for the WLINK offsets and resolved operands.
Exclude the exit harness, extra restore paths, BSS, gaps, unplaced companions
and additional aliases of a single public. Keep the exact build until every
output and loader record matches.

For member-specific inputs, ABI and relocation checks, open the relevant
part of the native link evidence.

- [DOS runtime and storage](NATIVE-LINK-EVIDENCE.md#dos-runtime-and-storage)
- [Formatting and x87](NATIVE-LINK-EVIDENCE.md#formatting-and-x87)
- [Startup and file handling](NATIVE-LINK-EVIDENCE.md#startup-and-file-handling)
- [AudioLib DMA](NATIVE-LINK-EVIDENCE.md#audiolib-dma)
- [Gravis audio](NATIVE-LINK-EVIDENCE.md#gravis-audio)
- [SpaceWare and mouse](NATIVE-LINK-EVIDENCE.md#spaceware-and-mouse)
- [Game and renderer](NATIVE-LINK-EVIDENCE.md#game-and-renderer)
- [Interrupts and networking](NATIVE-LINK-EVIDENCE.md#interrupts-and-networking)
- [Map, palette and display](NATIVE-LINK-EVIDENCE.md#map-palette-and-display)

## Commands

Complete assembly verification and source-only build:

```text
python tools/verify.py <references> --nasm <nasm>
python tools/build_game.py <fresh-output> --nasm <nasm>
python -m unittest discover -s tests
git diff --check
```

Full C qualification and production build:

```text
python tools/qualify_c.py <references> <fresh-scratch> --wcc386 <105>/binw/wcc386.exe --wcc386-901 <901>/binw/wcc386.exe --wcc386-95b <95b>/binw/wcc386.exe --dosbox <dosbox>
python tools/build_game.py <fresh-output> --nasm <nasm> --wcc386 <105>/binw/wcc386.exe --wcc386-901 <901>/binw/wcc386.exe --wcc386-95b <95b>/binw/wcc386.exe --dosbox <dosbox>
```

Set `LOT7P_TEST_NASM`, `LOT7P_TEST_WCC386`, `LOT7P_TEST_WCC386_901`,
`LOT7P_TEST_WCC386_95B` and `LOT7P_TEST_DOSBOX` to enable the optional isolated
C integration test. If skipped, run a separate isolated C build for acceptance.

Single candidate, using a fresh ignored directory:

```text
python tools/probe_c.py <candidate.c> <src/game/routine.asm> <public-symbol> <fresh-scratch> --profile <profile> --wcc386 <compiler> --dosbox <dosbox> --nasm <nasm>
```

Use `--define NAME=VALUE` for the real-width NASM definitions, `--header` for
declared headers, and `--rel32`, `--abs32` or `--mixed32` for an existing canonical
binding declaration. The probe CLI does not normalize internal switch fixups;
for those objects use canonical production compilation and reference qualification.
A matching `PROBE.JSON` still has `production_qualified=false`.

Partial builders remain useful for diagnosis; they do not prove a complete game:

```text
python tools/build_launcher.py <75.EXE> --nasm <nasm>
python tools/build_dos_stub.py <stub.bin> --nasm <nasm>
python tools/build_le_loader.py retail-1.00 LAART000.DAT <loader.bin> --nasm <nasm>
python tools/build_game_prefix.py retail-1.00 LAART000.DAT <prefix.bin> --nasm <nasm>
python tools/record_game_build_manifest.py <references> --nasm <nasm>
```

Manifest regeneration is reference-backed analysis; `build_game.py` uses only
tracked source and the static manifest.

## Pinned compiler profiles

`tools/build_c.py` is authoritative for tool hashes, flags and registrations.
These profiles qualify existing replacements, not the game's original compiler identity.

| Profile | Flags |
| --- | --- |
| `watcom-10.5` | `-3r -mf -s -os` |
| `watcom-10.5-gf1` | `-5r -mf -s -of+ -otexan` |
| `watcom-10.5-gf1-loop` | `-5r -mf -s -of+ -ot -or` |
| `watcom-9.01` | `-4r -ms -fpc -s -or` |
| `watcom-9.01-386` | `-3r -ms -fpc -s -or` |
| `watcom-9.01-386-native` | `-3r -ms -fpi -s -or` |
| `watcom-9.01-386-native-loops` | `-3r -ms -fpi -s -or -ol` |
| `watcom-9.01-386-native-math` | `-3r -ms -fpi -s -or -ol -om` |
| `watcom-9.01-loops` | `-4r -ms -fpc -s -or -ol` |
| `watcom-9.5b-unoptimized` | `-4r -mf -od` |
| `watcom-9.5b-unoptimized-nocheck` | `-4r -mf -s -od` |
| `watcom-9.5b-default` | `-4r -mf -s` |
| `watcom-9.5b-noalias` | `-4r -mf -s -oa` |
| `watcom-9.5b-386-default` | `-3r -mf -s` |
| `watcom-9.5b-386-default-stack` | `-3r -mf` |
| `watcom-9.5b-fli-update` | `-3r -mf -s -dLOT7P_UPDATE` |
| `watcom-9.5b` | `-4r -mf -s -ot -or` |
| `watcom-9.5b-loops` | `-4r -mf -s -ot -or -ol` |
| `watcom-9.5b-audiolib` | `-5r -mf -s -omaxnet` |
| `watcom-9.5b-386` | `-3r -mf -s -ot -or` |
| `watcom-9.5b-386-frame` | `-3r -mf -s -ot -or -of+` |
| `watcom-9.5b-386-stack` | `-3r -mf -ot -or` |
| `watcom-9.5b-frame` | `-4r -mf -s -ot -or -of+` |

Required siblings are `w32run.exe` (10.5), `386wcgl.exe` (9.01), and `dos4gw.exe`
(9.5b). Only checksum-verified copies are mounted. The compiler groups leaves by
toolchain and uses DOS `SUBST` to retain `C:\LEAF.C` and isolated headers.
Each launch finishes before the next. See [recovery](TOOLCHAIN-RECOVERY.md).
Headers must be declared under `src/`, with unique case-insensitive DOS 8.3 `.H`
names; no ambient SDK include tree is mounted.

## ABI and object rules

- Preserve full/partial registers, caller cleanup, actual clobbers, carry,
  wrapping and native x87 returns. Use defined C and target assertions, including
  signed-view conversions and pointer widths. Reuse compatible shared types.
- Empty register-only auxiliary definitions can guide allocation without assembly:

  ```c
  int keep_eax(int);
  #pragma aux keep_eax = parm [eax] value [eax] modify exact []
  ```

  Inspect the output; an identity is not a promise about later variable homes.
  Omitting `=` declares a real external call instead.
- `omf_leaf.py` accepts only observed complete record shapes: segment/group/public
  identities, attributes, comments, chunk boundaries, external ordinals, fixup
  frames/addends and companion bytes. Only explicitly permitted timestamp bytes vary.
  New layouts need their own evidence; do not loosen a generic parser.
- Canonical `rel32`/`abs32`/`mixed32` declarations must identify the exact symbol,
  source, operand and destination. Interior entries, duplicate external uses and
  symbol addends need explicit qualification. `mixed32` means relocation kinds,
  not mixed C/inline-assembly attribution.
- Keep inline hardware blocks internally balanced, including stack/FLAGS saves.
  Qualify their source directive, object span and `inline_ranges` together.
  They count as assembly, excluded from C instruction and data credit.
- Default leaves use `_TEXT`/`CODE`; writable initialized data requires
  `kind: data`, `storage: data`, and `le_object: 2`. Check stored and virtual DATA
  bounds, including the final page. BSS, holes and extra linker work stay rejected
  unless a particular observed form explicitly supports them. Bounded DATA LIDATA
  accepts only flat repetition of a single zero byte, with exact size at most 1 MiB.
- Verify unique unsliced placements and full anchor contexts. An LE target-record
  width of two still writes four source bytes. Use canonical page projections to
  reject wrong-page aliases, missing continuations, duplicates and writes starting
  before or crossing a span. Compare object, target offset and record width.
- Keep compiler-generated switch tables, padding and shared returns. Multi-public
  objects must pin every procedure/companion before extracting qualified spans;
  unplaced companions earn no credit. Zero-size edition variants earn no credit.

Exact per-routine offsets and rejection cases belong in `omf_leaf.py`,
`qualify_c.py` and `tests/test_c_*.py`, rather than duplicated prose.

## Evidence and reporting

Keep source snapshots, commands, tool/header/object hashes, diagnostics, first
mismatches and detailed receipts under ignored `work/`. Preserve provenance and
licenses for historical source adaptations. Freeze inputs during gates; include
new files in whitespace checks and stage only intended changes.

Run compiler jobs under one exclusive lease, windowlessly, and wait/reap each
owned DOSBox process before another launch. Skip gameplay smoke unless requested.
An explicit pause stops new restoration work; documentation maintenance does not
resume it.

For aliased spans, keep one verified canonical production placement. Update the
manifest recorder so regeneration does not restore a redundant ASM writer.

## Read-only triage

Run the project checks first. Use deterministic comparisons on the complete
reports. Check each release and search separately. Exclude its unchanged
controls from new matches. Count compiler rejects and unvisited inputs
separately from mismatches. A short list of examples cannot rule out
unshown matches. In matching-decomp 2.5.251 the compact OMF review counts
all equal inputs including controls and shows how many groups are displayed.

For unresolved failures, when delegation is authorized, use the personal
Codex agent `ci_reader` (`gpt-6-luna`, low effort) in a fresh context.
Group related errors in one short redacted handoff. Include the command,
exit status, observed counts, missing evidence, first error and one question.
For CI include the full SHA, run link, latest attempt and required jobs.
Ask for a likely cause and evidence location. Check the answer against the
full report. If unavailable, inspect locally. Keep the helper read-only
and optional. It inherits the parent's permissions.

## Publication

Poll with a watcher or API. Keep missing workflows, skipped jobs and
failures distinct. The integrator verifies the current push and decides
whether to rerun. Never delegate credentials or publishing.

The [Lot7P workflow](../../.github/workflows/lot7p.yml) tests the assembly
build and verifies all five files. Use the [root verifier](../../verify.py)
with the local compiler kits for the additional C checks.
For authorized pushes query the exact SHA with the GitHub API. Follow
pagination for push runs, jobs in the current attempt, check runs and
commit statuses. If results are unexpectedly empty, compare `head_sha` in
unfiltered runs. A PR result cannot confirm a push. An aggregate pending
status with zero contexts shows no active job.

Keep live run and job IDs. Poll every 30–60 seconds through completion
or a real deadline. Report failures and any missing, skipped or pending
required checks. A timeout leaves observation incomplete. Do not retry,
cancel or comment without authorization.

## Measured coverage

Use the union of identified instructions per file in the four games and shared
launcher. The DOS extender runs in each game and counts in each. NASM 3.02
listings supply emitted instruction lengths, including explicitly labelled
alternate encodings and their operands. `@code` marks a split instruction
field. Exclude headers, tables, non-instruction directives, repeated padding
and unidentified bytes. See `coverage.json` for the per-image totals.
`C-ATTRIBUTION.JSON` also reports C data and uses complete file sizes.

Each README column sums the campaign, prologue and shared `75.EXE` instruction
bytes for that edition before computing percentages. The combined audit and
console totals count the shared launcher once across all five distinct files.

C counts only compiler instructions from the accepted build. Retained
assembly covers Watcom's fill, comparison, heap block manager, [x87 setup, power and
exponential](NATIVE-LINK-EVIDENCE.md#formatting-and-x87) routines, decimal
conversion, the interrupt slots, five self-modifying renderer and patch units,
and qualified inline blocks. See `restoration_coverage.KEEP` and the
[decimal conversion evidence](../LICENSES/README.md#decimal-conversion).
All other identified assembly,
including launcher code, is a reconstruction candidate. Precompiled
instructions stay in the denominator and earn no source credit. The current
source build uses none. WMAKE / WLINK measures the overlapping share built
through the [independent linker](#historical-linking).
Report standalone plus inline assembly as the remaining percentage.

The seven bytes in `wall_vertex_return` are also the final instructions of
`angle_and_sqrt` at offset 345. Both sources and both wall branches must
agree on this address and sequence. Count the return once under its
compiler owner. The independent WASM copy still proves the linked target
for `drag_point`. The absolute-value operations and the table lookup
inside `angle_and_sqrt` remain inline assembly.

The last 16 bytes of `communications_interrupts` also appear as
`acknowledge_audio_interrupt`. Verify the audio jump to +588 and timer
jump to +596. Count the PIC output at +595 once as inline assembly and
the other 15 bytes once as compiler instructions.

Follow the [documentation rules](../../AGENTS.md#documentation-rules) for tracked prose.
