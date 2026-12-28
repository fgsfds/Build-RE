# Matching C restoration workflow

Work from the repository root on `main` with Python 3.12. Read
[the exact build guide](EXACT-BUILD.md) for the pinned Watcom 10.5 inputs.
Keep the independent original in ignored scratch. Never use a rebuilt
image as its own reference.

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

Prioritize guarded Deer 1.06 code. Distinguish the bundled 10.5 build,
[11.0 ENGINE and CACHE1D](BUILD110.md) and partial 11.0c replacements.
Check [providers](EXACT-BUILD.md#binary-dependencies) and
[assembly](EXACT-BUILD.md#assembly-attribution). Guards, extracts and
unverified spans earn no C credit. Prove register, flags and memory
independence for reordering. For existing guarded OMF corrections check
both target preservation and rejection of unexpected encodings.

Use [focused batches](#check-several-changes-together) with `--reuse-checks`.
The [full checkpoint](CONVENTIONAL.md#run-a-full-checkpoint) needs
`--watcom110`, `--apogee` and `--mact` with `batch --finish`. Check
[Fate-RE](https://github.com/fgsfds/Fate-RE) each batch. Compare the
[pinned sources](EXACT-BUILD.md#input-provenance) with
[vanilla Duke3D](https://github.com/fabiensanglard/vanilla_duke3D),
[Duke Nukem 3D](https://github.com/videogamepreservation/dukenukem3d),
[released sources](https://github.com/commercial-game-sources/duke_nukem_3d)
or [Blood-RE](https://github.com/NBlood/Blood-RE) as needed.

Use the [TekWar and Witchaven comparisons](EXACT-BUILD.md#tekwar-and-witchaven)
for matching Build routines. Check the caller, data layout and ordered
bindings before adapting code. Preserve the original notices. These
optional references add no build inputs or source credit.

To reproduce the comparison, point `$tekwar` and `$whaven` at the pinned
trees with original file bytes, and `$binaries` at the DOS archive's
`binaries` directory. The [standalone checker](https://github.com/fgsfds/Fate-RE/blob/bd8d66ba2df291ff7b4780438cc1d3ecf661f80c/tools/compare_capstone_build.py) uses
matching-decomp's `omf-candidates`. It records each public, its
address and its resolved operands in ignored reports.

```powershell
python -B ../Fate-RE/tools/compare_capstone_build.py tools/data/capstone-build.json $binaries $tekwar $whaven --rekit $rekit --reports work/capstone-build
```

## Focused attempts

With matching-decomp 2.5.248 or newer, run one lookup per family.

```powershell
python -B tools/restore.py context getmousevalues ENGINE:drawrooms_ --rekit $rekit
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

The public search range reports its overlap count and LE field count.
Review the full record for actual sites, bindings and guards before
choosing the [probe scope](#probe-and-integrate).

For an isolated fixed-profile family use the plugin's `references/probes.md`.
Start with a control and up to 15 spread variants. Use `omf-review` on
standalone CODE+BSS objects or `diff` for a single pair. Add
`--brief work/reports` for short output. Inspect full typed fixups before
integration. Keep the project's pinned compiler runner and release checks.

## Plan a batch

Put a verified original at `work/reference.exe` or pass `--reference <path>`.
For local compiler runs install the full DOSBox Staging distribution under
`work/dosbox-staging/`. The bundled runner is available with
`--dosbox tools/inputs/dosbox/DOSBox.exe`. Both run windowlessly. Only one
compiler launch may own this checkout at a time. Wait for process exit and a
fresh PASS marker. Leave other projects alone. Skip game smoke.

If an active WMAKE stage times out on a slow host, set
`$env:DEER_STAGE_TIMEOUT = "900"` for the retry. This raises the
per-stage limit in seconds from 240. It leaves process locking, exit
status and fresh PASS checks in place.

```powershell
python tools/restore.py doctor --rekit $rekit
python tools/restore.py plan --limit 10
python tools/restore.py context getmousevalues ENGINE:drawrooms_ --rekit $rekit
```

The doctor checks the pins and compares the original's fixup summary with
matching-decomp when supplied. [The rasterizer](EXACT-BUILD.md#build-rasterizer) is covered by NASM and
existing C overlays. Preserve this original hand assembly.
[ENGINE and CACHE1D](BUILD110.md) are complete in the 11.0 build.
The planner lists remaining Deer guards by default. Use `plan --bundled`
to see the fallback compiler's unresolved Build intervals and public ranges.
A public can include a private routine, a switch table or alignment. Treat
its size as a search boundary. Inspect the original, the
[pinned source](EXACT-BUILD.md#input-provenance), relevant callers and
[prior attempts](C-REWRITE-ATTEMPTS.md) before assigning a span.

Prefer complete Deer and Build units. Try the documented flags and ABI
before introducing register constraints. Preserve the active stack frame,
signedness, overflow, volatile reads, segment assumptions and incoming
control transfers. Determine whether a mismatch comes from source types,
register lifetimes, scheduling, branch width or binding. Never add byte
patches, fake clobbers or undefined behavior just to improve the result.

## Probe and integrate

Use unique directories in ignored `work/`. Probe a private C candidate with
the selected unit's flags and bindings. The probe maps the scratch filename
to its registered unit for compiler flags and include aliases. Check the
flags in `context` before changing source. For size-optimized library code,
try omitting `/or` and check whether `/zgp` avoids redundant GS saves.
Inspect the raw object before any
adjustments. Use the plugin for ordered symbol, frame, displacement and
addend comparisons. For a new Build routine, use the original public name.

```powershell
python tools/restore.py probe ENGINE:drawrooms_ work/rooms.c --build work/rooms-probe
python $rekit omf-layout work/rooms-probe/rooms.obj --segment _TEXT
python $rekit omf-candidates work/reference.exe tools/inputs/rides-again/enginera/ENGINE.OBJ --segment _TEXT --public drawrooms_
```

For divergent probes, keep the first informative instruction and fixup in
scratch. Test one hypothesis at a time. Review inline helper emissions with
`scripts/audit_inline_assembly.py` from matching-decomp. A source scan alone
cannot measure emitted assembly. Use an original-object comparison or an
independent marker run for mixed functions. Keep original hand assembly
when the evidence supports it.

Register qualified C in `src/` and `tools/verify_control.py`. Use named
bindings, per-unit compiler options and explicit data or padding declarations.
Check the full compilation context before selecting shared tails. A new
replacement inside a pinned object must pass the linker's original relocation
check. No replacement may split an operand or overlap another owner.
For disputed semantics, compare the original and rebuilt code in bounded
fixtures with independently specified results, including boundary cases
and mutations. Record any stubbed providers. Behavior cannot replace byte
or relocation checks.

## Check several changes together

```powershell
python tools/restore.py batch getmousevalues printscreeninterrupt --build work/inputs --reuse-checks
python tools/restore.py batch loadvoxel --build work/inputs --reuse-checks
python tools/restore.py batch --finish --build work/inputs --rekit $rekit
python tools/restore.py doctor --build work/inputs
```

A focused batch checks the union of selected C units against the verified
reference. Reuse applies only to unchanged compiler inputs. Recheck the
linked bytes and LE fields every time. Failed trials and cached objects
are development evidence only. Use a new build directory for a new batch.

Following [Fate's grouped source objects](https://github.com/fgsfds/Fate-RE/blob/eb0533487c7b28ee64277fc43699abe078b5172f/src/fate/record_lookups.c),
keep adjacent entries with shared returns in the same translation unit.
The input timer includes the receiver, which includes the quit loop.
Selecting the three entries together uses one compilation when the
flags and includes match. A focused timer check verifies the earlier
entries and all eleven branches to the shared return at `0x11fa5`.

The multiplayer wait loop includes eight level setup routines, starting
with `cache_sprite_tiles`. Both normal exits jump to its return at
`0x2d729`. Escape uses a local return. Compiling these nine entries together
checks their public offsets, 269 ordered operands and 229 LE sites.
The compiler loads signed player indices at a displacement of -2 from
the short symbols, then shifts by 16. Keep the typed globals and the
volatile Escape flag. Count each routine's inline instructions once.
The 16 bytes between functions are alignment.

In the MemCheck and handle-store groups a wrapper can reuse its owner's object
when the owner is selected with identical flags and dependencies. A lone
wrapper or a private probe compiles independently. The verifier checks
the complete public layout, direct transfers between entries and ordered
symbolic operands before checking individual spans against the original.

Aim for a coherent module, 500–1,000 new compiler bytes, a linker milestone
or 60–90 minutes of productive work. Close earlier for risk, owner direction
or a quota boundary. Freeze the source and tools before finishing. The final
gate rebuilds without the development cache, runs the tests, checks the
whole executable and refreshes the README Markdown bars and the detailed
[status tables](C-RESTORATION-PROGRESS.md) from current attribution.
Use `python tools/restore.py validate` for a fresh single build. See
[verification](EXACT-BUILD.md) for the independent CI path.

Only publish authorized, tested source, tools and documentation. Keep local
inputs, objects, executables and logs private. After an authorized push,
[watch the exact commit](#publication) while doing
independent work. Resolve failures before the next push.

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

Check [Build and verify Deer](../.github/workflows/build.yml) and its `build` job.
For authorized pushes query the exact SHA with the GitHub API. Follow
pagination for push runs, jobs in the current attempt, check runs and
commit statuses. If results are unexpectedly empty, compare `head_sha` in
unfiltered runs. A PR result cannot confirm a push. An aggregate pending
status with zero contexts shows no active job.

Keep live run and job IDs. Poll every 30–60 seconds through completion
or a real deadline. Report failures and any missing, skipped or pending
required checks. A timeout leaves observation incomplete. Do not retry,
cancel or comment without authorization.

## Source profiles

All profiles rebuild the [selected Watcom runtime](../src/runtime/README.md).
Evaluate new members against complete OMF sections with their original
symbolic frames and DATA. Check every placement when a member is repeated.

For the full source profile add `--watcom110 C:/Watcom110`,
`--apogee C:/ApogeeTools` and `--mact C:/Watcom100` to `batch --finish`.
The full profile reuses the game objects from WMAKE. After changing a
[participating unit](../tools/game_layout.py) or its recipe, refresh the
[WLINK report](CONVENTIONAL.md#run-a-full-checkpoint) with all three kits
and `--write` before the final check. Omitting `--mact` selects the earlier
Build and Apogee profile. See the [WMAKE and WLINK build](CONVENTIONAL.md)
for kit contents and the separate inline audit. The
[Build-only profile](BUILD110.md) uses `--watcom110` alone. Use the
[11.0c profile](ENGINE11.md) for partial replacements. The checkout
alone still reproduces the executable through the bundled profile.
Run the diagnostic marker builds after changes to their inputs.

When selecting the next units, compare new Fate commits with the previous
checkpoint in the sibling checkout. Check member identity first. For
different modules, compare types, control flow and compiler idioms.
Use Deer's calling conventions, semantics, addresses and bindings.
Record any adopted source revision and carry forward the license.

## Historical linking

Keep the exact Python linker as default. Spend about one fifth of restoration
time investigating natural compiler units, symbol providers and conventional
WMAKE, WLIB and WLINK builds. Start with independently linked subsystems.
Verify actual map providers, shared returns and native LE records. Count
overlapping ranges once. A complete subsystem link can still select
[precompiled members](EXACT-BUILD.md#binary-dependencies).

Promote only when repeated clean WMAKE/WLINK builds reproduce Deer 1.06
from source, including startup, runtime and the embedded stub. Require
zero precompiled code. Exclude Python even from required staging, plus
references, manual placement or relocation inventories, packing and patches.
Verify full bytes, ordered relocations and regressions independently.
Keep the bundled and optional source profiles working during migration.

## Ghidra tools

Prefer [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle) when
available, or an installed Ghidra with `lx-loader`. Import the verified original
`RDH.EXE` as LE/LX, not as an MZ stub or raw binary. Check object bases, permissions,
entry points and relocation sites/targets against [image layout](RDH.md) and
`tools/rdh.py` (`OBJECTS`, `Image.fixups`, `Image.file_offset`). Record any address
translation; a file offset, object-relative offset and loaded address differ.
GhidraDosToolbox supplies DOS stub/interrupt context, not the 32-bit engine map.

Use GhidraMCP/ReVa, when connected, for bounded function, caller, reference and
data queries. Keep endpoints on localhost; script tools execute inside Ghidra.
Trace strings, filenames, dispatch entries and interrupts through callers and
consumers before assigning names or layouts. Export only needed pseudocode,
callers, data and original bytes to ignored `work/`; keep projects there too.
Guessed types and pseudocode remain hypotheses until instructions and fixups agree.
Optional LLM/cloud decompilers are not required.

Without the LE loader, use BinaryLoader only for extracted raw x86 spans with a
recorded base and dependencies. Such imports lack LE relocation/context evidence;
compare on-disk operands with the loaded view before interpreting addresses.
REA is optional and does not load LE/LX: passing `RDH.EXE` can analyze only the
16-bit stub. Use it only for supported comparison inputs or extracted raw spans,
never to establish LE boundaries, relocation classes or exact byte matches.
