# Historical source and linker reconstruction

## Two milestones

The [production build](EXACT-BUILD.md) already reproduces all 741,347 bytes
and 23,359 LE records. It uses a custom packer, a recovered stub and
[ordered relocation metadata](../tools/data/le-relocation-order.json).
This proves image identity. The independent historical build remains open.

Allocate roughly 80% of effort to source restoration and 20% to toolchain
research. Keep the exact pipeline usable while the experiments evolve.
Continue matching C when linking is blocked. Carry verified compiler or
layout findings back into source work early.

The [cache and network trial](../experiments/conventional/README.md#linked-cache-networking-and-dpmi)
links 11,891 bytes and 709 LE sites under both compiler kits. The packet
unit now generates every shared exit. The cache calls the restored heap
wrappers directly. Its last BSS pointer provides the start of the broadcast
history guard. The verifier checks the adjacent storage, all four references
to the first normal row and all 154 external names. Socket changes and
initialization now use the same receive pointer without a linker alias.
The temporary host still supplies other DATA and a formatting callback.

The [renderer trial](../experiments/conventional/README.md#linked-room-and-sprite-renderer)
adds the seven VESA procedures immediately after the DPMI services. WCC386
10.0a generates the mode setup jump into the ceiling sprite return and the
page selector jump into the column return. The split exact build still
needs a five-byte assembly jump and a three-byte frame release at those
sites. The 32-byte state reset after presentation closes the last gap
before the heap wrappers. The DPMI services, cleanup registration and
engine heap already occur in the network trial.

The [menu trial](../experiments/conventional/README.md#linked-menus-and-save-slots)
now starts with text trimming. Both WCC386 versions reproduce the marker
RET, the shared text and selection exits, and the three switch alignments.
In 10.0a, keeping the centered row in EDX and its X in EBX preserves the
private renderer's length. WLINK resolves the frame's renderer call and
both names for the first font width. The verifier counts only the two
matching public ranges. The remaining 1,702 bytes include `show_intro_`,
its following table and the private row pass. The combined startup
link verifies the intro using an extra compiler object.

The [board path trial](../experiments/conventional/README.md#linked-board-paths)
connects the complete actor dispatcher to all 25 board initializers. The
packed records and sprite fields use ordinary OMF addends. Both linkers
generate all 176 dispatcher sites. Compiling the dispatcher with 10.0a
instead of 10.5 shortened the object from 1,886 to 1,876 bytes and changed
the argument loads around both calls to the path selector. Keep 10.5 for
these objects when testing the older linker and C library. The messages
in the link harness use DATA storage because 10.5 puts constant arrays
in CODE. The verifier checks the target object as well as the address.

- Prefer credible declarations, named fields, ordinary expressions, symbolic
  calls and relocatable OMF symbols. Preserve FIXUPP records. Check natural
  code with the right ABI and optimization before using register constraints.
  Keep original assembly where provenance or instruction evidence supports it.
- Treat one-function objects, synthetic frames and register helpers as
  provisional. For example, the sector activation entry shares an assembly
  frame and uses empty register bindings. Its exact bytes and fixture results
  establish the handoff. They leave the original source form and unit open.
- Test groups of adjacent functions for shared statics, string pooling,
  public order, alignment, padding and flag consistency. Check global
  declaration order and BSS separately. Distinguish compiled sources,
  hand assembly, archive members and opaque objects in every result.
- Keep existing byte, LE binding and behavioral gates. Avoid new manual
  relocation lists, address patches or custom link transformations. Store
  experiments and maps in ignored work directories.

## Conventional build migration

The project goal is a reproducible `WMAKE` build from source and verified
historical dependencies. Develop it alongside the exact build. Use the
[Redneck Rampage and Blood recipes below](#evidence-from-related-projects)
as examples of build organization. Determine Fate's tool versions, flags,
object order and linker settings from Fate-specific evidence.

The first [WMAKE subsystem build](../experiments/conventional/README.md)
now links ten restored functions from five whole objects. Its direct and
archive trials each produce 117 native LE records. Replaying WLINK's
archive selection as explicit objects yields an identical file when the
output basename stays fixed. The harness, storage and shared exits remain
experimental. No game image or Python builder participates.

The [shared-return trial](../experiments/conventional/README.md#compiler-generated-shared-returns)
builds fourteen source groups in one translation unit. WCC386 generates
all seventeen cross-group returns and keeps 1,025 OMF references.
Both `wallfront` and `screencapture` jump forward to the register restores
in `ceilspritescan`. The `pushmove` return shares the last six bytes of
`copytilepiece`. Watcom emits the 64-byte local stack release and a jump
to the three register restores and `ret 16`. Missing intervening functions
still change branch distances. This 15,718-byte unit remains experimental.

A second [WMAKE trial](../experiments/conventional/README.md#watcom-100a-walls-and-ega-text)
uses WCC386 10.0a and WLIB 10.5. The wall scans and EGA text retain all
416 symbolic references after the compiler shares the original wall
return. Two clean builds agreed on the full 6,909-byte CODE segment.
The distance of the final jump still depends on the missing intervening
source.

The [movement trial](../experiments/conventional/README.md#movement-and-height-queries)
uses WMAKE and WLIB 10.5 with either WCC386 version. Each produced
the same 10,309 CODE bytes and 278 ordered OMF fields. The seven
functions share two returns. Watcom generates the frame releases and
all five local jumps to the original restore sequences.
These trials leave the exact build in place.

The [editor link](../experiments/conventional/README.md#linked-map-editor)
covers eight functions and 6,596 consecutive bytes. The October 1995
`ENGINE.OBJ` places `printscreeninterrupt_` between `getmousevalues_`
and `drawline256_`. Both WCC386 versions reproduce the interrupt and
the seven following functions together. The three shared returns
still jump to the last six bytes of `drawline256_`. WLINK 10.5 selects
one WLIB member. The driver supplies a timer callback and storage.
Three clean links reproduced all 175 LE records and the same executable.

The [slope link](../experiments/conventional/README.md#linked-slope-renderer)
combines a whole renderer with three existing source objects. The two
compiler versions produce identical objects. WLINK resolves all 301
fields across the four members and emits 337 LE records for the trial
including its driver and runtime. The driver, four hooks and two shared
returns remain test support. The renderer also uses more assembly overall
than the default implementation.

The [startup link](../experiments/conventional/README.md#native-startup-link)
uses `file gamecore.lib` to link twelve consecutive objects with the
restored main, Build's square root and Watcom startup. Both toolchains
place all 4,497 CODE bytes at their demo addresses and resolve the 102
relative fields. WLINK generates 274 LE sites, including nine internal
melee references. The two linkers agree on all 18 groups of shared
targets. Both reproduce their own output from clean stages. The links
still depend on a test host for 33 callbacks and provisional storage.
Replace those providers before treating the startup path as runnable.

The [combined startup and menu link](../experiments/conventional/README.md#combined-startup-and-menu-link)
retains the startup addresses and now links the renderer, cache and
networking with the front end, menus, sound, synchronized play, saved
games, board updates and actor initialization. The DPMI wrappers
immediately follow the network archive. The network history follows
the cache file pointer by four bytes. The renderer shares the menu
palette, the sprite lists and the frame counter with the game.

The 108 game, engine and library regions cover 281,830 CODE bytes. The
[Build engine](../experiments/conventional/fulleng.c) now occupies
one continuous 116,475-byte span with 133 public entries. Its five
slope exits reach the original returns in inside and drawline256.
The verifier checks 2,200 calls to linked routines, 19 calls to 11
temporary entries and 102 compiler-local jumps across engine routines.
Isolated cases exercise the archive, cache, animated sprites, slope
heights, portal visibility, sliding collisions and line clipping.
The keyboard menu and input collector use one live binding array.
The intro control puts the end of the procedure at 0x38aa2, immediately
before the renderer's alignment and switch table.
Supplying WCC386 9.5b alongside 10.5 removes the 42 CLIB3R dependencies
without changing the trial image or its 18,770 LE records. The
joint link verifies 339,308 distinct CODE bytes, including startup,
drivers and linker alignment. Test hosts, the DOS stub and three
GRAPH font members remain. Use the full build for exact reconstruction.

WLINK selects twelve process and path members from `rtproc.lib`, three
WASM modules from `rtbase.lib`, 27 state and startup members from
`rtstate.lib`, five members from `rtlife.lib`, ten from `rtsvc.lib` and
the startup entry from `rtentry.lib`.
The [file archive](../experiments/conventional/rtfile.mak) supplies 28 more members. The [entry and exit
check](../experiments/conventional/check_runtime_life.py) follows the
three exit pointers, the DOS EXEC parameter block and the stream table.
The [services check](../experiments/conventional/check_runtime_services.py)
combines the argument and environment setup, heap growth, string and
stream formatting, floating-point fallback and error handler. Together
with the [entry object](../experiments/conventional/check_runtime_entry.py)
they bring 6,156 bytes from separate trials into the startup link.
Without WCC386 9.5b, WLINK selects only `strcat` from CLIB3R. Adding
`-Watcom95` builds this member from C and enables `option nodefaultlibs`.
Both configurations supply `__CHP` and `fchop` from source.
The separate control still needs the pinned vendor libraries.
Under 10.0a all three outputs are identical, including all 524 LE records.
With 10.5 the restored links omit eleven dependencies and reduce the
record count from 596 to 524. The two 10.5 outputs differ because the
newer vendor concatenation routine is shorter. The
[process check](../experiments/conventional/check_runtime_process.py)
verifies both maps and every initialized section of the source archive.
Both profiles use WCC386 10.5 for `rtproc`, `rtlife`, `rtfile` and `rtsvc` and
WASM 10.5 for assembly. The [state check](../experiments/conventional/check_runtime_state.py)
compares all 27 members. WCC386 10.0a and 10.5 produced identical objects
for all sixteen C units with the chosen flags. This test does not identify
the original compiler version.
The [assembly check](../experiments/conventional/check_runtime_base.py)
verifies seven public names, four XI/YI bounds, two extender references
and two DOS status calls. The state library preserves the 10.0a control
hash. With 10.5 each fresh pair agrees on the executable hash, all 524 LE
records and the eight relocated pointers in the state library.
The [file check](../experiments/conventional/check_runtime_files.py)
checks 43 distinct providers, the error translation table, three
near-heap globals and the initial descriptor mode pointer. In both
10.5 layouts the linker emits the same 33 heap growth fields amid
55 other fixups on that page. The 10.0a linker has its own field order.

### Shared startup and menu assembly

[Deer-RE's runtime work](https://github.com/fgsfds/Deer-RE/commit/b587a78bbfaf41a6d132680c7a94fad8588b2e84)
provided the WASM declarations for the byte and dword fills, the x87
initialization and truncation helpers, and the DOS carry-to-error entry.
The two x87 instruction bodies now serve flat NASM, menu NASM and startup
WASM. The complete objects match CLIB3R members 56, 338 and 35 and
MATH387R member 31. The [existing C fill wrapper](../src/runtime/fill_memory.c)
reproduces member 11's 24 CODE bytes, paragraph alignment and call to
`__STOSB`. WCC386 emits extra empty segments and a 32-bit LEDATA record.
The DOS error entry needs word alignment and the incoming carry flag.
The WASM source preserves both, with labels for the two short branches.
These five replacements remove 274 vendor CODE bytes in the startup
experiment. The stream, string and menu experiments already cover them.

### Wall counter binding

A separate 10.5 WMAKE check linked the complete scanner, wall renderer
and wall columns in that order. The three objects total 16,022 bytes.
WCC386 used `/4r /s /or /bt=dos`. WLINK used `system dos4g`, a verbose map,
`direct\trial.exe` and the same pinned startup as the direct trial.
For this link-only check the last three objects supplied an empty C main,
one long per missing external variable and 18 WASM return stubs. These
stand-ins have no runtime or source credit. Do not run the image.

Two fresh stages produced identical loose objects and 40,541-byte images.
The map places the four functions at CODE offsets `0x10`, `0x74d`,
`0x265b` and `0x3265`. The plugin verified 1,102 absolute fields and
81 relative transfers against the map and LE image. The two EXTDEF
indices for `_smostwallcnt` share one public at DATA offset `0x98`.
All 17 references resolve there, including both rollback writes.
The complete trial image has 1,153 native LE records at 1,152 sites.
One field crosses a page. No relocation editing was needed.

### Build rules and source boundaries

- Give WMAKE shared rules for WCC386 and NASM or an evidenced period
  assembler. Keep per-module flag exceptions visible. Maintain ordered
  object lists and WLINK response files in source control. Use independent
  subsystem targets where they support a real build boundary. Put every
  experimental object, archive, map, log and image under an isolated `work/`
  directory. Keep the accepted build and its caches separate.
- Prefer complete translation units with symbolic, relocatable OMF references.
  Consolidate compatible source fragments. Check ABI, register and stack
  conventions, visibility, storage duration, data layout, code generation
  and all callers after regrouping. Preserve supported original assembly.
  Replace slicing, repeated compiler passes and fragment merging as whole
  units become linkable.
- Build authorized library sources with WLIB where archive extraction
  reproduces the required selection and layout. Link objects explicitly
  where placement or visibility requires it. Keep historical libraries in
  comparison stages. Record selected members and their provenance. Replace
  every selected code provider with a verified source build before promotion.
- Test compiler and linker versions, optimization switches, module order,
  alignment, CRT startup and DOS/4G settings independently. Record the
  command, map and first difference for each controlled trial. Give WLINK
  ownership of symbol resolution, segment placement and LE fixups.

### Retire build steps incrementally

| Existing responsibility | Replacement in the conventional build |
| --- | --- |
| [restoration_build.py](../tools/restoration_build.py) stages and schedules compilation | WMAKE prerequisites, shared compile rules and per-unit options |
| [build_assembly.py](../tools/build_assembly.py) assembles registered units | Relocatable assembler modules with named segments, imports and exports |
| [build_object_images.py](../tools/build_object_images.py) combines placed code and data | Whole objects, source declarations, WLIB selection and WLINK segment layout |
| [build_fate_exe.py](../tools/build_fate_exe.py) packs the DOS stub, LE image and relocations | WLINK with the verified startup, extender, stub and link response |

Remove these responsibilities from construction as each replacement is
proved. Do not port the packer to another language, add manual relocation
tables, patch addresses or transform the linked file. Python remains useful
for optional analysis, independent verification and regression tests.

### Default build acceptance

Keep the [current exact build](EXACT-BUILD.md) as the default until **all**
of these checks pass together.

1. Repeat the documented WMAKE build from clean checkouts with empty output
   directories. Require a source producer for every instruction, including
   implicit library members, startup and the [embedded stub](BINARY-DEPENDENCIES.md#what-can-ship-in-a-final-build).
   Compare the resulting files byte for byte.
2. Stage, compile and link without Python, precompiled code, reference files,
   extracted objects, placement or relocation inventories, cached fragments
   or post-link patches. Inspect included makefiles, generated inputs and
   implicit searches.
3. Confirm WLINK resolves the symbols, places the segments and emits the LE
   relocation stream natively. Inspect maps, selected members and the output
   file before running any verifier.
4. Reintroduce the reference **only for verification**. Require the pinned
   size and SHA-256, full byte comparison, all 23,359 ordered records at
   23,350 unique sites with matching classes and targets, and the existing
   regression suite. Keep source and dependency accounting independent.

## Evidence from related projects

These are observations from build recipes. We did not establish complete
binary identity for either project or infer Fate's original flags from them.

| Evidence | Technique to test here |
| --- | --- |
| Redneck Rampage [MAKEFILE](https://github.com/NBlood/Redneck-Rampage-RE/blob/main/MAKEFILE) identifies Watcom 10.5, numbered C units and /5r /otexan DOS builds with variant flags. | Test adjacent routines together and compare public order, instruction selection and padding against the current /4r /s /or /bt=dos baseline. |
| [MAKEFILE.LNK](https://github.com/NBlood/Redneck-Rampage-RE/blob/main/MAKEFILE.LNK) and [MAKEFIL2.LNK](https://github.com/NBlood/Redneck-Rampage-RE/blob/main/MAKEFIL2.LNK) select DOS4G and maps. The latter changes object order, requests low code/data placement, supplies engine objects explicitly and changes the stack from 90k to 100k. | Vary link order independently of compilation order. Compare explicit objects with archive extraction. Neither stack size is evidence for Fate. |
| Blood [makefile](https://github.com/NBlood/Blood-RE/blob/main/blood/makefile) uses WCC386, WPP386 and TASM with separate profiles, including a /4r exception to /5r C++ compilation. It generates variant-specific response files with explicit drivers and libraries. | Generate responses from ordered source manifests. Keep per-unit exceptions and compare actual selected members in maps. |
| Blood [Helix makefile](https://github.com/NBlood/Blood-RE/blob/main/helix32/makefile) rebuilds a four-member WLIB archive and keeps two drivers separate. | Rebuild one available library subset from source, list members and check public resolution. A library named in a response file alone proves no source recovery. |

The recipes delegate linking to WLINK. They do not establish exact FIXUPP
contents, final LE encoding, segment alignment or the provenance of every
library. Inspect those outputs directly. Fate's pinned WCC386 10.5 is a
[working compiler](WATCOM-105-RECOVERY.md). The original assembler, linker,
CRT version, library member order, flags by unit and extender configuration
remain research questions. NASM 3.02 is a reconstruction tool.

## Translation unit controls

Watcom 10.5 and 10.0a with `/4r /s /or /bt=dos` both combined the three
[slope functions](BUILD-SOURCE-REFERENCES.md#slope-heights) at 0x5de70
into one exact 823-byte CODE segment. All five jumps to the two external
returns and the 33 LE operands survived.

For the five interpolation helpers at 0x344e4, compiling all five together
gave 328 bytes. At `dointerpolations_` + 0x58 both compilers replaced
the six-byte restore and return with a five-byte jump to the same sequence
in `stopinterpolation_`. That shifted `restoreinterpolations_` one byte
early. Keeping simulation separate from drawing gave exact 200-byte
and 129-byte objects, with 20 and 10 LE sites. This is a tested build
boundary. The original source file boundaries remain unknown.

## Reproduce the isolated link

Use the repository Python 3.12 environment on Windows and matching-decomp
2.5.16 or newer. Supply the DOS BINW WLINK.EXE from Watcom 10.5 with SHA-256
`a0f1162b3e68a80bdee2cf6d10db9b33235fb1f074146e3d0a08f928f4a1685c`.
The linker is external. Do not use the BINNT version. The tested Windows
10.5 candidate exited with access violation 0xC0000005 before producing a map.

Resolve [the installed plugin](RESTORATION-WORKFLOW.md#matching-decomp) for `$rekit`.

```powershell
python experiments/probe_wlink.py C:\WATCOM\BINW\WLINK.EXE $rekit
```

The [probe](../experiments/probe_wlink.py) stages pinned tools and
[krand.c](../src/engine/krand.c), compiles with the project defaults, and
assembles six symbolic controls using NASM -f obj. It writes a
fresh set of response files, links in one hidden DOSBox session and
waits for exit. Inspect the printed directory for OMF, responses, logs,
maps, LE files and extracted JSON. No Fate executable, layout inventory
or manually specified relocation participates in any link.

These are link-only controls using format os2 le, no default libraries
and krand_ as entry. Warning 1014 is expected because there is no stack
segment. Never execute the probe images.

| Measurement | Base | Preceding four-byte datum | Fate reference |
| --- | --- | --- | --- |
| Code object base | 0x10000 | 0x10000 | 0x10000 |
| Data object base | 0x20000 | 0x20000 | 0x80000 |
| Seed offset in data | 0 | 4 | 0x287e78 |
| Operand offsets in krand_ | 2, 12 | 2, 12 | 2, 12 |
| LE header offset | 128 | 128 | 10,832 |
| Pages | 2 | 2 | 128 |

The compiler emitted two 32-bit OMF location-9 references to _randomseed
in 20 bytes of _TEXT. WLINK resolved both to object 2 and generated type-7
LE records. Both followed the symbol when its DGROUP offset changed.
The base image uses two-byte target offsets. Fate's seed requires four.
The instruction bytes outside the two operands match. This is evidence
for automatic fixups in one function. It leaves the DOS stub, startup,
archive selection and full relocation order unresolved.

## Width, page and segment controls

All six cases use the same compiler object. The verifier reads its two
fixups, predicts page membership and checks ordered LE records, source
objects, target objects, offsets, flags and target widths.

| Control | Change and observed result |
| --- | --- |
| narrow | A preceding 65,532-byte array gives a two-byte target with flags 0. |
| wide | Increasing that array to 65,536 bytes gives a four-byte target with flags 0x10. |
| cross | Put 4,092 bytes of test code before krand_. Its first operand starts at 4,094. WLINK emits offsets 4,094 and -2 on consecutive pages, then 8 on the second page for the next operand. |
| reverse | Keep the same link order as cross but declare _DATA before _TEXT in the first object. Data becomes object 1 and code becomes object 2. The same three records move one page later. |

The padding exists only in these controlled inputs. Keep it out of the
production sources. The reverse control shows why segment declaration order
inside the first object matters even with an unchanged response file order.

For independent verification after linking, run
`python $rekit le-summary work/trial/FATE.EXE` with the actual build path.
The reference has 23,359 records and 23,350 unique object-relative sites.
Nine operands cross a page boundary. Of the target offsets, 2,058 use two
bytes and 21,301 use four. Page consistency does not establish ordering
or full file identity. Keep the raw image and relocation comparisons.

## Archive selection and reference frames

Add `--librarian C:\WATCOM\BINW\WLIB.EXE` to the command above for five
more links. Use the DOS Watcom 10.5 librarian with SHA-256
`2e8a9e945d8c739dfbf851c056fa5db985629ede05908d6ce36930c49afab3a8`.
The probe builds two archives from identical objects, checks their member
hashes and physical order, then checks the maps and ordered LE records.
With these two `-+` commands in a new library, physical order was the
reverse of command order. The names in the archive come from THEADR.

| Control | Observed object 1 source offsets and object 2 target offsets |
| --- | --- |
| eager | Naming both data objects explicitly keeps the unused word at offset 0. Seed references at 2 and 12 target offset 4. |
| lazy | Only the seed member is selected. Sites 2 and 12 target offset 0. |
| both, bothrev | The seed is selected first for either physical member order. Sites 2 and 12 target 0, then site 21 targets 4. |
| refrev | Swapping the requesting objects selects the extra member first. Site 1 targets 0. Sites 8 and 18 target 4. |

Check the OMF frame as well as the external symbol. With a plain NASM
`[_extra]` reference, the frame was `_TEXT`. WLINK placed the symbol in
object 2 but emitted an LE reference to object 1 at the same offset. Using
`[_extra wrt FLAT]` with an explicit FLAT group gives the same frame as
WCC386 and the correct object. The controls exercise these two symbols
only. Verify selection again for real archives, including any transitive
references.

## DOS/4G controls with Watcom 10.0a

Use [probe_legacy.py](../experiments/probe_legacy.py) with a locally
authorized toolchain and matching-decomp 2.5.16 or newer. The
[distribution collection](https://archive.org/details/watcom-c-cpp-compilers-collection)
provided the Watcom 10.0 GA media used in the local recovery. Its ZIP
SHA-256 is `8e5869e78cda5c42b1fd5aa0675abe52ed03217b4f835bfe4a9dc133d26158aa`.
The A update archive c_a.zip has recorded SHA-256
`9db9ce47d00f49a981b38239b75b3d10fe30a0fbce67be092c84dd5f0bfd3ab3`.
The tested DOS subset includes the update to CLIB3R.LIB applied with
WLIB and PTCH787.A. The script checks each actual input, including the
linker initialization and system files. The compiler identifies as
10.0a and the DOS linker as 10.0. Keep all external inputs out of Git.

Resolve [the installed plugin](RESTORATION-WORKFLOW.md#matching-decomp) for `$rekit`.

```powershell
python experiments/probe_legacy.py C:\WATCOM100A $rekit --reference work/reference.exe
```

Omit the optional reference to repeat the self-checks without a game image.
Both links finish in a fresh private directory before the script reads
any comparison file. The stage contains the source copies, generated
responses, objects, maps and logs. Never execute the control images.

| Control | Verified result |
| --- | --- |
| trial | 15,454 bytes, 19 LE records, nine selected members. Explicit calls pull in rand, strlen and the math library's fchop. The map also contains six transitive members, including chk8087 and ini87386. |
| client | 56,733 bytes, 1,266 LE records and 68 selected members. A small C client requests mode setting, text output and random numbers. The original system dos4g directive selects the startup, CRT, graphics helpers and all three font members. |

Both links compile [krand](../src/engine/krand.c) using /4r /s /or /bt=dos
and assemble [prevlineasm1](../src/engine/pvcol1.asm) and
[vlineasm1](../src/engine/vcol1.asm) as NASM OMF. The first routine's
conditional jump names the second through a self-relative external fixup.
The 22-byte routine, ten bytes of register-exchange alignment and 39-byte
second routine match the contiguous 71 bytes at 0x74320. The existing flat
build uses the same instruction sources and supplies its padding separately.

The two absolute seed references appear at offsets 12 then 2 under 10.0,
the same order as Fate. The 10.5 probe produces 2 then 12. The 10.0
WLINK rejects OPTION START on this LE format. The first test uses a NASM
entry and the second relies on ordinary runtime startup. Use the linker
map to check for extra symbols even with explicit library inputs.

Each control checks its whole-file digest, prepared vendor stub, selected
members, public offsets, mapped references and LE consistency. The optional
comparison checks eight complete CODE segments per control against Fate,
including startup and two graphics members for the client. The tested
CLIB3R.LIB startup member cstrt386 has a 727-byte _TEXT and 34 bindings
at the original entry 0x5ff08. The tested GA and 10.5 members fail this
complete segment comparison. Select _TEXT explicitly since the startup
object also contains BEGTEXT. The startup trial verifies the 16-byte
BEGTEXT segment separately. Both kits reproduce it at the start of CODE.
The [runtime comparison](../experiments/conventional/check_runtime_text.py)
confirms 12,821 bytes from 65 complete 10.0a CRT text segments across the
demo and vendor-only startup control. The 10.5 control confirms 3,315 bytes in 26 segments.
For the 63 older members with full public map evidence, 62 change rank
between images. The original runtime order remains open.

The matching 10.0a startup body is stronger evidence for the library version.
It leaves the compiler for each Fate unit, complete runtime configuration,
original object order and full link unresolved. In particular the client
object flags include 0x40, absent from Fate, and the data base differs.

### Entry object and LE record order

The [menu trial](../experiments/conventional/README.md#source-built-dos-entry)
replaces the entire startup module with source. The 10.0a object has
three `_TEXT` LEDATA blocks of 120, 371 and 236 bytes. They contain one,
18 and 12 absolute fields respectively, plus three relative calls in
the last block. Both WLINK 10.0 and the demo reverse absolute fields
within each block. In the demo they span pages 79 and 80, split 8 and 23.
WLINK 10.5 preserves input order.

A NASM 3.02 control with the same initialized bytes and all 34 OMF
bindings emitted a single 727-byte block. WLINK 10.0 moved all 31
absolute records within page 4 of the menu image. Only 196 bytes
changed, confined to the fixup records. WLINK 10.5 reproduced its old
image even with a single block. Comparing resolved sites alone misses
this distinction.

WASM 10.5 emits the original record boundaries from the banner, alignment,
startup instructions and explicit ES prefix. Both links now reproduce
their respective vendor controls including LE order. These observations
are specific to this member. Other members and the complete runtime
order still require independent evidence.

### Zero fill between CODE contributions

The exact build still supplies 30 zero bytes at 15 boundaries. WLINK 10.0
and 10.5 reproduced all 15 gap lengths in isolated links. These results
constrain the link order. They do not identify the original order uniquely
or transfer any bytes to compiler output.

The [combined startup trial](../experiments/conventional/README.md#from-sprite-placement-through-the-rasterizer)
now reproduces all 30 zeros in one unpatched WLINK 10.0 image. The
293 nonempty contributions from sprite placement to the end of the
rasterizer move together by 0x11fa0. The verifier compares each gap
in both images and reads the following segment's alignment from OMF.
Two empty segments matter. The empty seg386 precedes argcv386 and
sprintf, and the empty environ precedes find386. Both advance the
cursor by one. The compiler coverage check independently identifies
these same 15 gaps as the only uncovered CODE bytes.

Keep the connection history directly after the network archive in the
link response. Moving the startup test host ahead of that reservation
breaks the shared pointer at the end of the cache. Place the video
and stream tables before crwd386 or the handler pointer moves ahead
of 23 earlier fields on the same DATA page.

Place the heap state ahead of the video table and strtok ahead of iob.
The file creation mask belongs between dosret and iomode. Extract the
three unchanged GRAPH fonts and link them in standard, 8x8 and Hercules
order. This keeps the graphics data and startup tables together through
the last YI pointer. The loader clears its high byte on the final page.
Both builds retain the two continuous DATA ranges and the order of all
801 relocation sites.

The first column gives the loaded address immediately after the preceding
contribution. The third gives the alignment of a following OMF segment in
bytes. For each gap, check the first address divisible by that alignment.

| Start | Zeros | Alignment | Following contribution |
| --- | ---: | ---: | --- |
| 0x40b81 | 1 | 2 | [Witchaven WHASM](ADDITIONAL-BUILD-SOURCES.md#tekwar-and-witchaven) |
| 0x5ff05 | 3 | 4 | `cstrt386` |
| 0x601df | 1 | 2 | Empty `seg386` before `argcv386` and `sprintf` |
| 0x60321 | 1 | 2 | `386inite` from EMU387 |
| 0x62ddc | 4 | 16 | `__stos` |
| 0x6439b | 1 | 2 | `dosinite` |
| 0x64cfb | 1 | 4 | `sostimer` |
| 0x6700f | 1 | 2 | `stk386` |
| 0x67571 | 1 | 2 | Empty `environ` before `find386` |
| 0x67a41 | 3 | 4 | [Extended zero](../src/runtime/fpu_extended_constants.c) |
| 0x6ad8d | 1 | 2 | `ini87386` |
| 0x6bdb7 | 1 | 4 | `mixmix` |
| 0x6dcfa | 2 | 4 | `mixxfer` |
| 0x6e78d | 1 | 2 | `error386` |
| 0x73fe8 | 8 | 16 | Build `A.OBJ` |

The [paired front-end link](../experiments/conventional/README.md#graphics-and-raster-alignment)
reproduces the last gap with both real neighbors. TASM 3.1 emits the
[renderer](../src/engine/raster.asm) as paragraph-aligned `RASTER_TEXT`.
The [storage host](../experiments/conventional/rasdata.asm) opens an empty
byte-aligned `graph_text` before archive selection. Its 15 storage
definitions occupy 13,096 uninitialized bytes in a separate DGROUP
segment. Raising the alignment of the shared `_TEXT` or appending these
reservations to `_BSS` would disturb earlier contributions.

WLINK 10.0 ends `graph_text` at CODE offset `0xc618` and starts the raster
at `0xc620`. The 798 bytes from FDFS386 through DUMMYR and all eight
zeros agree with the demo. No filler is assembled. The paired link
retains all 2,189 front-end LE records in order. Three startup fields
follow the new end of BSS and the extra CODE page advances the DATA
page numbers by one. The 367 new raster fields include 277 references
back into writable instructions. Both clean builds with each scroll
compiler produced the [same image](../experiments/conventional/check_front_tail.py).
This is subsystem evidence. The exact build still supplies the gap.

In the placement controls, byte-aligned marker objects bracket the tested
contribution. End the first marker at the same offset modulo 16 as the
demo, then repeat with its end advanced past the gap. Check the public
addresses, segment lengths and actual LE bytes. The second placement
requires no fill. Both [SOS archives](BINARY-DEPENDENCIES.md)
give the same three results. The extended zero is a placement control
only. The other 90 bytes of its compiler object belong at 0x69f96.

The [startup object](../experiments/conventional/cstrt386.asm) ends at an
odd address. Both `sprintf` members permit byte alignment. Linking
[seg386](../experiments/conventional/seg386.asm) between startup and
[the formatter](../src/runtime/format_sprintf.c) adds the missing byte.
Its empty word-aligned `_TEXT` advances the next address. Moving the same
object before startup or after the formatter removes that byte. Both
toolchains reproduced these three cases from source. Six other empty
word-aligned CLIB3R segments also fit. A complete archive extraction and
map must establish which member actually contributed the alignment.

### Projectile compiler control

With the [scripts trial](../experiments/conventional/README.md#linked-level-scripts)
staged, compile its `prjhit.c` with each WCC386 using
`/3r /s /or /bt=dos /dFATE_DOS_SHORT_NAMES` and separate object paths.
Compare the two public offsets and the fixups relative to each function
before linking.

| WCC386 | `apply_projectile_hit_` | `update_projectiles_` |
| --- | ---: | ---: |
| 10.5 | 290 bytes, matches | 651 bytes at offset 290 |
| 10.0a | 301 bytes | 651 bytes at offset 301 |

10.0a widens the hit routine's tag comparisons. The following update
has identical bytes and all 50 fixups agree after subtracting each
start offset. A change in object size alone would obscure that match.
This result selects 10.5 for this source and flag set. It does not
identify the compiler used to build every original module.

The plugin can repeat this analysis on the existing build directories.
With matching-decomp 2.5.227 or newer run
`python $rekit omf-screen $control $candidate --each-public`.
The two compiler controls agreed on 90 of 91 named CODE ranges. Only
`update_projectiles_` moved while keeping its bytes and ordered fixups.
The 100-byte switch table before the dispatcher remains covered by the
whole-object comparison. This earlier comparison used 21 inputs, including
two DATA-only objects, before the scripts trial added patrols and movement.

### Runtime members in the board link

The [scripts trial](../experiments/conventional/README.md#linked-level-scripts)
holds the 20,014 game bytes and their symbolic references constant across
kits. The two WLINK maps select the same 58 runtime member names in the
same order. The [post-link check](../experiments/conventional/check_scripts.py)
compares three complete CLIB3R text segments in each image with the demo.

| Member | 10.0a bytes / absolute fields | 10.5 bytes / absolute fields | Demo result |
| --- | ---: | ---: | --- |
| `strcat` | 55 / 0 | 51 / 0 | Only 10.0a matches at `0x60223` |
| `seterrno` | 59 / 1 | 52 / 0 | Both match at `0x64689` for their own lengths |
| `nfree` | 94 / 6 | 130 / 8 | Only 10.0a matches at `0x6170a` |

The shorter `seterrno` ends before an indirect call and return present in
both the demo and 10.0a. Those seven bytes account for one absolute field.
The 10.5 `nfree` adds two fields. Together they explain the increase from
1,581 to 1,582 unique LE sites. The examples overlap the startup comparison
above and provide no additional source credit. They distinguish the runtime
libraries even where both compilers produce identical game code.

### String library controls

The [string trial](../experiments/conventional/README.md#linked-strings-and-memory)
uses WCC386 and WASM 10.5 with no C library. Both linkers accept the
entry point from the OMF MODEND record emitted by `end strstart`. WLINK
10.0 rejected the `option start` spelling tested with 10.5.

All 21 linked CODE modules match the 10.0a CLIB3R member layouts,
instructions and fixups after accounting for same-address aliases.
Eleven also match 10.5. Seven source objects reproduce the complete
10.5 member byte for byte, including the OMF records. These are
`strcpy`, `strlen`, `strtok`, `_fmemmove`, `strncpy`, `strncmp` and
the delimiter bitmap builder. Both libraries contain the same 257-byte
character table. The [post-link comparison](../experiments/conventional/check_strings.py)
reads each archive by physical ordinal.

Changing `/ot` changes alignment without changing the instructions in
these three objects. With `/or`, both near and far `memcpy` use byte
alignment, while `memset` needs `/or /ot` for paragraph alignment.
The original `__STOSB` and `__STOSD` share one paragraph-aligned object.
The stream link now uses this same source and selects one fewer CLIB3R
member. Both linkers place every stream relocation within a single page.

## Palette link and DOS prefix

The [conventional palette build](../experiments/conventional/README.md#linked-palette-and-input)
repeats the vendor stub result with ordinary WMAKE, WLIB and WLINK.
WLINK 10.0 binds the supplied 10,822-byte `WSTUB.EXE`. The resulting
10,830-byte MZ image, six MZ relocations and two padding bytes match
Fate up to its LE header at 10,832. The 10.5 control starts LE at 11,392.
The released executable enters only the optional verification step.

The four source members cover 1,936 CODE bytes with 127 OMF fields.
Both profiles resolve them without a patch. The 10.0a DOS library's
727-byte startup and 76-byte `memmove` match at `0x5ff08` and `0x62d49`.
The 10.5 library has a different startup and a 77-byte `memmove`.
Both libraries match the 163-byte `__stos` at `0x62de0`. The older
runtime is the stronger candidate for this group. These are vendor
members and contribute no recovered source. The matching DOS prefix
does not establish the full game's LE layout or entry configuration.

## Startup actor arrays under ordinary WLINK

[probe_startup.py](../experiments/probe_startup.py) compiles the production
[initializer](../src/fate/initialize_board_actors.c) with the same pinned
10.0a kit. [startup_host.c](../experiments/startup_host.c) supplies two
test modules with typed arrays. Each reads only the other module's storage.
Use matching-decomp 2.5.145 or newer for the peer companion check.

```powershell
python experiments/probe_startup.py C:\WATCOM100A $rekit --reference work/reference.exe
```

The first DOS/4G link orders the initializer, record arrays and scalar
arrays. The second reverses them. The initializer moves from 0x10010 to
0x10079. WLINK moves 1,658 operands by +5,012 and 921 by -27,056. All
2,579 retain their external symbol, addend and position within the unit.
The 13 public arrays occupy 32,064 bytes of virtual BSS. Both maps agree
with the addresses inferred independently from the consuming objects.
No test executables are run.

Only after both checks does the optional comparison locate the same
32,303-byte function at 0x1e91a in Fate. All 21,987 literal bytes and the
2,579 reference sites agree. The array bases have 11 distinct differences
from the first test link. Reproducing the complete game layout still needs
the surrounding declarations, module boundaries and link order. These
test providers supply no bytes to the exact build.

## Direct object linking

The [Build object experiment](BINARY-DEPENDENCIES.md#direct-use-of-build-objects)
uses the same DOS/4G stage and the unmodified CACHE1D, MULTI, ENGINE and A
objects. It resolves the game's timer callback, includes real library
selection and checks companion data, BSS and symbols separately. This
establishes that the engine inputs can be linked directly. Existing source
work remains available in the exact production build.

The [input control](BINARY-DEPENDENCIES.md#input-and-packet-control)
links all five timer, input and packet functions as whole C objects.
The control and the demo agree on 5,550 game CODE bytes and eight DATA
bytes. Two named operands distinguish the mouse defaults from an identical
pair of floats. The experiment uses no game-derived binary objects.

The [patrol control](BINARY-DEPENDENCIES.md#actor-patrol-and-movement-control)
uses WLINK to resolve the dispatcher, all seven patrols and their common
movement routine. Ten whole game objects match 13,594 CODE bytes. The
linked actor state matches 2,431 DATA bytes and shares its fields with
the patrol code. Four additional behavior objects still differ.

The [scripts trial](../experiments/conventional/README.md#linked-level-scripts)
now links the seven patrols with the bundled compiler as well. Both kits
produce identical symbolic objects for this group. The dispatcher reaches
each patrol once. Its 11 common-update calls now resolve to the next
object, starting at demo address `0x14897`. The dispatcher and update
share the same tile and health array. Both compile with `/4r /s /bt=dos`.
The seven patrols use the same movement and angle functions.
WLINK places 11,600 consecutive bytes with 719 LE sites for patrols and
movement. The source-built `abs` adds seven distinct bytes. The matching
`labs` body comes from the runtime in this trial and receives no credit.

The [pickup and archive control](BINARY-DEPENDENCIES.md#pickup-and-text-archive-control)
now verifies 13 whole objects against both the linker's map and the pinned
game in separate passes. Nine game objects contribute 5,226 bytes and
414 OMF fixups. Inspect the map's object and library providers separately
from target-image candidate matches. Link-only state remains outside the
production build.

The [board entry control](BINARY-DEPENDENCIES.md#board-entry-control)
links the destination loader to player initialization and the startup
loader to the visibility pass. WLINK places the seven-way palette table
and 2,754 bytes of shared uninitialized storage. The timer and both
loaders use the same buffers as the demo. Thirteen complete game
objects match 6,763 demo bytes. The two loader objects still differ.

The [sequence and diagnostic control](BINARY-DEPENDENCIES.md#sequence-and-diagnostic-control)
links 22 game CODE objects and two DATA objects with the four unmodified
Build objects. Sixteen game CODE segments match 25,292 original bytes and
the two DATA segments match 1,460. The comparison records Watcom 10.0a's
extra sprite flag reference in the starter and excludes all six differing
CODE segments from these totals.

The [sprite blast control](BINARY-DEPENDENCIES.md#sprite-blast-and-x87-control)
replaces a host callback with the matching 532-byte C routine. Its four
float operands resolve to a restored constant block. All three x87
conversions resolve to the same 29-byte Watcom library member in the
trial and the game.

## PCM dispatch placement

The [PCM trial](../experiments/conventional/README.md#linked-pcm-mixer)
demonstrates why the segment name alone cannot prove placement. With a
separate `#pragma data_seg("_TEXT", "CODE")` table, WCC386 emitted an
empty default segment and a second `_TEXT` in DGROUP. WLINK combined the
latter with the actual instructions in LE object 2. The map exposed the
problem even though the link was reproducible and had 692 fixups.

With constant function-pointer arrays in the mixer modules, WCC386 places
each table first in the same ungrouped `_TEXT` as its functions. Use
`/3r /s /bt=dos` for input and `/4r /s /bt=dos` for output. The map now
places both complete members in LE object 1, with 480 references to state
in object 2. The same 640 symbolic fields match the demo at `0x6bdb9` and
`0x6dcfd`. The two builds use different addresses for the mixer globals.

With the same host, WLINK 10.5 selected the original input and output
members from either pinned SOSW1CR.LIB. Both archives produced the same
29,277-byte executable twice. Its SHA-256 was
`6604948ce1c04f6a4a5ad94e02a2a24bb8f3344e3ad34ca635bdc96bdb32448c`.
At offsets 0x2c and 0x1f70 the two members each begin with a one-byte
RET. Each also ends with RET. WLINK inserted two zeros between the
members for four-byte alignment, reproducing the four-byte gap between
the two source ranges. Both C objects match inside that link at 0x1002d
and 0x11f71 with all 640 fields intact. The source-only image still uses
consecutive objects. The chart counts the same 10,408 source bytes once.

## HMI driver and timer modules

The [HMI link](../experiments/conventional/README.md#linked-hmi-drivers-and-timers)
uses 11 C objects with the module boundaries of the SOS40 register
library. In a separate compiler comparison with identical flags, WCC386
10.0a reproduced the 10.5 driver control, resident locks, workspace,
interface and error objects. It also reproduced the IRQ mask helper and
both data objects, including the 562-byte message pool. The other six
CODE sizes changed.

| Object | WCC386 10.5 | WCC386 10.0a |
| --- | ---: | ---: |
| `timercb` | 1,858 | 1,906 |
| `drvinit` | 2,415 | 2,445 |
| `audstart` | 650 | 662 |
| `audctrl` | 1,646 | 1,706 |
| `hmiimage` | 722 | 727 |
| `hmindet` | 3,193 | 3,245 |

Keep WCC386 10.5 for both links. Compile the resident-range markers
with optimization disabled. With `/or`, identical returns merged and the
map lost distinct callback destinations. The checks compare all external
providers, the order of the five driver callbacks and every message
pointer in the demo and both DOS/4G images.

## Board actors and object sequences

The [defaults trial](../experiments/conventional/README.md#linked-board-and-sequence-initializers)
places 54,755 game bytes in eight archive members. The object sequence
initializer, crushers, sprite flattening and view kick retain their
21,880-byte adjacency from the demo. Animation stepping and goal lookup
also stay together. WLINK connects these routines to the real interpolation
and status objects, already counted in earlier trials. This adds 4,338
distinct CODE bytes and 184 sites to the conventional build.

The two compiler versions agree on all ten game objects, including
ordered fixups. Each DOS runtime yields a repeatable image. The harness
keeps three callbacks distinct so the checker can verify every external
provider against the demo. The final data order and the remaining error,
audio and sequence providers still need full integration.

## Board updates and hit dispatch

WCC386 10.5 with `/4r /ms /r /s /or /bt=dos /fpc /zl /zld /zp1` and
the corresponding `/nm` name reproduces five 10.0a DOS CLIB3R members.
The only observed OMF difference is the grouping of the name list.
Watcom 10.5 combines two adjacent LNAMES records, saving four bytes per
object. Public and private names, initialized segments and FIXUPP records
agree. The [runtime check](../experiments/conventional/check_runtime_io.py)
compares the compiled objects to the archive and both linked images.

With WLINK 10.0 and the 10.0a runtime, substituting these five objects
preserves the entire previous board trial. Against the 10.5 control,
`d_getvec` grows from 50 to 52 bytes, `d_setvec` shrinks from 45 to 43
and `fprtf` grows from 144 to 150. The six extra bytes fit in the gap
before `set386` at `0x16420`. LE record changes stay on zero-based
pages 22 and 25. The 10.5 linker moves 23 source sites and changes the
targets at three more. Both images keep their respective file sizes.

The [updates trial](../experiments/conventional/README.md#linked-board-updates)
preserves the 8,098 consecutive bytes from inventory refresh through hit
dispatch. Both compilers emit the same five complete WLIB members with
the same ordered fixups. WCC386 10.0a rejected the newer packing stack
syntax in the [dispatcher](../src/fate/dispatch_hit_event.c). A local
pack setting and reset work with both versions. The compile-time stride
checks cover the 40-byte sector and 44-byte sprite views.

WLINK resolves tag dispatch to the restored hit handler, the two crusher
callbacks to the crusher module and the neighbor test to the restored
portal search. Six CODE and 58 DATA aliases bind alternate spellings
at link time. The linker connects 210 operands to initialized animation
storage, actor defaults, slot strings and interaction state. The original DOS stub
matches the first 10,832 bytes of the 10.0a image. The trial still needs
real providers for the harness callbacks, final storage and CRT order.

The [input object](../src/fate/game_input.c) follows both animation objects.
Compiling all eight functions together with the normal flags added two
bytes. Linking the three intact objects in sequence preserves all 1,469
bytes, including 131 absolute references and 11 calls. Both WLINK builds
emit the IRQ1 handler pointer, resolve two DOS vector services and bind
the weapon and leader checks to the same packed input record. The extra
runtime members increase the CONST segment by 36 bytes. Both kits place
the five initialized game objects at DATA offsets `0x58`, `0x68`, `0x49c`,
`0xe1c` and `0xe5c`. These offsets are post-link observations.

The [sprite templates and interaction state](../src/fate/interaction_sprite_templates.c)
link unchanged in the startup and board trials. The two configuration
aliases in the board trial now point to the C definitions of the button
latch and map mode. The startup trial resolves the icon and type lookups to
the same array as sprite creation, using OMF addends of 9 and 29. The
compiler emits all four shared returns within the 2,836-byte
[configuration object](../src/fate/configuration.c). The exact build
requires those 20 functions to stay contiguous and leaves the jumps intact.

Both [slot procedures](../src/fate/save_game.c) follow the input object
without padding. Their 507 absolute operands and 486 relative calls include
the real crusher transfers, both board entry calls and the eight string
labels. The paired compiler and linker trials resolve the same 447 external
names to the same 388 groups of providers as the demo. WLINK emits the
relocations directly. The extra [storage](../experiments/conventional/svhost.c)
keeps unresolved fields separate until their owning modules can supply them.

One [sprite-list object](../src/engine/spritelists.c) now owns initialization,
insertion, deletion and changes. Both compilers produce all nine functions
in the original 1,152 bytes with 72 absolute and 17 relative OMF fields.
The standalone object declares nine jumps to the shared register restore.
That removes four manual jump redirects and the duplicate insertion code
from the previous deletion object. The board trial links a small stand-in
for the restore. The complete renderer generates the shared tail itself.

## Movement and collision queries

The [collision trial](../experiments/conventional/README.md#linked-movement-and-collision-queries)
links 22 engine functions from two source-built libraries. Watcom 10.0a
compiled the movement group and the complete hitscan unit, including
both intersection helpers. WLINK selected all ten collision members.
Visibility, sliding, line building, wall pushing, height queries and
hitscan all resolve their sector queue references to the same array.

The two libraries supply 19,366 bytes. The slope module already appears
in the baseline, leaving 18,543 distinct bytes and 324 sites in this
part of the report. Five modules also appear in the renderer and count
once. Visibility and mirror preparation increase total coverage by
1,194 bytes and 45 sites. Three temporary exits, a tile-loading callback
and storage remain in the trial host. The full link still needs the
corresponding providers and the demo's intervening procedures.

## Board route initializers

The 25 [board initializers](../src/fate/sprite_path_initializers.c) form
a contiguous 13,259-byte group. A single 10.5 compilation with
`/4r /s /bt=dos` shared common tails and shrank the group to 12,812 bytes.
Adding `/ot` preserved each function body but inserted 124 bytes of
alignment instructions. With `/zm`, WCC386 emitted a separate nonempty
CODE segment for each board. The first trial put board 25 first.
Reversing the C definitions gave WLINK the desired order from 1 to 25.
The exact build still selects each board separately for comparison.

The [paths trial](../experiments/conventional/README.md#linked-board-paths)
places the group at `0x1006d` instead of the demo's `0x19fbf`. All 839
absolute references resolve to the navigation data or the writable sector
array. Repeated literal sequences alone admit 161 possible placements
in the trial. The WLINK map confirms exactly one per board. Verification
against the demo checks the named function addresses and both data bases.
The caller, runtime, workspace and 56,008 initialized data bytes receive
no CODE credit. This trial establishes the layout of this group with
Watcom 10.5. The original build's compiler switches remain unknown.

## Linking wall projection to the slope renderer

The [geometry trial](../experiments/conventional/README.md#linked-wall-and-slope-geometry)
places `cmpmir`, `sectwall`, `slphgt`, `align`, `wallproj` and `grouscan` consecutively
from `0x10042` to `0x125fb` (exclusive). The demo run starts at `0x5d91e`
and ends at `0x5fed7`. The same 9,657 bytes include 524 absolute fields
and 21 relative transfers. WLINK selects both utility members from
`geometry.lib`. Five explicit aliases bind the projection names for the
camera and view vector to the renderer globals. Each name resolves to
one map provider with the same inferred base as its peer.

Switching the DOS compiler, linker, stub and C library from 10.5 to
10.0a preserved all eleven input objects. WMAKE, WLIB and WASM remained
at 10.5. Each image has 579 native LE records at 579 sites. The 10.0a
prefix matches the demo up to the LE header. The full executable still
needs real shared exits, callers and data providers. This trial adds
5,539 distinct CODE bytes and 242 demo relocation sites after removing
overlap with the earlier slope and interpolation links.

The four mirror exits reach the shared epilogue in `transcol` at
`0x4abbb` in the demo. The isolated link uses a ten-byte WASM stand-in.
The verifier checks all four destinations and both timer calls against
the respective providers in each image. Neither stand-in earns coverage.

## Shared returns in the room and sprite renderer

The [renderer trial](../experiments/conventional/README.md#linked-room-and-sprite-renderer)
compiles the room, wall and sprite passes together with their shared
return sequences. WCC386 emits the two DPMI routines through
`nextsectorneighborz` as a single run of 54,569 bytes with 3,342 LE
pointer sites. The demo spans `0x4380a..0x50d33` (exclusive end).
A second run from `completemirror`
through the palette lookup spans 9,703 bytes at `0x5d91e..0x5ff05`.
The 10.0a compiler now emits the mirror branches without the separate
geometry trial's temporary exit.

The position of the shared cleanup depends on later functions as well
as the save set. Omitting `setbrightness` changes the cleanup shared
with `ceilspritescan` at offset 211. Without `completemirror` the return
at `transmaskvline` offset 403 changes. Include both and use ordinary
C returns. The separate controls preserve their explicit external exits.
Compiling `clippoly` ahead of `fillpolygon` adds one more jump into
`ceilspritescan` at offset 214. This recovers the five-byte tail without
the explicit shared-return declaration used by the placement build.
The verifier follows all 71 jumps between groups in both layouts.
The two text routines occupy 1,209 consecutive bytes from `0x55e2c`.
Both return through `wallscan`+3076 along with `makepalookup` and the map
reader and writer. With the list functions in this unit, the reader
can use their normal register conventions. Forcing the external
control's clobber list added a save of GS. The view angle loop, square
root table and five sprite-list operations share `transmaskvline`+407.
Page display jumps to `transmaskvline` at offset 406. The six-entry
switch table precedes `nextpage`. Its six absolute entries and the
dispatch field address the render unit's CODE segment. The two eight-entry
tables before `setgamemode` and `clearallviews` use the same mechanism.
Watcom emits a two-byte alignment instruction after `clearview`. Treating
the table bytes as instructions interrupted the scan of three preceding
functions. Checking local offsets against each indexed jump and its case
boundaries lets the verifier decode all three functions.

The palette and stereo functions form a continuous run from `0x593b4`
to `0x59d2c`, including `setbrightness`. For the 10.0a compiler, use
the original byte-fill helper for the two palette tables. Preserve
default argument promotions when dividing by the short shade count.
The world sprite pass declares a long divisor, which changes the
register allocation if that prototype reaches the tint loop. In the
same unit, declaring the clock volatile from its first use in `drawrooms`
preserves both clock comparisons in `nextpage`.

This C group adds 66,654 bytes and 3,894 demo LE sites. Earlier trials
already cover 4,330 of the 70,984 bytes. The renderer now supplies the
first link of `krecip` in the table order. Its 60 bytes and five sites
are excluded from the later save and load trial's incremental count.
The [scope check](../experiments/conventional/check_scope.py) counts
each byte and relocation site once.
Separate objects add the rotation queue, drawing loop, four-corner
sprite clipper and overhead map. These contribute 14,135 bytes and 612 sites.
The map calls the same linked polygon clipper and filler for floors and
sprites. WLINK resolves `setactivepage_` to the VESA page selector.
The [TASM rasterizer](../src/engine/raster.asm) adds another 5,055
bytes and 367 sites. The verifier checks the three library members, the
other engine modules and all aliases even where coverage overlaps. The
renderer uses the cache module from the network trial for allocation,
aging and archive I/O. Both trials count its bytes once. The host still
supplies the timer callback and storage. Do not run the trial executable.

### Relocating the self-modifying rasterizer

The assembler must preserve paragraph alignment and use 32-bit flat
addresses for both code operands and data imports. Turbo Assembler 3.1
defaults to dword alignment with `.model flat`. Declare the paragraph
segment first, then use `.data` for externals and `.code` for instructions.
Declaring the imports inside `_TEXT` instead produced a link with invalid
data targets. The linker's exit status alone did not catch it.

The [original-object comparison](../experiments/conventional/check_raster.py)
checks the instructions and alignment against `A.OBJ`. The period object
stores the targets of 32 local branches in FIXUPP records. TASM resolves
them at assembly time. All remaining fields keep their individual targets
and addends. Forward references can change the order of FIXUPP records,
so the comparison rejects overlapping fields and pairs them by site.
This proves the linked code, without identifying the original assembler.
The default exact build still uses the existing C and NASM providers.

## Presentation and video settings

The [front-end trial](../experiments/conventional/README.md#linked-presentation-sound-and-settings)
first diverged at `0x3694a`. The end of the palette unit and the start of
the video settings loader are eight bytes apart in the demo. A word-aligned
record holds mode zero and the 320 by 200 dimensions. Both WCC386 versions
place the plain `const` definition in the first `_TEXT` segment, before the
load and save routines. The three publics have offsets 0, 8 and 204 in the
376-byte object. Explicit `#pragma data_seg("_TEXT", "CODE")` instead gave
the record a separate segment with DWORD alignment in both probes.

The first eleven members of `front.lib` now link in demo order. Four more
members extend the range through video setup, CD control and two weapon
routines. Both kits reproduce the same spacing across all 15 members.
WLINK generates the cross-page fixup pair and resolves the video tables.
Pulling in the real GRAPH text services also fixes the library selection
order for this trial. The 10.0a kit needs its own `LIB386/DOS/GRAPH.LIB`.
The remaining host storage has no claim to the final DATA or BSS layout.
Replace individual host definitions as their producers become linkable.

## Source-built DOS startup

The [startup trial](../experiments/conventional/README.md#source-built-dos-startup)
rebuilds DOS CLIB3R members 189, 197 and 354 from C. The 10.0a control
matches the three complete CODE segments and their 41 OMF fields. WLINK
generates 32 absolute sites. The nine relative calls include two internal
calls to the private parser at offset 189. Both x87 callbacks are local
definitions at offsets 0 and 5. Neither needs a public alias.

| Program | Selected member | 10.0a CODE bytes | 10.5 CODE bytes | WLINK 10.0 vs vendor control | WLINK 10.5 vs vendor control |
| --- | --- | ---: | ---: | --- | --- |
| Front end | `initargv` | 422 | 436 | Identical | 789 sites removed, 789 added, 376 targets changed |
| HMI | `setenvp` | 212 | 212 | Identical | Identical |
| Menus | `chk8087` | 132 | 138 | Identical | 268 sites removed, 268 added, 266 targets changed |

Each comparison changes only the startup archive search. The front-end
control uses the current configuration module, which calls `itoa_`.
The earlier `ltoa_` import reversed the selection order of two CRT
members and changed the following offsets. Regenerating that control
isolated the effect of the shorter parser. HMI kept the same environment
code under both linkers. All six images repeated byte for byte.

## Source-built heap

The [front-end heap trial](../experiments/conventional/README.md#source-built-heap)
replaces two members of the default CLIB3R search with a WLIB archive.
The complete C objects match Watcom 10.0a CODE and all 65 OMF fields.
Both calls to `__brk_` resolve to offset 191 in `sbrk386`. WLINK emits
45 LE sites in the two members. The trial uses no placement lists,
reference executable or post-link changes during construction.

| Front-end kit | Vendor sizes for grownear and sbrk386 | Effect of linking the source archive |
| --- | ---: | --- |
| Watcom 10.0a and WLINK 10.0 | 1,439 and 385 | Identical executable and all 2,189 records |
| Watcom 10.5 | 1,448 and 403 | 355 sites removed, 355 added and 275 targets changed on pages 8–14 and 16 |

The heap control keeps the same source-built argument parser. A second
control keeps the source-built heap and removes only the startup archive.
The parser comparison above still holds. Two clean stages per kit produced
equal objects and executables. Only the WLIB member times and checksums
changed in the heap archives. These results identify the matching heap
members without establishing the compiler used for the game.

## Source-built string formatting

WMAKE builds [three complete formatting objects](../experiments/conventional/README.md#source-built-string-formatting)
with WCC386 10.5 and the small-model register ABI. Their combined CODE
is 2,661 bytes. The ten routines in `prtf` share a translation unit.
Both calling members define their own private `mem_putc_`. WLINK resolves
21 relative calls, two writer addresses and the floating-point callback slot.

The 10.0a CLIB3R members match the segment definitions, public and local
symbols, externals, bytes and fixups. Each new OMF object is four bytes
shorter because the compiler combines two adjacent LNAMES records. Comparing
record payloads after joining just those name lists leaves no difference.
This establishes the member layout without identifying the original compiler.

Both front-end builds repeated byte for byte. Removing only the
`rtprint.lib` search leaves WLINK 10.0's image and all 2,189 records
unchanged with the 10.0a library. The 10.5 library contains a 2,841-byte
`prtf` and a different instruction order in `sprintf`. Its control has
2,212 records in both builds, with 795 sites removed, 795 added and
375 targets changed on pages 5–14 and 16. The startup and heap controls
keep the source-built formatter in both kits.

## Source-built graphics

The [front-end trial](../experiments/conventional/README.md#source-built-graphics)
builds 33 [GRAPH members](../experiments/conventional/rtgraph.lst) from C.
WLINK 10.0 selects all 33 ahead of the vendor library. The remaining
26 come from GRAPH 10.0a. Both fresh links reproduce the previous
front-end executable, including all 2,189 LE records. The map and demo
agree on 170 referenced names at 169 destinations. The Cirrus and Paradise page
callbacks share one entry. Both line wrappers call the private dispatcher
at member offset 236. The clipped span calls its own fill entry. The
clipper calls the outcode function six times and uses both private
intersection helpers. The compiler shares the final return directly.

The [scroll module](../src/runtime/txtscrl.c) keeps `GrShift_` and
`TxtShift_` private. Their calls resolve within the member. With either
the 10.5 or 9.5b scroll object, two independent links reproduce the same
front end and all 2,189 LE records. The complete 9.5b object matches
`GRAPH.LIB` member 107, including both private definitions. WLINK also
resolves both clear helpers in the source-built [screen module](../src/runtime/clear_screen.c).
[Viewport sizing](../src/runtime/viewport_bitmap_size.c) now supplies
the row length. The stack bound still comes from the vendor archive.
The [line buffer](../src/runtime/graphics_line_kernel.c) calls the stack
bound at member offset 79 and stores the error status at offset 101.
The [monitor module](../src/runtime/graphics_monitor_type.c) supplies one
export and four private entries. WLINK resolves eight relative calls,
including both calls to the shared cursor probe. Three more calls at
member offsets 291, 347 and 361 already target the private color probe
at offset 570 in the unlinked object. Both linked images retain them.

The [CGA module](../src/runtime/graphics_cga.c) supplies two graphics
devices and the text device. All 44 callback operands resolve through
WLINK. Fourteen select private functions, including nine references to
the same return at offset 123. The last 64 bytes of the text record
remain zero. With either scroll compiler the linked executable matches
the vendor control, including its fixup stream.

The [BIOS mode member](../src/runtime/graphics_set_mode.c) combines
two routines with their 18 private masks and public no-clear flag.
Both CGA calls select the second routine. It calls the first, which
uses the restored monitor probe. Both members read the same BIOS offset
and selector. WLINK resolves both references to the private table and
the word immediately after it.

The 33 members in `rtgraph.lib` total 12,122 CODE bytes with 467 absolute and 140 relative
fields. The 989 initialized bytes include 156 callback pointers, the
64-byte VGA lookup, four private EGA intensities and 74 mode bytes. Each
object agrees with the historical member on all initialized segments and
ordered fixups. The raw object streams differ in declaration record
boundaries. This evidence identifies the linked code and leaves the
original compiler version open.

[Three additional members](../experiments/conventional/rtdos.lst) supply
690 CODE bytes, 22 absolute references and five calls. The six-byte
stack query has only two literal bytes. The [DOS check](../experiments/conventional/check_graph_dos.py)
uses the line-buffer call target, the stack-bound field and the WLINK map
to distinguish it from unrelated loads. The selector setup occupies the
next 151 bytes. The last member places palette upload, allocation,
release and the real-mode interrupt at offsets 0, 166, 311 and 355.
The packed segment, offset and selector share one declaration. Returning
the allocation result in AX and letting Watcom preserve EDX on release
reproduce all four routines in one compilation. WLINK resolves the three
internal calls and both calls to `memset`. The two front-end images retain
their original hashes and LE record order.

The optional [raster link](../experiments/conventional/README.md#graphics-and-raster-alignment)
replaces six more GRAPH members using [rmath.lib](../experiments/conventional/rmath.lst).
WASM 10.5 matches the register encodings and word alignment of
[the 76-byte conversion](../src/runtime/fdfs386.inc). TASM 3.1 matches
[the 430-byte arithmetic member](../src/runtime/grmath.inc) with a
six-byte conditional jump and a full-width carry immediate. The same
instruction bodies still supply the flat control for the exact build.
Its existing C contributions and ownership totals remain unchanged.

GRMATH in the vendor library uses a MetaWare 80386 comment to mark
32-bit offsets. TASM's Phar Lap mode gave the same instruction bytes,
but WLINK 10.0 placed them in another LE object with 16-bit fields.
Standard USE32 OMF keeps them in the main LE code object. All seven
ordered rel32 jumps agree with the vendor records. Three target the
underflow handler. Overflow and division by zero share the other
handler.

WCC386 10.5 builds the adjacent 292 bytes in four complete C members.
In [FSI386](../experiments/conventional/fsi386.c) the six CL selectors
keep six distinct calls. The compiler folds the private tail calls
onto the same truncation helper. Calling one function directly instead
shared the call epilogue and shortened the member by 25 bytes.
[IFS386](../experiments/conventional/ifs386.c) keeps the signed and
unsigned entries together. Its short branch and one WLINK-resolved
call both reach the unsigned entry. The original assembler resolved
the call locally. These three conversion members retain their original
word-aligned positions even though WCC386 requests byte alignment.

In [DUMMYR](../experiments/conventional/dummyr.c), a WLINK alias for
division by zero pulled the member ahead of other graphics code and
changed 837 existing CODE relocation targets. A C tail call instead
gives the same result with two public names at offset three. This keeps
the archive order and both BSS marker words. The control and paired
images retain their previous hashes.

In the earlier 10.5 trial the four-member archive supplied three. The
10.5 library requested its additional `_SetRows_` entry and supplied
its own text-row member. That mixed image changed, so the bundled
control retains the original graphics library. The exact build still
uses source for all 33 modules in both profiles.

### CGA and bitmap drivers

[The pixel driver](../experiments/conventional/cgautils.asm) shares the
plot, move, copy, span and scan instructions with the NASM control.
The leading byte on each line fragment excludes the final return.
TASM 3.1 shortens a near jump into the two-bit fill body, so the
wrapper selects a full near jump with a label-relative operand.
WLINK supplies every external and segment address.

[The bitmap driver](../experiments/conventional/bit.asm) and two C
objects reproduce the original 386-byte member. The 24-byte
[mask table](../src/runtime/graphics_bitmap_masks.c) uses
`__based(__segname("_CODE"))`. A named `data_seg` of class CODE
put the table and its combined segment into DGROUP. The mask table
now ends `GRAPH_TEXT`. The 53-byte assembly callbacks and 152-byte
[C selectors and loops](../src/runtime/graphics_bitmap_bits.c)
share `BITOPS_TEXT`, followed by 157 bytes of `BITCOPY_TEXT`.
The [segment declarations](../experiments/conventional/rasdata.asm)
put `MATH_TEXT` next. No segment is assigned an address.

The [driver checks](../experiments/conventional/check_graph_bits.py)
compare both original members, all 28 original entries, nine newly
visible cross-object symbols, 43 absolute fields, three calls and both
initial SS callbacks. In the linked trial, 1,952 pixel transfers exercise
all four operations with separate DS, ES and SS.

The paired build uses [four NASM drivers](../experiments/conventional/rtvideo.lst)
for the consecutive Hercules, EGA, VGA and SVGA contributions. The
[historical assembly evidence](../tools/data/watcom-assembly-evidence.json)
identifies all four as assembly. The line drawer copies instructions up to
the length stored immediately before each entry. In the Hercules routines,
`JNS` consumes the sign of the preceding DI arithmetic, including signed
overflow cases. The C probes added a separate test or changed the register
sequence. Keep the assembly fragments in the conventional build. In the
default build the same span contains 1,770 standalone bytes, 225 inline
bytes, 759 bytes of compiler-generated instructions and four table bytes.
Both paths share source for the assembly and preserve every C input.

[Checks](../experiments/conventional/check_graph_video.py) cover all
73 public entries, including aliases, 79 absolute fields and eight relative
calls or jumps. In 1,280 [movement cases](../experiments/conventional/check_video_moves.py),
the copied and callable forms agree with an independent cursor and bank
model. SS holds the current page while DS supplies the indirect callback.

### GRAPH world coordinates

One [C translation unit](../src/runtime/coordinate_transforms.c)
reproduces all ten entries in `windfuncr` (GRAPH member 92). It replaces
four partial compilations. The current world position is a pair of doubles
returned through ESI. The packed window following it holds an inversion
flag and four single-precision bounds. WCC386 10.5 kept the same private
BSS order across all 24 declaration orders. The chosen identifiers and
object names reproduce the four original scale offsets.

WLINK 10.0 resolved eight explicit aliases for the software math calls
before loading the coordinate member. This moved the four-byte `dummyr`
reservation to the start of GRAPH state and shifted 501 LE targets.
Exporting WCC386's eight import names directly from the arithmetic
members keeps the original lazy library order. This is specific to the
paired link. A wider link must also check which callers need the ordinary
CRT math implementations.

[Checks](../experiments/conventional/check_graph_view.py) compare 858
CODE bytes, 46 absolute fields, 48 calls (42 to software math), the private
BSS layout and all 16 external providers. The [48 coordinate cases](../experiments/conventional/check_coordinates.py)
exercise the three view entry conventions, both axis directions and the
shared multiply and truncate tail.

### GRAPH configuration and cursor

The same archive supplies [video configuration](../src/runtime/get_video_configuration.c)
and [cursor control](../src/runtime/graphics_cursor.c) from two complete
small-model C objects. In `_InitState_`, retaining the column count in a
local before writing the cursor column gives WCC386 10.5 the original
interleaving of the loads and stores. The three private display tables
occupy 88 bytes of DATA in `getconfr`. Both local cursor helpers stay
private.

The two objects contribute 1,038 CODE bytes, 80 absolute fields and
14 relative calls. All bindings and table locations match the historical
members. The [attribution audit](../tools/data/watcom-graphics-view-transfer.json)
preserves the 18 inline BIOS bytes across the regrouping.

### Video mode and adapter drivers

All 55 GRAPH members containing CODE now come from source in the
paired link. Only three font members still come from GRAPH.LIB.
The [mode selector](../src/runtime/set_video_mode.c), [Hercules](../src/runtime/graphics_hercules.c),
[EGA](../src/runtime/graphics_ega.c) and [VGA](../src/runtime/graphics_vga.c)
contribute 2,698 CODE bytes and 142 absolute sites. Their CODE, DATA,
public and private definitions and ordered fixups match members 100, 55,
56 and 53 of the 10.0a library. WLINK selects them from [rtview.lib](../experiments/conventional/rtview.lst)
and emits the same front-end executables as the library control.

The VGA member exports three devices. Its 240 DATA bytes consist
entirely of near pointers. The [link check](../experiments/conventional/check_graph_view.py)
locates them through mode entries 17–19 and confirms the exported
addresses in the verbose map. It checks every LE target against the
driver's private CODE entries or the named drawing providers. Each
adapter's no-op callback shares the final return of its initializer.

[Graphics state](../src/runtime/graphics_globals.c) reproduces member 137,
`globalr`. The same 55 exports describe 181 initialized bytes and 98
bytes of virtual storage in both builds. The selected font and configuration
pointers are at DATA offsets 77 and 177 within the module. They resolve
to `__StdFont` and `__ConfigBuffer` in each image. WLINK adds three bytes
before the adapter tables. The exact build keeps that alignment separate.

### WLINK 10.0 record order

The order of externals can affect library selection even when all
linked addresses agree. Declaring `BitAnd` before `BitCopy` pulled the
selector object first. All targets and loaded bytes agreed, but 77
record bytes changed. Declaring the blitter first restored the stream.

The SVGA driver shows why the assembler matters. TASM 3.1 ended its
first data record after 973 bytes. The original MetaWare record ends
after 1,019. With identical loaded instructions and target bindings,
42 of 143 records moved on page 11, changing 54 file bytes. NASM ends
its first record after 1,018 bytes, grouping exactly the same fixups as
the original. Giving all three bank variables explicit `DGROUP` frames
makes WLINK select object 2. Both images and both relocation streams
then match without changing the linked file.

On these trials, WLINK 10.0 visits module contributions in verbose map
order. For each LEDATA record it visits absolute FIXUPP entries in
reverse order. It groups complete records into 512-byte blocks for
each page and writes the newest block first. A crossing field contributes
one record to each page. The [paired check](../experiments/conventional/check_front_tail.py)
predicts all 2,189 and 2,556 records from explicit stage inputs and the
maps. Sorting by field offset within each contribution instead disagrees
at 2,043 and 2,393 positions. These counts are evidence for this linker
and input mix. The executable hashes and target checks remain independent.

## x87 library and fixup order

The [menu trial](../experiments/conventional/README.md#source-built-x87-emulator)
replaces both EMU387 members with relocatable NASM source. WLINK finds
the two entry jumps through the startup registrations. Five positions in
the demo and four in the linked trial have the right pair of jump opcodes.
Only one in each image agrees with both relocated priority-one XI and YI
records. Checking the two incoming pointers prevents a false match.

The two [C transfers](../src/runtime/emulator_init.c) produce the correct
ten instruction bytes. In a separate C probe, `#pragma data_seg` selects
the correct registration sections. Byte alignment puts the first jump
one byte early after the 29-byte `__CHP`. The demo has a padding byte at
`0x60321`. `/ot` can add padding *between* the jumps. None of the 53
compiler and layout variants tested supplied just the required leading
alignment. The conventional trial therefore uses the word-aligned assembly
member. The exact build keeps both transfers in C.

Across the two rebuilt members, all 696 references resolve as in the
vendor controls, including 397 CODE pointers into the emulator, two
pointers to state and one to `___FPE_handler`. The older vendor transfer
object uses target frames for its jumps. NASM names the source segment.
Both end up in the same CODE object.

The EMU387-only replacement reproduced the complete prior menu image with
WLINK 10.5. WLINK 10.0 with the
10.0a compiler preserves every byte outside the LE fixup records. Comparing
against the prior SHA-256
`01780996b5e95687051719a0b370624eb25dea9b44a73fb7df8ff63812dfe13b`
with `le-summary menus.exe --compare old/menus.exe` finds the same encoded
records on each page, including duplicates, with unchanged sites, classes
and targets. On zero-based pages 5 through 8, respectively 188, 143, 56
and 10 records change position. That changes 1,492 file bytes and fails
byte equality. The reason for this ordering remains under investigation.

### Source-built math and interrupt hooks

The next control held EMU387 constant. The two MATH387R members have
the same individual hashes in Watcom 10.0a (ordinals 10 and 31) and
10.5 (35 and 37). NASM reproduces both CODE segments and 73 bytes of
DATA. Declaring the CODE externals before selecting a USE32 segment
keeps target frames for the interrupts and hooks. DGROUP supplies the
DATA frames. All 40 OMF fields match the historical definitions.

* With WLINK 10.0, replacing just the math archive changed 128 file
  bytes relative to `19b5612d4e1f220b83c000c50d4c7d29b1a0fe7317da7eb36a35d1d8861a538d`.
  All 36 absolute records for `dosinite` moved on zero-based page 5.
  All other bytes and every encoded record, site and target survived.
  The older object splits CODE into 269- and 334-byte data records.
  NASM uses one 603-byte record. Substituting the new C hooks next
  reproduced the math-only image exactly.
* With WLINK 10.5, the math-only change reproduced
  `810851601a85943ed08525f63becfec4a17e189a97ea633b80420914793fde50`.
  The new 291-byte hooks replace a 301-byte CRT member. Later addresses
  move, with 86 sites removed, 86 added and 10 changed bindings.
  The [startup change](#source-built-dos-startup) then replaces the
  138-byte probe with 132 bytes. Compared to the original 10.5 image,
  the combined change affects pages 5, 6, 7, 8, 9 and 11 with 268 sites
  removed, 268 added and 266 changed bindings.

The [menu verifier](../experiments/conventional/check_menus.py) checks
both source-built outcomes. Neither experiment edits linker output.

## Next controls and acceptance

1. Test adjacent game units and additional library members. Change one ordering,
   segment alignment or grouping choice at a time. Compare SEGDEF, GRPDEF,
   PUBDEF, EXTDEF and FIXUPP with maps and linker padding. Record failures.
2. Keep the verified DOS prefix and test full-game startup, runtime, stack
   and extender configuration. Vary
   DOS4G responses and compare headers, objects, page maps and encoded
   relocation streams. Rebuild libraries where source is available and
   follow the [binary dependency policy](BINARY-DEPENDENCIES.md).
3. Apply the [default build acceptance checks](#default-build-acceptance).
