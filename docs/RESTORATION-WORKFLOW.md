# Matching C restoration workflow

Work on `main` with 64-bit Python 3.12. Preserve the complete assembly
reconstruction on `assembly`. The workflow follows the batching and verification
practices of [Fate-RE](https://github.com/fgsfds/Fate-RE),
[Deer-RE](https://github.com/fgsfds/Deer-RE) and
[Lot7P-RE](https://github.com/fgsfds/Lot7P-RE). Use PowerSlave's own commands,
compiler profiles and release metadata.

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

## Plan a batch

1. Check the active request, branch and local changes. Keep a paused goal
   paused. Use
   [exact restoration](../.agents/skills/powerslave-exact-restoration/SKILL.md)
   for the local acceptance contract.
2. Compare [C registrations](../tools/inputs/c-units.json) with
   [source spans](../tools/inputs/source-spans.json) and
   [Watcom symbols](../tools/inputs/debug-metadata.json). Select related game,
   engine or library functions with shared evidence. Check the
   [sibling projects](../AGENTS.md#source-references) for transferable code.
3. Prefer a complete source unit. For differing releases resolve the selected
   entries and boundaries in each image. Reuse the measured flags for the
   module. Work in ignored `work/` with distinct inputs, cache and outputs.
   Keep the plugin and private references outside the production build.

Group gains into a coherent module or linker milestone, about 500–1,000 new
compiler bytes or 60–90 productive minutes. Stop earlier for risk, user
direction or a quota limit. Point `$image` at a pinned input or verified build.

```powershell
$image = 'out/source-only/powerslave-us-retail/PS.EXE'
python -B $rekit le-summary $image
$files = (Get-ChildItem src/c -File | Where-Object { $_.Extension -in '.c', '.h' }).FullName
python -B "$scripts/audit_inline_assembly.py" $files
```

## Compiler environment

The [manifest](../tools/inputs/c-units.json) pins Watcom C/C++32 10.0 GA
(`BINB/wcc386.exe`, `BIN/w32run.exe`) and records flags per unit. Supply the
matching `H` headers. The optional 10.0a library in the
[reference comparison](EXACT-BUILD.md#build-and-compare-the-full-executables)
is a separate input.

The [C verifier](../tools/c_restoration.py) runs DOSBox Staging 0.83.1.
Supply the Windows Staging binary matching `dosbox_staging_sha256`. The
separate `dosbox_sha256` entry preserves classic 0.74-3 provenance. Staging
reproduced all 73 units from the previous profile with Watcom 10.0 GA
(45,623 / 45,413 / 41,995 matched span bytes in US / EU / September order).
The compiler check rejects any other runner, even on cache hits.

Run one windowless compiler batch at a time per checkout. Mount only its
scratch directory. Check logs, completion marker, fresh object output and
process exit. On timeout terminate and reap only the owned process. Confirm
it has exited before launching another. Leave other projects alone and skip
gameplay smoke tests.

## Match and iterate

Use PCExhumed in `work/refs/NBlood/source/exhumed/src/` and
`work/refs/PowerslaveGDX` when helpful. Preserve attribution and licenses.
Recover missing types and control flow from callers, data uses and the target
instructions. For difficult cases use an LE-aware Ghidra loader on a verified
image, check bases and fixups, and query only relevant functions. Keep local
analysis services on localhost. Use raw loaders only for extracted spans.

Check [known attempts](C-RESTORATION-ATTEMPTS.md), [Watcom idioms](WATCOM-IDIOMS.md)
and the [compiler buffer model](COMPILER-BUFFER-MODEL.md) when relevant.
At the first meaningful mismatch inspect load width, promotions, live registers,
branches and the OMF symbol and addend. Test a distinct prediction about the
ABI, allocation, scheduling or encoding. Move on when the evidence stops
changing. See [compiler research](../.agents/skills/powerslave-compiler-research/SKILL.md).

For a focused check use the verifier's `link_code_section` with the affected
OMF object, span and debug symbols for each release. Register accepted C in
`src/c/` and the manifest. Set
`$watcom` and `$dosbox` to the absolute Watcom root and runner paths in PowerShell.

```powershell
python -B tools/c_restoration.py --build work/c-build --watcom $watcom --dosbox $dosbox
```

The verifier reuses cached objects keyed by source, project headers, unit
settings, release define, compiler and runner pins and the staged Watcom
headers. Project header hashes are shared within a single compilation batch.
The MACT random unit also checks its [published header](APOGEE-RANDOM.md)
on cache hits and when copying it to the staged include directory.
Each cached object must also match its recorded digest. The verifier checks
every registration. Use a new named
directory directly under `work/` for acceptance. The `--clean` flag deletes
the specified build directory.

### Measure inline instructions

After changing a unit with Watcom inline helpers or its local headers,
regenerate the [inline measurements](C-RESTORATION-PROGRESS.md#inline-assembly).
Use matching-decomp 2.5.245 or later and a Python environment with Capstone 5.
Resolve `$scripts` as in [Matching-decomp](#matching-decomp).

```powershell
python -B tools/c_inline.py --scripts $scripts --watcom $watcom --dosbox $dosbox --write
```

Review the changed ranges. Omit `--write` and use a fresh `--build` directory
to reproduce them. The audit compiles separate diagnostic copies and checks
ordinary instructions, public entries, local branch targets and ordered
OMF fixups. The [inline audit](../tools/c_inline.py) recognizes
register contracts for an empty identity using the same argument and result
register without clobbers, the floating formatter's segmented return and
the six registers changed by the [joystick reader](../src/joystick.s).
A bare external name alias has no instruction bytes. For a release-specific
helper, place its single-line pragma alone under `#ifdef RELEASE_EU`,
`RELEASE_US` or `RELEASE_SEPT`. The audit compares the inactive marked and
ordinary objects and requires measurements for active helpers.
Any instruction body still requires measurement. The engine uses three
complete diagnostic copies. The first two mark disjoint sets of helpers
to preserve a short branch in `qsetmode640350`. Markers around word port
writes also change the branch layout of `setxmode`. The third copy
changes only the `koutpw` pragma from `out dx,ax` to the equal-width
`in ax,dx`. Require identical sections outside CODE, symbols, ordered
fixups and instruction bytes except for complete decoded word writes.
The WAD audit expands the pinned DOS `malloc.h` and uses four-byte
marker pairs to preserve the next function's alignment. The three-byte
markers changed the padding after `WAD_AddFile`. Never run marked objects.
Each copy must match the same unmodified object. Their inline ranges
must be disjoint. Never link or run a marked object. The normal C verifier
checks the saved evidence without requiring Capstone or plugin imports.

## Historical linking

Keep the [source-only build](INDEPENDENT-BUILD.md) independent and exact.
Start from the [independent Watcom targets](../experiments/conventional/README.md).
For WMAKE / WLINK trials build source objects in isolation and let the
historical linker place them. Do not feed original bytes, expected addresses
or placement inventories to the linker. Compare the resulting map, bytes,
relocations and entry points afterward. Count each independently placed
instruction once. The Python OMF checks and optional library comparison
remain separate from this measurement.

A verified C span still produced by assembly in the exact image needs
integration. Promote only when repeatable clean WMAKE/WLINK builds produce
all three executables from source with zero precompiled code. Trace map
providers through implicit archives, startup and embedded stubs. Require
native LE records without Python staging, compilation or linking, manual
placement or relocation lists, custom packing or post-link patches.
Check complete bytes, typed relocation order and regression results after
construction. Keep Python available for verification.

## Acceptance

Freeze source, tools and manifests at the [checkpoint](../AGENTS.md).
For a C batch run the verifier once from a fresh directory with the qualified
runner. Inspect whole units, selected entries, aliases, shared tails and
tables in all three releases. Verify full bytes and symbolic fixups including
LE sites, classes, widths, targets and split records. The verifier compares
the source descriptors with the ordered, fingerprinted LE loader and checks
each selected absolute OMF target. For strings, require a unique
[content and module match](../tools/c_literals.py). If a module repeats a
string, verify the full text block and each OMF reference. If a field is missing,
recover it from the source catalogs and check its owner. Keep manual address
maps out of the manifest. Use `verify_storage` for complete pointer-free data
and supported tables of pointers into the same module's CONST. The
[storage check](../tools/c_storage.py) verifies initialized fields, BSS
extents, names and offsets in every release. A pointer-free `_DATA`
contribution can end before its recorded extent only for a complete,
separately verified DWORD gap from `module_contribution_alignment.s`.
Pointer fields require the
original LE records as well as the OMF targets and complete field digest.
Use `verify_initializers` when the object supplies every initialized
contribution and all BSS is external. This check rejects BSS definitions.
Both checks verify each scalar and pointer field separately, including
both LE records when a pointer crosses a page.
Check initialized function pointers only against complete code modules.
Require the named public or private entry, its owner and scope, a zero
addend and the corresponding typed field, even if two entries alias.
Use `verify_aligned_strings` with `verify_storage` for a complete DWORD-aligned
set of ASCIIZ strings. Check every string start, the full ordered set of
literals and all other initialized fields. Permit differences only in
independently pinned compiler residue between the strings.
For segment-relative references to unnamed statics in `_DATA` or `_BSS`,
require full storage verification, an in-range OMF addend and the exact
LE destination. In a split string gap only an independently pinned
residue field may vary. Verify any adjacent metadata byte separately.
Use `verify_const2` for a single private fixed-width table. It requires
an entire pointer-free OMF contribution, its unique field digest in the
owning module, and separate evidence for any trailing alignment. Check
each addend against the table length. This mode verifies only that table.
Keep private definitions local. The verifier resolves LEXTDEF indices
against LPUBDEF in the owning module, including private callbacks that
share a name across modules. Reject fabricated clobbers, undefined C, patched
instructions, unverified prefixes and behavior-only matches.

```powershell
$fresh = "work/accept-$([guid]::NewGuid().ToString('N'))"
python -B tools/c_restoration.py --build $fresh --watcom $watcom --dosbox $dosbox
python -B tools/verify_source.py
python -B tools/build_source_only.py --out work/source-only-executables
python -B -m unittest discover -s tools/tests
python -B tools/restoration_coverage.py
```

The C verifier, source verifier, independent build and largest data tests
use up to eight assembler workers with separate scratch directories.
Each C verification assembles a partial module once per release and
checks its full size and SHA-256 before comparing the chosen functions.
The checks run in source order. Use `--jobs 1` on any of the three build
or verification commands for serial diagnosis. DOSBox stays serialized.

Run the [native build checks](../experiments/conventional/README.md#check-from-the-host)
when changing their inputs. Use separate fresh directories to test
reproducibility. All targets except the numeric image have isolated
test entries. Check their complete digests before each test.
Keep the numeric image and game executables out of runtime tests.

Stop on any failed command. Require all three complete size, CRC32 and SHA-256
pins. Reconcile the inline audit and [instruction counts](C-RESTORATION-PROGRESS.md#measured-coverage).
Update the measured counts for each release, then run
`python -B tools/restoration_progress.py --write` to refresh the README table.
Omit `--write` to check it. Each column uses that executable's instruction
bytes. Percentages use three decimals and bars use 24 cells in eighths.
WMAKE / WLINK overlaps the other rows. Report remaining assembly including
inline instructions.

For documentation-only work check the affected claims, commands and links.
Leave compilation and new restoration work paused.

## Publishing and CI

Stage only intended files. Check the staged diff and whitespace, exclude
private inputs and build outputs, and [sign authorized commits](../AGENTS.md).
Serialize signing and verify the signature. Push the verified commit to
`origin/main` when authorized and confirm the remote tip.

Follow [GitHub Actions](../.github/workflows/build.yml), check runs and
statuses for the exact pushed SHA through completion, including pagination
and attempts. Keep run IDs and results in scratch. Continue independent work
while checks run if the task is active. Resolve failures before publishing
again. Absent, inaccessible, skipped or pending required checks remain
unverified. Ordinary pushes run `verify-source`. The private
`verify-executables` job requires manual dispatch with `full_rebuild`.
Do not post comments, retry or dispatch workflows without authorization.
