# Fate-RE

Reconstruction of the October 18, 1996 DOS demo of Fate.

AI performed the entire restoration. The original game and engine are the work of their credited authors.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `Fate-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | Share of CODE | Progress |
| --- | ---: | --- |
| Restored C | **91.261%** | `█████████████████████▉░░` |
| ASM to reconstruct | **0.016%** | `░░░░░░░░░░░░░░░░░░░░░░░░` |
| ASM to keep | **7.425%** | `█▊░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **99.993%** | `████████████████████████` |
| Precompiled libraries | **0.000%** | `░░░░░░░░░░░░░░░░░░░░░░░░` |

<details>
<summary>Compiler profiles, assembly and precompiled libraries</summary>

**Default (10.5)** uses the Watcom compiler included in this repository.
Of 414,639 CODE bytes, 17,143 standalone assembly bytes
(4.134%, including tables and alignment) and 13,712 inline bytes
(3.307%) make up the remaining assembly.
Together they account for **7.441%** (30,855 bytes).

**ASM to keep** covers 30,789 bytes of [historical assembly](docs/RECONSTRUCTION.md#when-to-keep-assembly)
and [required inline helpers](docs/RECONSTRUCTION.md#network-and-video-boundaries), including their tables and alignment.
**ASM to reconstruct** covers the remaining 66 bytes.
The 9.5b runtime builds 36 of those bytes from C.
The rest are [zero fill between CODE contributions](docs/HISTORICAL-LINKING.md#zero-fill-between-code-contributions).
WMAKE / WLINK measures the share compiled and linked in subsystem trials.
It overlaps the source rows.

**Restored C** counts 378,403 instruction bytes (91.261%).
It excludes precompiled libraries, inline and standalone assembly, tables and alignment.
Compiler tables and alignment account for 5,381 more bytes.
All CODE bytes are now accounted for.

Precompiled libraries supply **0 CODE bytes** (0.000%).
The [complete library members](docs/BINARY-DEPENDENCIES.md#complete-library-matches) match 18,844 CODE bytes.
All three profiles build every matched byte from source.
The [optional comparison](docs/EXACT-BUILD.md#watcom-105-without-precompiled-code) selects library CODE only in place of standalone assembly.

**Initialized DATA** is tracked separately. [C objects and assembly](docs/RECONSTRUCTION.md)
supply 94,713 and 812 bytes respectively. GRAPH.LIB supplies
9,406 bytes of font data outside CODE. The DOS/4G stub is also a separate binary input.

**[Mixed (10.5 + 10.0a)](docs/EXACT-BUILD.md#optional-watcom-100a-modules)**
recompiles 31 functions in 25 complete units with Watcom 10.0a.
The other C units still use 10.5. Both builds match the same demo byte for byte.

It uses **32,222 assembly bytes (7.771%)**,
including 17,143 standalone (4.134%)
and 15,079 inline (3.637%).
Precompiled libraries supply 0 CODE bytes (0%).
The 10.0a units use 1,367 more inline assembly bytes.

**[Runtime (10.5 + 9.5b)](docs/EXACT-BUILD.md#optional-watcom-95b-runtime)**
uses 9.5b for `strcat`, `strstr`, `write` and window scrolling. Other C units use 10.5.
It produces 378,439 C instruction bytes (91.270%) and
**30,819 assembly bytes (7.433%)**,
including 17,135 standalone (4.133%)
and 13,684 inline (3.300%).
Only 30 bytes of linker padding remain open in this profile.
Precompiled libraries supply 0 CODE bytes (0%).

</details>

<details>
<summary>How the WMAKE and WLINK trials were counted</summary>

WMAKE built 414,609 distinct CODE bytes (99.993%).
WLINK placed 414,609 of those bytes (99.993% of demo CODE)
in isolated DOS/4G executables with native LE relocations.
The table counts each demo byte once, even when several trials use it.

The linked ranges contain **22,549 of 22,549 unique LE relocation
sites in demo CODE (100.000%)**. This measures the
subsystems tested with WLINK. The full executable still uses Python to
place the objects and emit all 23,359 LE records. Cross-page records
count once per site. The 801 sites outside CODE are excluded.

| Source group | Verified through | Distinct bytes added | LE sites added |
| --- | --- | ---: | ---: |
| Interpolation and engine primitives | WLINK | 1,226 | 67 |
| Map editor | WLINK | 6,596 | 124 |
| Palette and input | WLINK | 1,936 | 107 |
| Slope renderer | WLINK | 3,480 | 254 |
| PCM mixer | WLINK | 10,408 | 640 |
| Board actors, sequences and crushers | WLINK | 54,755 | 4,719 |
| Movement and collision queries | WLINK | 18,543 | 324 |
| Board paths and actor routing | WLINK | 15,145 | 1,015 |
| Wall and slope geometry | WLINK | 5,539 | 242 |
| Cache, networking and DPMI | WLINK | 11,891 | 709 |
| VESA, room and sprite renderer | WLINK | 66,654 | 3,894 |
| Rotated sprites and overhead map | WLINK | 14,135 | 612 |
| TASM rasterizer | WLINK | 5,055 | 367 |
| Startup and gameplay | WLINK | 4,497 | 274 |
| Presentation, sound and settings | WLINK | 12,888 | 576 |
| Menus, configuration and game loop | WLINK | 12,069 | 734 |
| Board updates, hit dispatch and input | WLINK | 9,176 | 633 |
| Slot transfers and board entry | WLINK | 11,382 | 538 |
| HMI drivers, timers and sampled audio | WLINK | 16,736 | 537 |
| Multiplayer gameplay and input | WLINK | 14,211 | 836 |
| Playback, spawn, teleport, ripples and RNG | WLINK | 2,968 | 137 |
| Level scripts, gameplay and patrols | WLINK | 20,021 | 1,315 |
| Stream and DOS file services | WLINK | 7,331 | 54 |
| String and memory functions | WLINK | 1,310 | 10 |
| x87 emulator, startup and hooks | WLINK | 13,771 | 443 |
| DOS vectors and stream formatting | WLINK | 297 | 4 |
| Arguments, environment and x87 detection | WLINK | 766 | 32 |
| Stack checks and x87 setup | WLINK | 111 | 4 |
| DOS extender entry, trap and selector | WLINK | 743 | 31 |
| Near-heap growth and program break | WLINK | 1,824 | 45 |
| String writers and printf engine | WLINK | 2,661 | 3 |
| Process, startup, streams and DOS paths | WLINK | 2,880 | 64 |
| Startup callbacks, DOS searches and heap blocks | WLINK | 719 | 6 |
| GRAPH drawing, text, state, palette and video | WLINK | 12,122 | 467 |
| GRAPH narrowing and arithmetic | WLINK | 506 | 0 |
| CGA pixels and bitmap transfers | WLINK | 1,268 | 43 |
| GRAPH stack, selectors and DOS palette services | WLINK | 690 | 22 |
| Hercules, EGA, VGA and SVGA operations | WLINK | 2,758 | 79 |
| GRAPH coordinates, cursor, configuration and video drivers | WLINK | 4,594 | 268 |
| Runtime state and initialization | WLINK | 38 | 3 |
| Signed division and software conversions | WLINK | 348 | 0 |
| Player movement, interaction and weapon input | WLINK | 3,014 | 224 |
| Horizontal movement, collision, turn and look | WLINK | 1,095 | 76 |
| Sector activation and level puzzle | WLINK | 4,011 | 200 |
| Actor movement and targeting | WLINK | 8,024 | 460 |
| Initial and destination board loaders | WLINK | 6,463 | 502 |
| Sprite motion, sequences and projectiles | WLINK | 8,964 | 406 |
| Gameplay frame and menu entries | WLINK | 5,149 | 298 |
| Inventory, sprite movement and menu heights | WLINK | 3,242 | 116 |
| Panning, player and runtime helpers | WLINK | 447 | 35 |
| Audio driver and lock boundaries | WLINK | 152 | 0 |

Each demo byte counts once. The three interpolation link orders use the same
objects. The slope, collision and geometry trials reuse the 823-byte
height query module. The renderer links the VESA services, including
the DOS cleanup callback and state reset. The overhead map calls the
polygon clipper and filler. Rotated sprites use a separate four-corner
clipper. The palette loader calls the rasterizer to set the translucency
table. Together the linked objects call 39 of the 41 TASM entries.
WCC386 compiles 70,984 bytes in one renderer object. Its first 54,569
bytes follow the demo continuously from DPMI through the neighboring
sector height query. WLINK resolves three switch tables and 24 references
to the separate 696-byte video constants. The front-end trial reuses
interpolation, input, palette and the weapon update. WLINK places all
15,194 bytes together, including the video console and CD control. It
resolves 13 configuration pointers in DATA. The menu trial links
text selection, configuration and controls to startup, shutdown and the
game loop. Both paths share eight subsystem flags. The preview and
game loop use the same player state across separate public ranges.
WLINK resolves 376 pointers outside CODE, including 311 in the keyboard
tables. The private row renderer and its preceding public remain outside
the verified ranges. The menu cache uses a temporary target for the marker return.
The HMI trial links 11 driver, timer and sample modules to the mixer
and both PCM dispatch tables. All 124 hardware calls reach their
original providers. Both timer installation paths point to the same
interrupt handler. The host supplies only the test entry point.
The script trial keeps 21 empty board hooks distinct. Gameplay dispatch,
projectiles, floating sprites, teleporters, board save and restore, loading
and status use shared game state. The dispatcher calls the common actor
routine at 11 sites. Both share tile rows, health and sprite indices.
The dispatcher calls seven complete patrols. All seven call the same
movement routine. Board restoration and sequence advancement share a sequence table.
Sector panning and sprite events share the game error handler. The trial distinguishes
the identical abs and labs bodies by their call targets. Temporary callbacks
for boards 3 and 4 are excluded.
The player trial links vertical movement and pose, interaction and weapon
input. Its three bodies cover 3,014 consecutive demo bytes and 224 sites.
A second link adds 1,095 bytes and 76 sites from the start of the routine.
Together the links cover 4,109 of 4,166 bytes. The 57 remaining bytes
include the original prologue and two runs with different stack layouts.
The tally excludes private stack frames, test bridges and service traps.
The sector trial connects the board puzzle to the door dispatcher,
neighbor lookup, animation and interpolation. Two compiler contexts
cover each full routine in complementary ranges. Only 4,011 distinct
original bytes and 200 sites count. Five external services are intercepted.
The actor trial links the dispatcher, patrols, movement and targeting.
Seventeen compiler contexts supply 175 nonoverlapping instruction
ranges across four routines. Repeated code, helpers and the isolated
test entry add no coverage. The CPU tests model external services.
The board loader trial adds 6,463 bytes and 502 sites across the
initial map and destination paths. Both loaders link the real pan
registration and interpolation routines. The tests supply map data.
The sprite trial covers 8,964 bytes and 406 sites. The tests check
the projectile switch, path choices, encounter triggers and moving
sprites using complete compiler outputs and modeled engine calls.
The display trial covers 5,149 bytes and 298 sites across five
frame layouts and six menu layouts. The two separately compiled
height additions are part of the inventory and movement trial.
That trial links 46 code sections and adds 3,242 bytes and
116 sites. Both linkers pass inventory and path checks.
The panning trial adds 447 bytes and 35 sites. Each switch entry
in the linked trials must reach the original relative destination.
The totals include 342 bytes of verified compiler tables, constants
and alignment from the sprite, display and panning trials.
The audio link places three assembly helpers and ten distinct
one-byte C entries. Only 30 zero padding bytes remain outside
the verified ranges. The full executable still uses the exact linker.
The startup link builds 86 of 87 runtime members from source. Adding
WCC386 9.5b for `strcat` builds all 87 and lets WLINK disable default
libraries. Both versions reproduce the 10.0a control. The file and
string archives reuse 2,706 bytes counted by the smaller trials.
This link still uses 33 temporary game callbacks. The 27 members in the state
library supply 474 CODE bytes. The other trials already cover 436 of them.
The entry, exit, DOS EXEC and file startup members add 551 CODE bytes
and 39 absolute fields. Three exit hooks initially share a single return.
The stream trial links 78 entries, the DOS error table, descriptor defaults
and near-heap state. WLINK resolves allocation, release, the descriptor
pointer and both references to the interrupt vector table. The total
excludes the test harness, CLIB3R support code and linker padding.
The string trial links 21 CODE modules without a runtime library. It
shares 299 bytes with the stream trial, including both assembly fills.
The arithmetic trial resolves six conversion aliases and the call from
signed to unsigned conversion. Its seven relative calls need no LE sites.
The menu trial also links the x87 emulator and its two startup callbacks
from a source-built library. The exact build keeps its existing C for
these ranges. This link adds no restored C credit.
WASM also rebuilds the DOS extender startup from source. Both versions
match their entire CLIB3R member, including the three code records
that determine startup fixup order in WLINK 10.0.
The front end links both near-heap members from a source-built archive.
Both calls to the break handler resolve to the same entry. WLINK
emits all 45 heap sites without using the exact builder.
The 10.0a front end also links 36 source-built GRAPH members with
489 CODE sites. Their 156 device callbacks reside in DATA and are
excluded from the CODE totals. In the paired raster link, source
also supplies six arithmetic members and both packed graphics
drivers. WLINK emits all 43 driver sites and both callback pointers.
Four more NASM drivers come from [rtvideo.lib](experiments/conventional/rtvideo.lst).
These supply 2,758 bytes and 79 CODE sites. The default build supplies
759 of those bytes as compiled C, 225 as inline assembly and four as
table data. The conventional build uses assembly for the full drivers.
Seven shared C modules supply 4,594 CODE bytes and 268 sites in
the paired link. They cover [coordinates](src/runtime/coordinate_transforms.c),
[cursor control](src/runtime/graphics_cursor.c), [configuration](src/runtime/get_video_configuration.c),
[mode selection](src/runtime/set_video_mode.c) and the [Hercules](src/runtime/graphics_hercules.c),
[EGA](src/runtime/graphics_ega.c) and [VGA](src/runtime/graphics_vga.c) drivers.
All 55 GRAPH members containing CODE now build from source.
An eighth C module supplies the [graphics globals](src/runtime/graphics_globals.c).
The three fonts still come from GRAPH.LIB.
The network trial includes
the two engine heap wrappers and all 15 packet exits. The multiplayer
trial links that same library to input, frame processing, packet reception,
the overlay and player synchronization. It adds 15 internal calls. The counts
exclude test callers, temporary return stubs and precompiled library
code. See the [build experiments](experiments/conventional/README.md)
for commands, verification results and the [relocation count](experiments/conventional/check_scope.py).

</details>
<!-- code-attribution:end -->

## Build and documentation

- [Build and verify](docs/EXACT-BUILD.md)
- [Combine Watcom versions by module](docs/EXACT-BUILD.md#combining-compiler-versions-by-module)
  to reproduce 90,842 CODE bytes with 74 complete 10.0a objects and four 9.5b runtime objects.
- [Experimental WMAKE subsystem build](experiments/conventional/README.md)
- [Restoration progress](docs/C-RESTORATION-PROGRESS.md) and [compiler attempts](docs/C-RESTORATION-ATTEMPTS.md)
- [Binary dependencies](docs/BINARY-DEPENDENCIES.md) and [historical linking](docs/HISTORICAL-LINKING.md)
- [Executable reconstruction](docs/RECONSTRUCTION.md) and [restoration workflow](docs/RESTORATION-WORKFLOW.md)

Running the game requires the original demo assets. See [license references](BUILDLIC.TXT) and [GPL-2.0](GPL-2.0.TXT).
