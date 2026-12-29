# Reconstruction

## Reference builds

| Version | CRC32 | File size | LE payload offset | LE relocation records |
| --- | --- | ---: | ---: | ---: |
| Retail 1.0 | `D6CC00A8` | 1,008,031 | `0x40800` | 28,620 |
| 1.01 / 1.1 / 1.91 | `4228EC31` | 993,855 | `0x40000` | 28,383 |

The pinned sizes and hashes were measured from `engine/game.exe` in
the archive folders `retail-1.0` and `patched-1.91`. The latter contains
the executable shared by the 1.01, 1.1, and 1.91 releases.
[Binary archive](https://github.com/fgsfds/dos-build-exe-archive/tree/0b485f334a592f2db66b2eec7520f0751278e1cb/binaries/extreme-paintbrawl)

## Build inputs

The production build combines NASM and Watcom C sources under [src/](../src)
with historical objects. The Python linker and manifests live in [tools/](../tools).
The [unit registry](../tools/data/restoration-units.json) selects complete C
replacements independently for each release.
The [rasterizer](BUILD-SOURCE-REFERENCES.md#writable-rasterizer) builds
directly with NASM in OMF mode and uses the existing section bindings.
The [Watcom runtime sources](#watcom-runtime-sources) also produce complete
OMF modules. Pinned versions of those members serve as comparison inputs.

- [versions.json](../tools/inputs/versions.json) pins executable hashes, object layouts,
  entry points, and startup bindings.
- [runtime-layout.json](../tools/inputs/runtime-layout.json) places assembled game and
  runtime sections and supplies their version-specific bindings and
  relocations. The linker derives jump-table relocations from the entries.
- [The OMF layout](../tools/inputs/omf/layout.json) records member hashes, provenance,
  placement, and bindings for historical Build Engine, audio, input, and
  Watcom objects. Audio and input members come from the Redneck Rampage
  archives. `tools/inputs/watcom-startup.obj` is the Watcom C/C++ 10.5 DOS
  `CLIB3R.LIB` member `cstrt386`.
- `tools/inputs/dos-stub.bin` matches the first `0x2c90` bytes of Watcom C/C++
  11.0c `BINW/WLINK.EXE`. These matches establish the provenance of the
  supplied objects and stub. The original toolchain version for every
  game object remains unknown.
- [zero-fill.json](../tools/inputs/zero-fill.json) gives payload offsets and sizes for
  zero-filled ranges. [relocation-order.json](../tools/inputs/relocation-order.json)
  gives zero-based page indices and source-order permutations.
- [tools/inputs/nasm](../tools/inputs/nasm) contains the Windows NASM 3.02 binary
  and its [BSD 2-Clause license](../tools/inputs/nasm/LICENSE).
- [tools/inputs.sha256](../tools/inputs.sha256) pins NASM, WCC386, W32RUN
  and DOSBox Staging. The build checks these tools before use.

### Watcom runtime sources

The [runtime assembly list](../tools/build_crt.py) selects whole members of
Watcom 10.5 CLIB3R, MATH387R and EMU387. Their NASM wrappers and instruction
includes come from [Deer-RE at f92aad4](https://github.com/fgsfds/Deer-RE/tree/f92aad47fa2489e12c03c1bb4b8cfbe80e80130b/src/runtime),
including the Fate-RE fill, DOS and initializer routines credited there.
EPB declares DGROUP even for empty data segments. Both releases check
segment attributes, group membership and order, contents, public and local
entries, external names and ordered typed fixups before linking from source.

The assembly preserves the runtime's multi-entry register contracts.
The fill routines share a pattern in EDX, the interrupt dispatchers index
three-byte vector slots and the initializer walks the XI and YI boundaries.
The math helpers use register pairs, x87 state or multiple Fortran and C
entries. The six bytes between fill routines and the 176 bytes of decimal
constants are outside the instruction counts. The NOP after INT3 executes
when that handler returns.

The DOS [date and time](../src/runtime/gtime386.asm) entry points adapt
[PowerSlave-RE](https://github.com/fgsfds/PowerSlave-RE/blob/17bb5665f42330badd2987c937a215ab1e651c12/src/gtime386.s).
The [directory searches](../src/runtime/find386.asm) follow
[Fate-RE](https://github.com/fgsfds/Fate-RE/blob/59df3ddd31325e1bf59b1d59d17e5768def93d81/experiments/conventional/find386.asm).
The Intel extender copies a 43-byte disk transfer area. The
[vector reader](../src/runtime/d_getvec.c) follows Deer's CLIB3R source
with an eight-byte ES and interrupt boundary.

The x87 [startup](../src/runtime/dosinite.asm), [software emulator](../src/runtime/emu387.asm)
and operand comparison adapt [Deer-RE's Watcom reconstruction](https://github.com/fgsfds/Deer-RE/tree/74c20855eea094432d4840cee5d59e46a960ae22/src/runtime).
The emulator has 692 typed fixups. The 292 relative operands resolve
in CODE and the other 400 produce LE sites. Compare each in-place signed
DWORD plus the FIXUPP displacement while keeping the frame, target and
site order. Only the comparison view combines the two parts. The linker
receives the assembler's original object. NASM lists the three INT 7
entry points in address order.

The instruction count excludes 1,700 bytes of emulator constants and
dispatch tables plus the two-byte alignment before the first table.
The startup and emulator state blocks contain 73 and 122 zero bytes.
The [runtime DATA source](../src/remaining_runtime.asm) still provides
their storage in the exact build.

The [checked x87 division module](../src/runtime/chipd32.asm) adapts
[Deer-RE's CHIPD32](https://github.com/fgsfds/Deer-RE/blob/74c20855eea094432d4840cee5d59e46a960ae22/src/runtime/chipd32.asm).
Both assemblers share the divisor check and register templates. WASM
emits the three private procedures as LPUBDEF records. NASM keeps them
local, so the exact build checks their listing offsets against the archive.
The assemblers flush CODE and DATA32 in opposite orders. Compare the
typed operands in order within each segment.

The member owns 284 bytes of DATA32, including all 64 dispatch pointers.
The exact build derives the DATA32 position from the existing CODE binding
and resolves the pointers through the assembled object's FIXUPP records.
The final pointer spans the initialized file extent and one loader-supplied
zero byte. Both release layouts now omit the old hand-entered table.

[Character sets](../src/runtime/rtbits.c) use Deer's C implementation and
the original eight-byte CONST2 table. Both [strpbrk](../src/runtime/rtpbrk.c)
and [strtok](../src/runtime/strtok.c) import its two symbols directly.
WCC386 10.5 with the same small-model register flags reproduces the
original target frames as well as the instructions.

## LE layout

Both executables use 4 KiB pages and three LE objects. The first object
contains game and engine code. The first Build Engine section starts at
object-relative offset `0x4cc0e` in retail and `0x4a0ce` in the update.
The 221-byte second object contains RDTSC timing, x87 precision setup,
and gameport polling code. The third object contains initialized data,
including game strings, lookup tables, and runtime startup entries.

A relocation operand spanning pages gets a record on each page, with a
signed negative offset on the second. The final initialized page ends
three bytes into a four-byte operand whose high byte is zero. Most pages
match when source-ordered records are packed into blocks of up to 512
bytes and the blocks are written in reverse order. Four retail pages and
five update pages use the explicit permutations in the relocation-order
manifest.

## Binary dependencies

The current exact builds still select historical objects. Record the
release, archive, member, digest, license and sections for each provider.
Verify bytes and fixups and [report binary inputs](C-RESTORATION-PROGRESS.md)
separately. Keep extracted game objects in private research only.

For final acceptance build every selected code member from authorized
source with its measured toolchain. Check startup, runtime, embedded stub
and implicit library searches. Rebuilding a library index around a binary
member leaves that member precompiled.

## Conventional build migration

Develop the conventional build alongside the exact build in isolated `work/`
directories. Study the ordering and subsystem boundaries in Blood-RE and
Redneck-Rampage-RE. Establish EPB's compiler and linker versions, optimization
flags, object order, alignment, CRT startup and DOS/4G settings from measured
trials in each release. Record only findings that change the next trial.

1. Use WMAKE with shared WCC386 and NASM or historical assembler rules,
   per-module flags, explicit object order and version-specific WLINK response
   files. Build independent subsystems where practical. Use WLIB archives
   where member selection preserves layout, otherwise link ordered objects.
2. Consolidate compatible units while preserving ABI, symbol visibility, data
   layout and code generation. Prefer whole relocatable OMF objects and
   symbolic references. Avoid slicing, multipass merging, hardcoded addresses,
   new manual relocation tables and post-link patches.
3. Let WLINK resolve symbols, place segments and emit LE relocations. Replace
   the placement, fixup, ordering and packing work in `build_epb.py` and its
   helpers as each subsystem qualifies. Count unique measured CODE bytes in
   the README's WMAKE / WLINK row only after a reproducible native link and
   verified bytes and relocations. A matching DOS stub alone earns no credit.

Promote the new build only when a clean checkout reproduces **both** pinned
executables, LE record order and regression results with zero precompiled code.
Repeat from empty outputs without Python, reference images, manual placement
inventories, custom packing or post-link changes during staging, compilation
or linking. Use Python for analysis and independent verification.

### DOS subsystem build

The [experimental makefile](../experiments/conventional/makefile) builds
`cache1d.obj`, `mmulti.obj` and a Gravis `gf1.lib` from source. In a fresh directory under
`work/`, stage the makefile, [gf1.lst](../experiments/conventional/gf1.lst)
and the C files and headers from `src/audio` and `src/build` together.
Use DOS Watcom 10.5 WMAKE and WLIB with the same WCC386 and W32RUN as the
exact build. Put the tools on the DOS path and run `wmake all` there.
The response order is reversed because this librarian prepends members.

After validating the exact build, compare the loose objects and archive from
the repository root with the matching-decomp plugin installed.

```text
python experiments/conventional/verify.py work/<stage> --rekit <plugin>/scripts/rekit.py
```

The check covers sections, public and private symbols, fixups and physical
member order in both releases. The archive still needs driver globals, assembly
entry points and CRT imports before a native link can establish LE placement.

### Native core link

The [core makefile](../experiments/conventional/core/makefile) links
71 C and 24 assembly modules. WMAKE uses WCC386, WASM, WLIB and WLINK 10.5,
with DOS/4G settings from the matching linker configuration. The WASM
wrappers from [Deer-RE](https://github.com/fgsfds/Deer-RE/tree/f92aad47fa2489e12c03c1bb4b8cfbe80e80130b/src/conventional)
share the NASM build's instruction includes. Both response files use the
original relative order. Retail places `__stos` after `rtchr`. The update
places it before `rtmemcpy`. All imports resolve within these objects.

`wmake gravis` uses C sources and eight relocatable members built from
source by the pinned host NASM during staging. WLINK resolves the GF1 port,
interrupt, memory, sound and voice routines. It combines five startup
members between `Gf1InitStart` and `Gf1InitEnd` in timer, sound, UART,
voice and memory order. The remaining digital, MIDI note and DMA records
need more of the original driver and CRT. The four C data tables and
the five startup members add no instructions to the WLINK percentage.

The [WASM division wrapper](../experiments/conventional/core/chipd32.asm)
lists DGROUP in reverse because WASM 10.5 reverses the GRPDEF members.
WLINK places DATA32 and emits the 64 data-to-code and seven code-to-data
relocations itself. The verifier resolves both directions from the map
and the compiled objects without using the production layout.

`wmake game` compiles the two map tile classifiers. Their instructions,
like the separate CRT port functions, are measured from the original
NASM listings by release and address. The GF1 detector calls the restored
`inp_` and `outp_` entries. The terminal check calls `isatty_` with the
same target frame as the original small-model object.

`wmake audio` builds a five-member library using only the restored sources.
The linker selects `pitch`, `ll_man`, `dpmi`, `dma` and `debugio` in that
physical order. WLIB prepends each input, so the makefile supplies the
reverse order. DPMI owns 40 bytes of uninitialized register storage.
WLINK resolves its interrupt calls against `rtint` and `rtintx`.

`wmake mact` builds nine [MACT modules](../src/mact/SOURCE.md).
WLIB reads [the member list](../experiments/conventional/core/mact.lbc)
in reverse insertion order. Verification compares every member with its
loose object and the exact build. Only `tlibdos` enters the images, where
WLINK resolves its three time calls to `gtime386`. The other eight
members receive no link credit.

`wmake buildlib` independently compiles the [Build engine trial](BUILD-SOURCE-REFERENCES.md#local-build-library),
cache and network sources. The default stage also produces this archive.
The verifier checks each member against its pinned EPB object, including
the private definitions, literal data, BSS and ordered LE records at both
historical placements. Neither link trial pulls in `build.lib`. It earns
no additional WLINK coverage.

The two test images use `strpbrk_` as a link-only entry. **Do not run them.**
They lack startup and the original stack segment, so WLINK warns about the
missing stack. These results establish a working linker for this subset.
The 10.5 stub differs from the full game stub, and the subset has no
page-crossing operands.

The [x87 detector](../src/runtime/chk8087.c) follows
[Deer-RE](https://github.com/fgsfds/Deer-RE/blob/e6ace45a595e4212fcb65061ca8557833d06dceb/src/runtime/chk8087.c)
and [Fate-RE](https://github.com/fgsfds/Fate-RE/blob/1253732fa8fba609f376518e8ff558fc137a8306/src/runtime/spawn_fpu_callbacks.c).
EPB keeps the two status bytes in separate registers. Its 18 inline bytes
probe the coprocessor and save and restore x87 state. The
[startup members](https://github.com/fgsfds/Deer-RE/tree/b587a78bbfaf41a6d132680c7a94fad8588b2e84/src/conventional)
supply the priority-two XI callback, the hardware and emulator flags
and the DOS runtime state. The default save and restore hooks both point
to the [empty callback](../src/runtime/noop.c). The default exception
handler in `crwd386` occupies one byte inside a larger production assembly
unit and receives no separate instruction credit.

WLINK requires `__8087` for `frexp` even though no instruction addresses
it. Check all EXTDEF names, including those absent from FIXUPP records.
The verifier compares the native state and callback records with both
verified production images after linking. The conventional build has
no dependency on those images.

After exact validation, supply the path to a local Watcom 10.5 BINW
directory matching [the tool hashes](../experiments/conventional/core/tools.json).
The launcher uses the bundled compiler, W32RUN and DOSBox Staging. Choose
two unused stage names. Each run stages source in a clean directory under
`work/`, links both images and checks an unchanged WMAKE pass.

```powershell
$core = './experiments/conventional/core'
& "$core/build.ps1" -Binw $binw -Stage core-a
& "$core/build.ps1" -Binw $binw -Stage core-b
python -B "$core/verify.py" work/core-a work/core-b --rekit $rekit
```

The post-build check validates the physical archive order and compares
each member with the compiled object, excluding only WLIB's validated
timestamp comment. It compares whole objects to the exact build, resolves
local and public symbols from the maps, and compares every contributed
byte, relative call and ordered LE record against the linked images.
The first page has 164 seven-byte records. WLINK emits the final 18,
then the middle 73, then the first 73. The verifier keeps encounter
order within each page before applying the 512-byte block rule.
The 64 division pointers occur before five lower-addressed GF1 callbacks
in the relocation stream. Moving all five callback objects before the
division module, or splitting them two and three around it, moved the
records with the objects. The verifier needs no game permutation inventory.
It also requires identical image hashes across clean builds. After a
verified source or recipe change use `--write` on that check to refresh
the [native report](../experiments/conventional/core/verified.json)
before updating coverage. Only audited instruction ranges count in the
overlapping WMAKE / WLINK row.
