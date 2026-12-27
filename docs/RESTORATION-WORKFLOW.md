# Matching C restoration workflow

Work on `main` with Python 3.12. Keep the completed assembly reconstruction on
`assembly`. Use the installed matching-decomp plugin on demand. Start with
`match-binary` for compiler matching and `verify-reconstruction` for OMF and
LE comparisons. The plugin and reference files stay outside production inputs.

## Plan a batch

Copy your local paths into ignored `work/restore.json`. Paths resolve from the
repository root. Use independent pinned originals, including both copies of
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
$plugins = "$HOME/.codex/plugins/cache/decomp-tools/matching-decomp"
$kit = Get-ChildItem $plugins -Directory | Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1
$rekit = Join-Path $kit.FullName 'scripts/rekit.py'
python tools/restore.py doctor --rekit $rekit
python tools/restore.py context available_stack_bytes
python tools/restore.py batch available_stack_bytes --reuse-checks
python tools/restore.py batch --finish
```

Check the current Deer and Fate sources and [historical references](RECONSTRUCTION.md#historical-sources).
Choose complete game, engine and library units. Compare plausible measured
profiles together. Keep reusable tests close to each ABI or fixup rule.
Use focused checks between edits, then freeze a group of matches for one
fresh checkpoint. The [batch guidance](../AGENTS.md) applies to compiler
output before counting repeated placements across editions.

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
   by [AGENTS.md](../AGENTS.md); verify the remote SHA and observe
   [exact-SHA CI](RESTORATION-AGENTS.md#ci-observation-by-the-integrator).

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

The DOS/4G trial links the C runtime and engine units in `UNITS` and assembles
the shared fill, comparison, return, heap, x87, decimal, interrupt, date
and time sources with WASM. The integer and long converters use separate
CS-relative alphabets. Verify each CODE public and the corresponding
loader fixup at +36 even though both alphabets have the same bytes.
Only the converter instructions contribute to linked code coverage.
The pattern fills
use the [Fate-RE shared-source approach](https://github.com/fgsfds/Fate-RE/blob/b901f132e474767c48901887ea20558279d11e80/src/runtime/rtfill.inc)
with Lot7P's shorter block loop. The four-dword string comparison follows
the same scan as [Deer-RE](https://github.com/fgsfds/Deer-RE/blob/66896e14ee563ca918fa1462a6a1b4427944e995/src/runtime/cmp386.asm)
with Lot7P's original register encodings. WMAKE joins both interrupt
dispatchers, their register loaders and `intslot.inc` in `int386xa.obj`.
Check both calls into the loaders, the LEAs addressing the table at +216
and all 256 three-byte slots. Preserve the extra NOP after INT3. Both
loader addresses target CODE in the original games and the WLINK trial.

Preserve the complete 204-byte string anchor for the environment and patch
readers. The middle function uses the 9.01 small-model register ABI with
the paired copy from Deer. Check the full-width ADD EAX,2. Count only the
ECX save, restore and return as C. The heap allocator and release procedure
share one object.
`__MemFree` starts five bytes past the release span's early return jump.
The allocation loop calls `heap_retry_allocation` to grow the heap.
The historical name `heap_expand` identifies the default failure hook.
Verify the growth path with `heap_tail_size`, `allocate_dpmi_region`,
`heap_retry_allocation` and `runtime_break`. The last module publishes the
allocator at offset 0 and break adjustment at 150. Both paths restore
registers at 144. Check the initial heap sentinel and startup stores
independently of the object bindings. The DOS limit high word is at
offset 2. The rover and counters use field offsets 8, 12, 16 and 20 from
the heap state. Count the hardware blocks in both shared headers as
inline assembly at each use.

The native heap uses [hpstate.asm](../src/conventional/hpstate.asm).
The head and anchor name one pointer. The sentinel's previous pointer
also names the last free block. Verify that all three initial links target
the sentinel and that its previous and next links stay inside the
40-byte record. WLINK places 68 bytes of heap DATA before the 940 bytes
from [gfstate.asm](../src/conventional/gfstate.asm). The interrupt depth
and 11 callback dwords occupy offsets 824 through 871 within GF1 DATA.
The next 68 bytes hold 14 zero words, the integer rates `617400 / n`
for 14 through 32 voices and a zero alignment word. Check the table
against both frequency routines and the waveform update. Rate index 2
doubles as the critical-section state word. The two runtime flags follow
the 32 packed records and their count at GF1 BSS offsets 7,074 and 7,075.
The pending interrupt word is 2,084 bytes after the first flag in each
game. The independent link packs the hardware count, pending word and
critical depth together after both flags.

The third DATA block comes from [rtstate.asm](../src/conventional/rtstate.asm).
NASM and WASM share the [character classes](../src/game/ctype.inc).
Derive all 257 entries from ASCII rules, including the initial EOF slot
and 128 unclassified high bytes. After three pad bytes, check the empty
console lookahead and the default stream translation flag (0x100).
The runtime and game argument pairs occupy distinct slots. Resolve both
parts of the original far environment pointer against the same public.
Its selector at +4 ends just before the DOS version bytes. The lookup
calls `lot7p_strlen_` at +23 in the three-entry string module.

The fourth block, [iostate.asm](../src/conventional/iostate.asm), shares
[dosmap.inc](../src/game/dosmap.inc) and [ioslots.inc](../src/game/ioslots.inc)
with NASM. Verify the 20 error codes, the 20 handle modes and the 20 packed
streams separately. The pointer at +108 addresses the modes at +28.
Check its WASM fixup, WLINK address and LE loader write. The five active
streams occupy 26 bytes each. The second byte of the third flags word
is the stderr public. The 15 unused records end just before the 0x61
marker. The remove wrapper jumps directly to the DOS delete routine.

The file-open wrapper follows the 690-byte startup module. Preserve
the fingerprint across both pieces. The wrapper reads the creation
mode at EBP+16, supplies zero sharing flags and calls the adjacent
shared opener. The native build resolves the same call through
`openfd` and `sopen`. Resolve map, tile and archive callers through
`openfd` and keep the tile allocation entry distinct from cache reset.

The WLINK register restores include two aliases. Map loading uses
the eight-byte argument cleanup and atlas text uses the four-byte
one. The IPX and VESA exits discard 4 and 40 bytes of locals before
the six- and five-register restores. These shared link helpers earn
no additional coverage. Verify the two separate 50-byte DPMI images
and the extra node slot in the engine BSS.

Heap, GF1, argument and file BSS occupy 8, 7,540, 12 and 4 bytes in that
order. The framed vector wrapper contributes an empty paragraph-aligned
BSS segment. WLINK starts BSS at 1,952 after four alignment bytes. Engine
arrays follow at 9,516. The timer wrapper uses the same instructions
and calls a distinct GF1 public. Verify CODE padding separately
from stored DATA and project loader writes relative to each object.

Resolve the integer parser, scanner, stream and console fields by their
owning modules in the link map. Absolute fields require loader writes.
Check the destination object for both CODE and DATA. Check the two integer conversion entries and all three math
error entries even when they share a single external call. The extra
console byte and availability routines occur only in the patched games.

The GF1 DMA page ports and adjacent lookup tables share
[gfdmatab.inc](../src/game/gfdmatab.inc) across all four games and WASM.
Check all four controller entries, the DRAM setup and page callback,
the port routines, interrupt clearing, card reset and the interrupt
guard against the new link map. The status and page selectors occupy
offsets 2 and 16 of the 13-word port block. Exclude the alignment byte
before the GF1 semaphore increment and the alignment companions listed
in `native_gf1.py`. The AdLib control byte shares the low byte of the
voice I/O state. Both GF1 timers use the selector at offset 168 in
[gf1_callbacks.c](../src/c/gf1_callbacks.c).

The seven callback installers compile together with 9.5b. Verify the
two CODE records split at 174, the six entries in the first PUBDEF and
the last installer and alignment function in the second. The initializer
and installers retain slot offsets in the bindings. The interrupt
dispatchers keep the offsets in the instructions. Apply each once.

The interrupt release in [gfleave.inc](../src/game/gfleave.inc) stays in
assembly. Check its pending flag, the call to `lot7p_process_interrupt_`
and both four-NOP gaps in the WASM object. Both block transfers have
three relative calls and no data fixups. Check the word-read alignment
and all trailing helpers before excluding them from coverage.

For `check_8087`, verify the priority-2 detection entry, both initial no-op
callbacks, two private CODE addresses with addends 0 and 5, and the reset
branch into the initializer. Check the control word and flags against the
initialized DATA owners. Count both private callback returns as C.
See [the runtime sources](../LICENSES/README.md#watcom-startup-interrupts-strings-and-heap).

For formatted input, check the two relocated callbacks in the variadic
caller and all ten direct calls in the scanner. The scanset, numeric,
position and text destinations are separate entries. Verify the two
parser calls and both `%n` paths, including the one after end of input.
The variadic cursor is a pointer to the current argument slot.

Compile the seven input conversions together. The word and floating
readers share the return at +315 and the scanset reader calls back into
the same object at +386. Check the 14 DATA writes by the loader and 19
relative CALL fields separately. The floating marker `_fltused_` has no
fixup. Declare register preservation on the callback function types and
the conversion routines. This keeps ES live across indirect calls.
A zero result can still modify the destination. The game uses decimal,
hexadecimal and string conversions for audio configuration.

For formatted output, apply the Watcom register convention to the writer
function type before compiling the indirect calls. Both callbacks preserve
ECX. Check all nine CALL ECX sites and the two external calls. The second
OMF record starts at 172 and uses external ordinal 2 at local offset 35.
The 28-byte state, four-byte near pointer slots and eight-byte far pointer
slots must agree in both games. Use the exact path
`src/game/buffer_emit_byte.asm` to focus the prologue callback. Its C
source is also compiled for `campaign_buffer_emit_byte`.

The 998-byte value converter has 13 direct calls to nine distinct publics.
Keep the int and long entry points and their base-36 alphabets separate.
Compile both bounded length loops together. The two wide exits branch to
the narrow loop's POP ES at +30. Check their original adjacency and their
relative WLINK addresses. Both initial floating callbacks point at the
missing-support diagnostic. Verify its message in `shared_data` and its
tail jump to the console error path at `runtime_entry` +559. The output
dispatcher uses the same slot as the initializer's first store.

Watcom's decimal members each join two adjacent source spans. Verify the
normalizer from both callers. The integer converter recovers its power
table address from the stack and compares the high dword first. Keep the
176 table bytes outside instruction coverage. For the zero-result forwarder,
radix conversion and case-conversion callers, bind each transfer to the
owning module's public symbol and check the displacement in both layouts.

`engine_state.c` supplies real BSS arrays to WLINK. Check their sizes,
OMF public offsets and map owners. The trial places the two register
restores together. Lot7P jumps from the end of the ART initializer to the
serial installer's exit. Check both return paths and both animation entry
points against callers in each game.

The text renderers use the last six bytes of the wall column drawer.
The palette remapper uses the five-register exit at +1131 in the wall
visibility module. The map grid and line drawer share the box test's
RET 4. Assemble these returns from the same includes with NASM and WASM.
Omit their bytes from WLINK credit.
Verify the planar text call back to its own drawing entry separately
from the string length, allocation, cache reset and remapping calls
between modules. Keep Build's random seed in engine state. The runtime
generator owns a separate seed.

`verify_native.py` checks the LE objects, page map, loader records, OMF
contents, map ownership and all 256 vectors. Every instruction outside
a symbolic operand must match exactly. Resolve each field and relative
target in the linked layout and independently in every original placement.
Check record width in each layout, including writes across a page boundary.
A full fixup buffer can move a later group of WLINK records ahead of an
earlier group on the same page. Require the exact page directory and all
physical records with multiplicity. The original image still requires
every byte, including the original loader record order.
See `native/linked.json` for the WLINK offsets and resolved operands.
Exclude the exit harness, extra restore paths, BSS, gaps, unplaced companions
and additional aliases of a single public. Keep the exact build until every
output and loader record matches.

Compile both field writers together. The mantissa has three short branches
back to the exponent writer's `pop esi` and `ret`. Check both entries and
all three targets in the full 265-byte object, the game and the native link.
For general format, `-om` emits the logarithm on the x87 stack. Check the
cast's call to `__CHP` and the FPU setup jump to `__init_80x87`. Both
assembly helpers use the same sources under NASM and WASM.

Watcom 9.01's x87 modules require `__init_387_emulator` and `__8087` in
the native link. Some also reference `_fltused_`. Include them when the
actual runtime dependencies are available from source. Preserve all public
entries in each object, including calls resolved within that same object.
Each LEDATA starts a new set of fixup offsets. The external symbol
ordinals carry over between records. Check signed data addends once
against the effective address in the executable. The math dispatcher
uses a one-based index and the diagnostic path uses the third stream.
See [runtime source credits](../LICENSES/README.md#watcom-math-runtime).

The 9.01 selector reads and vector lookup adapt
[Fate's segment and vector ABI](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime)
and [Deer's DOS services](https://github.com/fgsfds/Deer-RE/tree/66896e14ee563ca918fa1462a6a1b4427944e995/src/runtime).
The patched-only console status routine ends at its return. Its following
zero belongs to `runtime_padding_8.asm`, also used after the delay thunk.

The startup callback table begins with the priority-32 argument builder.
`main_wrapper` sets heap growth, then reads the game vector and count from
BSS. Check both paths when moving startup code. The Watcom 9.01 compiler
generates the complete argument copy from `_inline_memcpy`. The two option
lookups use the 9.5b loop profile. Their register hints emit no instructions.

The environment copy is callback 7 at priority 32. Use the 9.01 loop
profile to keep the original far pointer in FS and scan through ES.
The selector has a +4 OMF addend. Check it against both loader writes
and the segment reload. Keep the 74-byte main wrapper separate from
the floating exception RET targeted by the first file-data pointer.
This RET follows the wrapper only in retail. Count the two-byte stack
reservation as inline assembly. The exit entries at +0 and +16 share
a fallthrough and both call the break hook.

The allocator follows [Fate's argument initialization](https://github.com/fgsfds/Fate-RE/blob/013e1470d6ab0e11d2302f23df760d5a6316d065/src/runtime/initialize_arguments.c).
The text writer shares its buffering strategy with
[Deer's writer](https://github.com/fgsfds/Deer-RE/blob/27755ac8bea78c80421f09707dd345cc62f7f870/src/runtime/write.c)
and [Fate's descriptor writer](https://github.com/fgsfds/Fate-RE/blob/013e1470d6ab0e11d2302f23df760d5a6316d065/src/runtime/write_descriptor.c).
Count each expansion of the DOS services in `doswrite.h` and the dynamic
stack allocation as assembly. Check LEDATA offsets within each record and
external ordinals across the complete object.

For shared open, locate the creation mask four bytes before the handle
count and resolve the default translation through the stream parser's
mode word. The attribute query has a conditional carry path.
Count its complete DOS block, each close, the zero-length truncate and
both open calls. The text reader discards CR and ends the current chunk
at Ctrl-Z. It performs no seek to undo read-ahead. The raw-mode helper
changes the descriptor flags before either device IOCTL.

For the [Gravis GF1 routines](../LICENSES/README.md#gravis-ultrasound),
start with `watcom-10.5-gf1`. It produces four-byte function alignment and
records `_TEXT` with `DGROUP` in the same LNAMES record. The page selector,
register selector and low and high data ports are consecutive words.
Check the packed voice array against the initializer and control path.
Each of the 32 records is 221 bytes. The active count immediately follows
the array. The data object has different trailing padding across releases.

Use `watcom-10.5-gf1-loop` for the voice slot initializer. This keeps
the original bottom test and the word-sized index into the 12-byte slots.
Its callback is at index 14. The priority field at +4 and the DMA flags
at +1 are OMF addends. LE already names each field's final address.
The `ULTRASND` parser calls the signed public at +10 in `integer_wrappers.c`
five times. Verify both the pointer to the environment name and its text.

The vector installer passes two far handler addresses to the IRQ
routine. Check each CODE offset with its CS selector and four-byte
loader record. Cross-check the DMA selectors against channel setup and
the active count against both the ramp-down and card reset loops. The
reset visits all 32 voices before restoring the requested count clamped
to 14–32. Count every POPF, including the three error exits in card setup
and both error exits in the loader.

Check the MIDI handler against the second vector in `music_operation_34020`.
The compiler's `__GETDS` call targets the runtime entry at +608. Its
selector comes from +116 in CODE. The MIDI counter sits 244 bytes from
the end of `runtime_voice_music_fpu_data`, whose size varies between games.
Verify callback words 1–8 in the voice dispatcher and 9–10 in the MIDI
dispatcher against both the initializer and each setter. Count the
explicit DS to ES transfer and the poller's CLI as assembly. In the
voice dispatcher count the IRQ guards and the CLI before selecting
register 8Fh. Its byte result must survive both active-low callback
tests, with independent repeat masks for waveform and volume.

All four DMA functions share `gf1_dma.c`. Check all 583 bytes of CODE,
including the seven-byte companion after `runtime_platform_36cf8`.
The count reader starts at +472 and ends at the patch reader. The
channel records have a 17-byte stride.
The two configuration callers zero-extend a byte before the page lookup.
Keep the whole 512-byte window within the initialized data. The DMA wait
loop (`voice_support_36010`) uses `watcom-10.5-gf1-loop`. Count the two
standalone CLI instructions as well as the save, disable and restore.

The transfer record in `gf1xfer.h` has a 16-byte cursor followed by
three control bytes. Check the stores in `voice_support_35d18` against
the advancing callback in `voice_support_35ee4`. Its address occurs as
a CODE relocation at +61 in `voice_support_35cbc`. In the retail campaign
the callback's page increment has a DATA relocation at +282, projected at
+4094 and −2 on successive pages. The other editions have one projection.
Check both exits of `voice_support_35dcc` and its two calls to the port
upload loop.

Check `patch_file_read` against both calls in `validate_patch_file` and
all three in `load_patch_file`. Require the 3Fh service and the four-byte
loader record for the shared error word. Check `runtime_platform_36e0c`
and `runtime_platform_36ea4` together. Each IRQ table record holds a
two-byte vector followed by a four-byte offset and a two-byte selector.
Check the initial vectors and both directions of each far pointer transfer.
For the `voice_support_3646c` upload loop, verify the additional byte port
against the independent DRAM reader.

The five timer entries share `gf1_timers.c`. Request their assembly stems
`runtime_platform_37160`, `runtime_platform_37184`, `runtime_platform_37248`,
`runtime_platform_3730c` and `runtime_platform_37378`. Each check requires
the complete 642-byte object. Count both restore paths for each enable
routine. The final startup callback has three stored address bytes and one
loader-supplied zero. Require a four-byte CODE relocation. The 73-byte
waveform record has two fractional loop offsets in one byte.

SpaceWare spans eleven routines between the mixer and mouse extension.
Use `watcom-9.5b-unoptimized` with stack checking enabled. The first
relocation in every routine calls `__CHK`. The driver copies a 28-byte
packet through a paragraph address. DPMI 0300h takes a separate 50-byte
register image on SS. Check the vector scan's dword store and the two
low-byte readers against the initialized value 0x7fff. Watcom's
`FP_SEG` register convention recovers the transfer from DX without
handwritten instructions. Check the full public and body for both
packet directions and both status calls, which share operand layouts.

The adjacent twelve mouse routines use `watcom-9.5b-unoptimized-nocheck`.
Check the far interrupt entry against the relocated address installed
by `set_mouse_callback`, the `__GETDS` call and the final RETF. The
protected-mode register set, real-mode DPMI image and conventional packet
are separate. The assembly name `MOUSE_REAL_MODE_DS` points to ES at
+34. The allocation words follow the image at +50 and +52. Check both
overlapping dword reads and the shift arguments at the two campaign
calls. The query and packet copies read through DS and write to a far
destination. No runtime object or inline instruction supplies these copies.

For the LTART prologue, start with `watcom-9.5b-386-default`. The player
tick saves both views before it runs player updates. Cross-check its stores
with the interpolation loads in `prologue_view.c`. Check the second tick
public at +193 against the sector and player sound calls. The keyboard
operands name one array with four scan-code addends. The sector operand
names the array with a +20 floor displacement while the NASM definition
already names the member. Bind each displacement once and check both
editions separately. Count the two-byte BIOS interrupt in the screen
sequence as inline assembly.

The player setup unit has entries at 0, 232, 400 and 601. Verify the
sector picker's frame and both outgoing calls even though no direct
caller survives. The point test receives a promoted integer and uses
the low word as its local sector. Check the 40-byte sprite members
against the loader. The input path reads the active device word and
copies 28 bytes between adjacent controller buffers. Confirm the ten
volume levels, both wall indices and the two branches and final jump
to the shared input return. Player setup rejoins five bytes later.

For the Build engine, start with `watcom-9.5b-default`. Its byte-aligned
CODE and default scheduling recover `animateoffs`, the packet checksum and
both sector queries. Accept an empty Watcom register contract only when
the pinned object shows the actual instructions and operand widths.
The real-mode and audio modules have their own profiles. Keep the compiler's
distinct external symbols even when the assembly build passes one map
anchor. Check array offsets and LE widths against another original user,
including the checksum initializer and the ART loader. Retain the
[Build license and attribution](../LICENSES/README.md#build-engine).

For `project_wall_span`, check the sector stack before the clipping
tests. A close portal can enqueue a sector even when its wall is
rejected. Keep the projected column depths separate from the original
view coordinates. Both exits jump to the wall comparison routine's
36-byte stack cleanup. Count the table square root, absolute value,
four rotations and four projection divides as inline assembly.

For `draw_rooms`, follow the call from campaign game logic or the
prologue view. Check both wall comparisons against the same entry
and follow the shade-table setter into the patched renderer operands.
Keep the scan-chain index separate from the wall number. The scratch
buffer before the tile archive spans 4 KiB. Palette setup uses its
first 256 bytes, screen capture uses it for rows and room drawing
clears whole dwords for the group flags.

Check the 200-line switch from the campaign controls and the prologue
sequence. The copy modes program PIT channel zero, wait for one retrace
and measure four intervals. Keep both 16-bit samples unsigned before the
wrapped subtraction. In the banked copy, check the VBE bank in DX and
the cached byte in DL against their separate users. Each of the two
plane masks selects a pass over 8,000 groups of eight pixels. Include
the port I/O, clears, retrace waits and plane loops in inline coverage.

Check the 350-line mode and the 336-row map area of the split 480-line
display. The saved mode height and change flag have two-byte LE targets.
The planar row count and display offset have four-byte targets. Follow
the map's grid and line calls through the shared RET 4. Count the latch
read, grouped column writes and clear loops in the inline ranges.
For a vertical line Watcom keeps the column in ECX across the mask
index write when the row is expressed as five times Y shifted by seven.
Use the byte address for horizontal and vertical spans. Only diagonals
advance one bit at a time. Include both 36-byte pixel writers and the
three-byte stack release in the 130 inline bytes.

The keyboard timer updates three signed axes, then decays each towards
zero. Check the scan codes against the 17-byte settings read, the live
key table against the interrupt handler and the low bytes of the axes
against the campaign and prologue consumers. Both timer calls enter the
same routine. All four tail jumps restore EBP at the ART initializer and
continue through the five-register return at the serial installer.

The viewport builds a symmetric angle table, fills both initial clip
arrays, then exposes a separate cache entry at +434. Verify the sector
tile numbers at +12 and +24, the wall and sprite tiles at +16 and the
sprite status at +30. Both map structures retain their 32-byte stride.

Each font renderer checks the other's 1,024-byte font references.
The planar entry reads the VGA latches before eight separate store sites.
Keep the default promotions on `koutp` and `drawpixel`. Both renderers
share the RET 8 in `draw_wall_columns`. The projection module's last
public advances the Build random seed. Check the write of 17 from the
campaign or prologue independently of the runtime library generator.

The atlas and number routines share a RET 4 in `timing_and_box_test`.
Visibility shares a RET 16 in `tile_copy`. Check both immediates. The PCX
writer at +224 calls its module's pixel reader twice and uses the effect
remap table as a 256-byte buffer. Check both internal relocations, the
retail prologue's two calls to +224, the initial header and 16-color palette.
Count `mul5`, pixel stores, port I/O and explicit stack releases as inline
assembly. The ordinary volatile VGA loads are compiler output.

A `do` loop for the sprite list heads avoids the 9.5b `__STOSB` helper.
The nine routines share one object. Check all eight internal calls and
both public records. The first record precedes the final CODE block.
The two previous-index arrays are private to this module. Check their
reset writes against insertion and their insertion writes against reset.

A DOS interrupt uses the packed register image at `MAP_VERSION + 0x1116`,
immediately before the VESA block. Check ECX at +24 and EDX at +20.
Verify the 384-byte serial template in `engine_data`, including the
21-byte field prefix. The real-mode ISR stays in assembly. Check the
queue pointers against the packet and interrupt handlers.

The IPX registrar shares the ART frame cleanup at +734. Check the two-byte
LE targets for the adjacent name, local address and network address tables.
Control replies contain one byte per peer. Preserve both broadcast helpers
and the leave helper's short jump into the join path.

Check both object-1 interrupt pointers into `communications_interrupts`.
IPX installs the entry at +0, which jumps to the shared interrupt return
at +596. The UART enters at +225. Require both Watcom `__GETDS` calls,
the timer's jump to +596 and the common eight-byte restore through
IRETD. Count the six inline port instructions in the interrupt handlers
as assembly. The IPX initializer also writes a
17-byte service routine into DOS memory at runtime. Only the compiler's
stores exist in the file. Count the four direct interrupt instructions
and all UART port instructions as assembly. Check the four serial queue
calls and the separate IPX call against the two exports in
`ipx_and_serial_send`.

The profiling report exits twice through the ART loader's six-register
return. Verify the ten 20-byte padded names in `engine_data` and the
74-byte format block in `shared_data`, including both bar glyphs.
Keep the timer volatile. Watcom reads it again after the zero check.

The map archive uses 34 offsets. Check its stream and index against
`main_resources` and retain the two-byte LE targets. The archive calls the
byte-count entry of `fill_pattern` with 128 despite the `CLEAR_DWORDS` name.
The file loader clears 128 dwords per array. Count those string instructions
and both file routines' frame adjustments as assembly. Verify their common
`ret 8` in `draw_wall_columns` and the prologue copies without file callers.

Check the tile cache reset against the FIFO reads. Watcom 9.5b can emit
the same instructions for three separate zero stores and one chained
assignment while swapping the head and cursor in EXTDEF. Check their
individual FIXUPPs before accepting a probe. The initialized cache base
and size use two-byte LE targets in the games. The fresh WLINK trial
resolves its own zero-initialized state and record widths independently.

For palettes, check the 12-byte filename in `shared_data.asm` and the
packed table pointer at cache base +23 in `engine_data.asm`. The shade
setter patches 14 renderer operands. The translucency setter patches one.
All 15 are CODE targets. The remapper exits through `wall_visibility` and
restores EBP in place of EDX. The loader uses the serial installer's exit.
Count all seven VGA DAC writes in `setup_effect_palette.c` as assembly.

For the copy display, check both VESA exits at the serial installer's
40-byte stack cleanup. The VGA setup error path jumps into display
initialization with its message on the stack. Check the print call, stack
cleanup and transfer to process termination. Count the selector read, BIOS
mode instructions, VGA ports and three PIT outputs as assembly. Shutdown
uses the saved 6-byte vectors from display initialization. Its `VIDEO_DRIVER`
field names the serial or IPX backend, and its final allocations are the
translucency pointer and tile cache.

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
| `watcom-9.5b-386-default` | `-3r -mf -s` |
| `watcom-9.5b` | `-4r -mf -s -ot -or` |
| `watcom-9.5b-loops` | `-4r -mf -s -ot -or -ol` |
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
resume it. Use [routing](RESTORATION-AGENTS.md) for independent research/review.

For aliased spans, keep one verified canonical production placement. Update the
manifest recorder so regeneration does not restore a redundant ASM writer.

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
assembly covers Watcom's fill, comparison, heap block manager, x87 setup
and decimal conversion routines, the interrupt slots, five self-modifying
renderer and patch units, and qualified inline blocks. See `restoration_coverage.KEEP` and the
[decimal conversion evidence](../LICENSES/README.md#decimal-conversion). All other identified assembly,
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

Follow the [documentation rules](../AGENTS.md#documentation-rules) for tracked prose.
