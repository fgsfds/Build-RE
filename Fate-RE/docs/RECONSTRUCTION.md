# Executable layout and verification

The reconstructed target is the October 18, 1996 demo. The
[fingerprint inventory](../tools/data/reconstruction-fingerprints.json) identifies the original
inputs. [Build instructions](EXACT-BUILD.md) reproduce the complete executable.

## Measured executable layout

| Property | Measured value |
| --- | --- |
| DOS stub / LE header start | 0x2A50 (10,832-byte prefix) |
| LE module flags | 0x200 |
| CPU / OS fields | 2 / 1 |
| Module version | 0 |
| Entry | object 1 + 0x4FF08 = logical address 0x5FF08 |
| Stack top | object 2 + 2,663,168 |
| Objects | code at 0x10000; data/BSS at 0x80000 |
| Code virtual size | 414,639 bytes |
| Data/BSS virtual size | 2,663,168 bytes |
| Pages | 128 total, size 4,096; last page 2,531 bytes |
| Code/data page allocation | 102 / 26 pages |
| Physical CODE page start | 0x35600 |
| Code page padding before data | 3,153 bytes |
| Physical DATA page start | 0x9B600 |
| Stored DATA span | 104,931 bytes |
| Declared fixup section size | 206,632 bytes |
| Decoded relocation records | 23,359, from the earlier validated LE loader |
| Imported modules | 0; do not infer absence of runtime-loaded drivers |
| Resident module name | `fate`, ordinal 0 |
| Nonresident name table | absent |
| Declared debug offset/size | 0 / 0 |
| End of declared page data | 741,347, exactly EOF; no appended symbol block |
| Loader/fixup checksums | both 0 |

The 23,359 fixup records cover 23,350 distinct sites, with nine cross-page
duplicates. The [relocation inventory](../tools/data/le-relocation-order.json) records source
positions and target object numbers in page order. Target offsets are generated
from reconstructed operands.

## Build inventories and evidence

<!-- restoration-coverage:start -->
- **Restored C** accounts for 378,403 instruction bytes (91.261% of CODE).
  It excludes precompiled libraries, assembly, tables and alignment.
- The [Watcom object inventory](../tools/data/matching-routines.json) covers 7,481 routines
  and tables totaling 397,496 bytes (95.87% of CODE).
  These mixed C/inline-assembly objects include 13,712 inline bytes
  and 5,381 bytes of compiler tables and alignment.
- [Assembly CODE inventory](../tools/data/matching-assembly.json) lists the assembled source.
  The default build uses 17,143 bytes (4.134% of CODE)
  from standalone assembly, including its tables and alignment.
- [Precompiled libraries](BINARY-DEPENDENCIES.md#complete-library-matches) supply
  0 bytes (0.000% of CODE) in the default build.
- [Source DATA inventory](../tools/data/matching-initialized.json) covers
  95,525 stored bytes. C objects supply 94,713 bytes
  and assembled blocks supply 812 bytes.
- [Watcom font dependency](../tools/data/matching-graphics-font-dependency.json) supplies
  9,406 stored bytes from the pinned `GRAPH.LIB`.
<!-- restoration-coverage:end -->

The [lifecycle check](../tools/check_subsystem_lifecycle.py) verifies
tile preload, subsystem setup, cleanup, level choice and the frame loop.
The [linked menu check](../experiments/conventional/check_menus.py)
locates the eight zeroed shutdown flags using references from both
CODE objects. The archive state has 20 possible byte matches before
the verifier checks the consumers of all five fields.

The [startup data check](../tools/verify_startup_data.py) covers 21 C
objects with 3,077 stored bytes and 210 public definitions. It checks
755 incoming loader references, including ten bytes inside the
[PCX header](../src/engine/video_state_defaults.c) and the segment word of
the far environment pointer. The [board loader](../src/fate/board_loader_messages.c)
and [crusher diagnostics](../src/fate/crusher_runtime_strings.c) keep
identical messages at separate addresses. The [input and pan table](../src/fate/audio_pan_defaults.c)
retains unaligned input words and the original two intermediate pan values.
Six string providers supply the [native script link](../experiments/conventional/README.md#linked-level-scripts).
WLINK places them with 18 verified references from ten CODE objects.

[Sequence advancement](../src/fate/advance_sequences.c) reads the end,
final tile and successor from the [initializer's record type](../src/fate/objseq.h).
[Inactive board actors](../src/fate/restore_board_actor_sprites.c) read
the same final tile. At object offset 213, the operand refers to
`_object_sequence_definitions + 4`. The [ordinary and marker evidence](../tools/data/watcom-board-sequence-binding.json)
preserves all 54 fixups and the two inline bytes. Both versions resolve
the field to DS offset `0x68080`.

The [exit hooks](../src/runtime/exit_hooks.c) point to one empty return.
The [FPU callback](../src/runtime/crt_startup_defaults.c) and the
[two bitmap operations](../src/runtime/graphics_bitmap_defaults.c) use
three further CODE entries. The checker resolves all six pointer fields
from Watcom fixups, then compares the stored offsets and the addresses
after loading. The [DOS EXEC selectors](../src/runtime/exec_defaults.c)
are separate from the graphics selectors.

The only assembled DATA consists of the two 384-byte real-mode handlers
for [serial](../src/network/realcom.asm) and [IPX](../src/network/ipx_receive_callback.asm)
and [44 alignment bytes](../src/runtime/remaining_initialized_data.asm).
These stored bytes and the C objects above do not contribute to the
CODE percentages.

The largest groups of initialized C data are
56,008 bytes of board navigation layouts, 4,112 bytes of [interaction state
and sprite templates](../src/fate/interaction_sprite_templates.c), 3,864 bytes of [terminal and inventory
defaults](../src/fate/terminal_and_inventory_defaults.c), 2,431 bytes of
[actor state and waypoints](../src/fate/actor_initial_state.c), 1,076 bytes of
[board scripts and animation tables](../src/fate/level_animation_data.c),
384 bytes of [aligned diagnostics](../src/fate/sequence_messages.c)
and 280 bytes of [interaction defaults](../src/fate/interaction_configuration.c).
The [actor state check](../tools/verify_actor_initial_state.py) verifies 13 C
symbols, 190 incoming LE references and both GAMEDATA transfer layouts.
The board loader and initializer share one packed 29-byte template type.

The [sprite creator and two lookups](../src/fate/sprite_creation.c) share a
separate [31-byte type](../src/fate/sprtmpl.h). All 129 entries participate in
the searches, including 40 initially empty slots. The [test](../tools/verify_sprite_defaults.py)
checks the first matching key, missing keys and slot 128. It verifies 299
incoming LE references and 110 symbolic OMF fields from six objects.
The [configuration check](../tools/verify_interaction_configuration.py)
covers 28 public offsets, 140 incoming LE references and 34 symbolic operands
across five compiler objects. The replay keys refer to elements 14 and 15
of one 19-byte array.
The [terminal check](../tools/verify_terminal_defaults.py) verifies eleven
public offsets and all 56 references into the block. The first four bytes
hold the counter shared by animation and board saving.
The [diagnostic check](../tools/verify_sequence_messages.py) verifies all ten
array starts, nine compiler objects and one LE reference per message.

The [complete save and load routines](../src/fate/save_game.c) share
the packed [five-byte input](../src/fate/syncin.h) with frame processing.
Each transfers the components separately. The two copies of the slot format
and basename, modes and status messages occupy [63 bytes](../src/fate/save_game_strings.c).
The [slot check](../tools/check_game_save.py) verifies all eight OMF bindings,
237 transfers per direction, failure paths and partial transfers.

The [GAMEDATA declarations](../src/fate/svfields.h) give all 465 fixed-size
read and write operations a named buffer. Both compiler versions emitted
the same CODE, public layouts and ordered fixups. The 443 wider transfers
use the size of their C object. The 22 byte transfers share the register
that holds the count and size. The [field check](../tools/check_save_field_io.py)
verifies the read and write order, partial transfers, private cursors and
loader targets. Five opaque fields have only two direct LE references each,
one read and one write. Their lengths are known and their purpose is open.

The [sized transfers](../src/fate/save_sized_transfer.c) share one Watcom
compilation for sectors and walls. They and the [animation pointer
conversion](../src/fate/save_restore_steps.c) refer to the actual geometry
symbols. This migration replaced 468 image-base operands including private
tails. It adds no CODE credit. The outer procedures still depend on the
existing placement and exact-link pipeline.

The animation offsets start at the final board 7 trigger sector.
The object stores that shared word once. [Verification](../tools/verify_animation_defaults.py) checks all ten
public offsets. It accepts bounded, single-byte Watcom LIDATA fills in this
object and requires every byte to have an explicit initializer. No BSS
bytes enter the total. Three pinned `GRAPH.LIB` members supply the fonts.
Full validation generates `components.json` with disjoint coverage of the
entire file. See the [component inventory](BINARY-DEPENDENCIES.md#component-inventory)
for the optional measured attribution, dependencies and outstanding work.

- The DOS prefix matches the first 10,832 bytes of the demo's `EDITART.EXE` and
  the June 6, 1996 archive copy. Its SHA-256 is
  `b852ae395b9ad04503fc907ad03fa28ea6a17bf5f6c2be045bf96f7177592699`.

The C, assembly, and source DATA inventories prescribe placement and pin the
hashes of generated spans. The font report records the provenance of data
read from GRAPH.LIB. The final size and SHA-256 checks cover the DOS prefix,
LE metadata, relocation encoding, page padding, and object bytes. The exact
original compiler version, translation-unit boundaries, and linker invocation
remain unidentified.

## Timer, audio and slideshow

One [Watcom compilation](../src/fate/presentation_group.c) covers 3,657
consecutive bytes from the two slide arrays through `dispatch_poll`.
Watcom 10.5 and 10.0a both produced the same bytes, 23 public offsets and
299 ordered OMF references with `/4r /s /or /bt=dos`. The 60 bytes before
the first public are initializers for local arrays in the last function.
Watcom also shares the final return of `shutdown_game_audio` with an empty
sample callback. These observations support grouping the sources together.
The original source file boundaries remain uncertain.

[Playback](../src/fate/play_sound.c) takes four register arguments and
compiles into one 755-byte function. This replaces nine partial compilations,
including the separate signed limit check, reordered queue instructions and
adjusted branches. The [fixture](../tools/check_play_sound.py) checks all
57 loader targets, the stack and data effects of 60 cases, the archive guard
and deliberate changes to the object. It models file and sound driver calls.
The complete executable still uses the exact build described above.

## Pixel addressing

The [pixel writer](../src/engine/pixels.c) uses a single volatile byte
store. The linear path adds x to the row start. The planar path selects
the plane with the low two bits of x and adds the signed column shifted
right by two. Keeping the column in ESI until after the port call
preserves the order of the row lookup and color load.

The [pixel check](../tools/check_engine_pixels.py) runs the compiled
writer, reader and word output routine in 63 cases. It records the VGA
register writes and aperture accesses in order, including the absence of
port writes for linear pixels. A padded row allows a negative column to
distinguish signed shifts from division. Neighboring bytes must survive.

## Line clipping and dash phase

[graphics_lines.c](../src/runtime/graphics_lines.c) rebuilds Watcom 10.0a DOS
GRAPH.LIB member 124 (`l1liner`) as one object. Both public functions,
the private dispatcher, all 417 unlinked bytes, seven calls and nine DATA
fixups match the member. The patterned entry saves the style before
clipping, then rotates it by the maximum displacement of the first endpoint.
The distance comparison uses signed 16-bit values, including wraparound.

The [transfer record](../tools/data/watcom-graphics-lines-transfer.json)
tracks the wrappers' 35 former assembly bytes and the 13 functions left in
`gfxclip.obj` at that step. Their 1,348 bytes and 88 OMF fixups agree in
ordinary and marker builds after accounting for the solid entry's symbol
name. The three-byte `rol ax,cl` at file offset `0x972da` matches the
library, the compiler's inline markers and the 386 version of
[`_wrol` in rotate.h](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/h/rotate.h).
It counts as original inline assembly. The later
[line implementation](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/l1line.c)
corroborates the call sequence. Neither external file is a build input.

The 181-byte private `_L0Line_` now compiles with its callers. The
kernel reads a 16-bit selector in DX, while the style travels in ECX.
Keeping the selector and color live through sign extension of the
pattern preserves the final load order. The register constraints emit
no instructions. This replaces 53 more standalone bytes and keeps the
other 128 compiler bytes in the same module.

The [792 cases](../tools/check_graphics_clip_wrapper.py) run the bound
object and the reference independently. Accepted lines must call their
own private dispatcher once. Rejected lines skip it. The checks cover
dash phase, plot and step selection, signed deltas, register preservation
and stack cleanup. Execution stops at the line kernel.

## Horizontal spans

[graphics_span.c](../src/runtime/graphics_span.c) builds the unclipped
and clipped entries of GRAPH 10.0a member 71 (`l1fillr`). The 251 bytes
and all 17 OMF fixups match, including the call from the clipper back to
the fill entry. The caller clips both endpoints against inclusive bounds.
A width of zero or less after 16-bit narrowing suppresses drawing.

The patterned path measures both coordinates from the mask origin. BH
selects the column and BL supplies the eight pattern bits. Saving the
width in ESI once the vertical distance is known lets WCC386 issue the
screen-pointer load in C. The [transfer record](../tools/data/watcom-graphics-span-transfer.json)
covers the 46 standalone and six inline bytes this replaces. The 12
helpers then retained 1,279 bytes and 81 fixups after
accounting for the updated span symbol. The marker build keeps the
same 81 fixups and all 1,285 marked bytes.

The [fixture](../tools/check_graphics_span.py) executes 240 direct and
32 clipped calls, including signed width overflow and device state
changes. The later [Open Watcom implementation](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/l1fill.c)
helped identify the mask convention. It is outside the build.

## Line and block clipping

[graphics_clipping.c](../src/runtime/graphics_clipping.c) builds GRAPH
10.0a member 130 (`l1clipr`) as one C object. All 713 bytes, 17 data
references and 10 calls match. The two private intersections stay local.
The line clipper adjusts the other coordinate using signed rounding.
Block clipping only clamps the rejected coordinate. Both routines test
inclusive bounds, return the common rejection bits and share one return
sequence generated by WCC386.

The [transfer record](../tools/data/watcom-graphics-clipping-transfer.json)
credits 48 new C bytes. The other 665 already came from C. The complete
object replaces 43 standalone and five inline bytes, absorbs the coordinate
readers, and keeps the four loads used elsewhere. At this stage the
seven remaining functions retained 582 bytes and 53 fixups. Their marker
build retained 584 bytes and the same fixups. Later splits moved the
last two functions into the [complete cursor member](../src/runtime/graphics_cursor.c).

The [comparison](../tools/check_graphics_line_clip.py) runs 1,206 lines
and ten blocks with the whole object relocated away from the original.
The [intersection test](../tools/check_clip_edge.py) checks 554 cases
against an independent integer calculation, including signed ties and
endpoint stores. The later [Open Watcom implementation](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/l1clip.c)
helped identify the outcode and intersection logic. It is outside the build.

## Text modes and BIOS fonts

[graphics_text_modes.c](../src/runtime/graphics_text_modes.c) rebuilds
Watcom GRAPH.LIB member 104 (`setrowsr`) as one module. Its two exports,
six private functions, 1,383 unbound CODE bytes, 11 relative transfers
and 39 DATA fixups match the 10.0a DOS library with WCC386 10.5 and
`/oars`. The compiler generates 1,215 bytes including five video mode
masks and both `outpw` intrinsics. The BIOS returns the current mode
in AL and the column count in AH. Clearing bit 7 before discarding AH
reproduces the original instruction order.

The [ownership record](../tools/data/watcom-graphics-text-modes-transfer.json)
accounts for 313 bytes moved into C and nine bytes moved back to original
inline assembly, a net gain of 304 compiler bytes. The two old C fragments
at file offsets `0x968f1` and `0x96903` supplied seven bytes of segment
setup and a two-byte increment inside the same font initialization loop.
The loop writes 4,096 words to the MCGA character generator. It now stays
together as 24 inline bytes. The 24 BIOS calls account for another 144
inline bytes.

For independent corroboration, remove comments from the 32-bit
[InitGener definition](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/setrows.c#L128-L141)
and read its hex literals in order. Their digest matches the historical
member, the new object and the executable at `0x968f0`. The later
[VideoInt declaration](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/h/gbios.h#L71-L91)
also confirms the BP save, interrupt and restore. The
[helper check](../tools/graph_text_modes.py) requires a marked inline
interval in the matching library member and verifies its bytes.

The ordinary and marked objects preserve all 23 other functions and
282 fixups from `stdrows` and `vidmode`. This comparison expresses
external operands by name, recognizes the renamed `_settextrows_`
call and measures the seven banked switch offsets relative to the table.
The [segmented test](../tools/check_other_font.py) compares 53 cases at
both placements, including the mode change wrapper, invalid requests,
EGA row correction, MCGA font memory, ports and the window reset.

## CGA driver and pixel addressing

The [CGA driver](../src/runtime/graphics_cga.c) compiles as one `grcgar`
module with WCC386 10.5 and
`/4r /s /ors /ms /r /bt=dos /fpc /zp1 /zl /zld /nt=graph_text /nm=grcgar`.
The [object comparison](../tools/data/watcom-graphics-cga-transfer.json)
against GRAPH 10.0a found identical 389-byte CODE and 240-byte DATA
segments, symbol visibility and 66 ordered fixups. CODE has four relative
references and 18 LE sites. The three device tables supply 44 LE callbacks.
The OMF containers differ in metadata.

The private `_NoOp_` at offset 123 shares the return from `_CGAInit_`.
The mono and two-bit routines start at 124 and 250. Both spill a 16-bit
scanline and test its low byte for the odd bank. At offset 354 Watcom
jumps back to 224 to share the final 26 bytes of stores and return.
`_TextInit_` begins at 359. The [device check](../tools/check_cga_two_bit.py)
compares 264 two-bit pixel cases and seven mode and callback cases at
two load addresses, including calls through the shared return.

The [pixel helpers](../src/runtime/pixregs.h) leave the prefixed byte
rotations inline and let C widen the results. This leaves nine inline
bytes and 380 compiler bytes in the CGA driver. The same width change
and a high-byte clear in the [VGA](../src/runtime/graphics_vga.c) and [Hercules](../src/runtime/graphics_hercules.c) routines
remove a further 19 inline bytes.

## Monitor detection and display services

[graphics_monitor_type.c](../src/runtime/graphics_monitor_type.c) builds
GRAPH member 49 as a single object with WCC386 10.5 and `/ors`. Only
`_SysMonType_` is exported. The four private entries, 654 unbound CODE
bytes, external symbols and twelve ordered fixups agree with 10.0a
`sysmtyper`. The [transfer](../tools/data/watcom-monitor-type-transfer.json)
also checks the 17 routines left in the two other modules. The object
comparison identifies the layout and leaves the original compiler open.

The [display service inventory](../tools/graph_text_modes.py) covers
23 BP-preserving BIOS interrupts and one delay of three short jumps.
Each sequence occupies six bytes in the original GRAPH member and in
the linked demo. The independent marker build must identify that whole
sequence as inline assembly under one owner. The later Open Watcom
[BIOS declarations](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/h/gbios.h#L75-L92)
and [cursor delay](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/sysmtype.c#L62-L65)
corroborate those instructions. Two palette paths share one interrupt.
The [Cirrus service](#network-and-video-boundaries) adds one more interrupt.
The earlier object contains its live caller.

[Rechecking the evidence](RESTORATION-WORKFLOW.md#historical-runtime-ownership)
compares 6,269 CODE bytes, 370 OMF operands and 288 LE targets in eleven
members. Their 150 BIOS and delay bytes remain assembly. The archive and upstream
source serve only as comparison inputs for this check.

## Text window output

[graphics_text_output.c](../src/runtime/graphics_text_output.c) builds the complete
`outtextr` module from source. Its private `OutputString_` handles counted text.
`_outtext` translates CR and LF up to the first NUL. `_outmem` treats those
characters and embedded NULs as ordinary bytes. The compiler retains a
double-byte fallback even though this DOS build uses single-byte text.
The later [Open Watcom implementation](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/outtext.c)
helped identify that path and the scroll and cursor services.

With WCC386 10.5 and `/ors`, all 686 CODE bytes, five exports, the private
entry, external names, 17 relative calls and 35 DATA fixups match member
116 of Watcom 10.0a DOS GRAPH.LIB. The historical object has two initial
LNAMES records. The rebuild emits the same names in one record. Both
the ordinary and marked builds retain the local call target inside the
module. The compiler generates 674 bytes including 131 former assembly
bytes. Two BIOS interrupts with their BP saves account for 12 inline bytes.

The [fixture](../tools/check_text_window.py) runs all six routines at the
demo address and a second base, including the string scan with distinct
DS and ES selectors. It checks stack balance, saved registers, window
state, callback order, BIOS arguments, cursor shape and error returns.

## Super VGA detection

[graphics_adapter.c](../src/runtime/graphics_adapter.c) compiles the entire
`_SuperVGAType_` detector and the four ROM signatures it reads. With the
bundled 10.5 compiler the 920 CODE bytes, 27 CONST bytes, public, external
names and 20 OMF fixups match member 50 of DOS Watcom 10.0a GRAPH.LIB.
The physical OMF files differ. The demo matches the bound function at
0x72ed2, with three calls and 17 LE references. No vendor object is needed.

The original DOS member checks the override and BIOS first, then the ROM
and VGA hardware, with VESA last. The later [Open Watcom source](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/svgainfo.c)
helped identify the adapters and the two ROM scans. It tests VESA earlier.
The demo and the historical member determine the control flow here.
Separate bank and S3 variables and a preincrement in the Trident loop
recover the original ordering of the two far selectors on the stack.

The paired compiler audit measures 896 compiler instruction bytes and four
six-byte BIOS calls. Its far memory scan check accepts the two entries
into the immediate of TEST only in Watcom's full matching intrinsic.
The [ownership record](../tools/data/watcom-graphics-adapter-transfer.json)
traces 562 new instruction bytes and preserves 334 previously recovered
bytes. The focused fixtures exercise the complete detector with simulated ROM contents,
BIOS responses, writable or fixed VGA registers and transfer buffers.

### Extended graphics modes

The [Super VGA module](../src/runtime/graphics_extended_mode.c) matches both
initialized segments of Watcom 10.0a GRAPH.LIB member 54, `grsvgar`, before
linking. WCC386 10.5 emits 1,779 CODE bytes and 580 DATA bytes
with `/3r /s /orls /ms /r /bt=dos /fpc /zp1 /zl /zld /nt=graph_text /nm=grsvgar`.
The 10.0a compiler emitted wider comparisons in the tested variants.
The library identifies the matching object without proving which compiler
built it.

All 85 CODE fixups and 112 DATA fixups agree in location, target, frame,
width, addend and relative addressing. The first switch selects among
12 adapters. The second has six modes. The [binder](../tools/bind_extended_mode.py)
uses the two native tables at offsets 0 and 962. The initializer starts at
986. There is no prefix correction in the text-row object or image builder.

The [device records](../tools/graphics_svga.py) export five descriptors.
The mode numbers, page selectors and all 11 code entries stay private to
the translation unit. The 640 and 800 pixel paths share a tail with the
1,024 pixel routine. Its relocated call must name the same private page
setter in both the ordinary and marked object. The call uses a target frame,
a zero addend and a near return. Other switch groups retain their FLAT
frame requirements.

Compare the adapter cases and the VideoInt helper in the pinned Open Watcom
[mode routines](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/grsvga.c)
and [BIOS header](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/h/gbios.h).
Each original BIOS call saves BP across INT 10h. The marker report identifies
all 102 inline bytes and the [fixture](../tools/check_graphics_extended_mode.py)
uses a non-flat mode-info buffer to check the three word reads and cleanup.
The [banked mode](../tools/check_banked_mode.py) and [pixel](../tools/check_svga_pixels.py)
checks run the original image and the relocated module at distinct bases.

## Serial transmission and shutdown

[Polling](../src/network/startcom.c) and the [interrupt handler](../src/network/comhandler.c)
send resend requests before error reports, then consume the transmit ring.
Both paths use [Watcom byte output](../src/network/serport.h) for every
transmission. The two ESC1 loads in the polling path use different
registers for the port pointer. Empty register bindings preserve the
order of the volatile reads. The interrupt handler loads the receive
count through AL and acknowledges the PIC with both registers set to 0x20.

[Witchaven and TekWar](ADDITIONAL-BUILD-SOURCES.md#tekwar-and-witchaven)
share the Build `kinp` pragma. Substituting that definition leaves all five
network objects unchanged, including their fixups. The 16 reads match
complete IN instructions in the original MULTI member. Setup also calls
the external `inp` routine once. That call is outside the 16 inline sites.

The [transmit check](../tools/check_serial_output.py) runs the original and
both object placements with a busy UART, single-byte and FIFO transfers,
ring wrap and competing requests. It verifies 46 LE fields, the final PIC
acknowledgement and interrupt return with a foreign incoming DS.

The [shutdown routine](../src/fate/serial_shutdown.c) drains the transmit
queue before disabling interrupts. It sets the selected IRQ bit in the
primary PIC mask. If a UART is active, Watcom generates the two zero
writes to its interrupt-enable and modem-control registers using `outp`.
Only the one-byte PIC read remains inline.

The [shutdown check](../tools/check_serial_shutdown.py) runs the original
and relocated C object against an independent trace for 32 cases each.
It checks all eight IRQ bits, preservation of the other mask bits, zero
and nonzero queue depths, the UART flag, disabled interrupts during I/O
and re-enabling before the handler is removed. The queue stub advances
one entry per call. The long timeout path is covered by byte comparison.

## DOS service requests

The runtime uses byte and word arguments to select interrupt services.
For example, [seek](../src/runtime/seek_dos_descriptor.c) writes 42h to AH
and keeps the origin in AL. The [vector setter](../src/runtime/set_interrupt_vector.c)
passes the vector in CL for DOS/4G and in AL for DOS. It restores DS
on both exits. The [getter](../src/runtime/dos_interrupt_vectors.c)
receives ES:EBX. Watcom captures the selector in DX before restoring ES
and returns the offset in EAX.

The [service check](../tools/check_dos_services.py) binds twelve compiled
routines and verifies their bytes and LE targets before emulation. It
checks descriptor errors, the extender boundaries at 2 and 8, selector
restoration and graphics buffer contents on success and failure. It
checks all five [memory windows](../src/runtime/graphics_memory_windows.c)
with the low-memory flag clear and set. The [configuration copy](../src/runtime/get_video_configuration.c)
test starts ES at a different base from DS and checks all eleven words,
the destination pointer, both guard bytes and the saved registers.
The DOS/4G x87 case calls the compiled vector setter for interrupt 7. The
Windows case checks the debugger service sequence and the state address.
The [palette check](../tools/check_palette_upload.py) covers the DPMI
and DOS/4G real-mode register frames separately.

## DOS process dispatch

The 766 bytes of [spawnve](../src/runtime/spawn_process.c) at file offset
0x89687 contain 47 OMF fixups, including 11 absolute LE pointers. Watcom
10.5 stages the selector, base and extension outputs from right to left.
The local call aliases preserve the target register order while Watcom
pushes the remaining parameters. Assigning a five-byte suffix, including
the terminator, emits the original MOVSD and MOVSB at all three sites.

The [marker comparison](../tools/data/watcom-spawn-launch-transfer.json)
moves 38 bytes from inline assembly to C. Of the 54 remaining inline bytes,
34 enter and leave the adjusted frame, four reserve the optional stack
buffers, four set ES from DS and 12 stage and release shell arguments.
The first three shell arguments are compiler pushes. The four trailing
arguments stay on the stack across shell selection. One ADD releases all
seven after the call.

The [dispatcher fixture](../tools/check_spawn_process.py) runs the path
splitter, path composer, command-tail builder and launch wrappers. It
checks the argument vector at the nested shell call and the length byte
and carriage return at DOS exec. It also tests missing executables,
relative paths, failed batch probes and cleanup of heap and stack paths.
The fixture stops before running any child process.

## Near-heap growth

WCC386 10.5 compiles [nine heap routines](../src/runtime/near_heap_growth.c)
together with `/4r /ms /r /s /or /bt=dos /fpc /zl /zld /zp1 /nm=grownear /ol`.
The 1,439-byte CODE segment matches DOS Watcom 10.0a `CLIB3R.LIB` member 3,
including the four public and five local entries, 33 data references and
16 relative calls. The [replays](../tools/heap_fixture.py) bind and check
the entire object, covering release, resizing, allocation, growth and
extender dispatch. The library provides no bytes to the exact build.

The [exact placement](../tools/heap_growth_unit.py) retains 61 bytes
of earlier compiler-generated register transfers in seven ranges inside
four service wrappers. The new object supplies the other 1,378 bytes.
The audit checks complete functions, relocation targets and instruction
boundaries on both sides of each cut. This leaves 1,357 compiler bytes
and 82 inline service bytes, with no overlap. The [WMAKE front end](../experiments/conventional/README.md#source-built-heap)
links the entire object.

The historical member establishes the bytes. Later Open Watcom
[grownear.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/heap/c/grownear.c)
and [tinyio.h](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/watcom/h/tinyio.h)
corroborate the segment-limit and DOS, DPMI and CodeBuilder service sequences.
The recovered control flow follows the demo. In particular, the resize
path marks the largest free block as unknown before freeing a split tail.

The [break handler](../src/runtime/adjust_break.c) and [shared services](../src/runtime/rtbreak.h)
adapt [Deer-RE's program break](https://github.com/fgsfds/Deer-RE/tree/e82f4c099c3fed977e5de50074e8a3bf67bd05fd/src/runtime).
That code originated in Fate's earlier `adjust_break.c`. Fate needs byte
comparisons on the extender type and subtype, the unprefixed DS read
and the shared return sequence. Keep the full query status in EDI until
the sign test. Only DI passes to ES for the optional parent resize.

WCC386 produces `sbrk_` and `__brk_` together in 385 bytes, matching
DOS CLIB3R member 308 with 12 data references and four calls. The
[491-case replay](../tools/check_adjust_break.py) exercises both complete
entries. It checks the stack floor, page and paragraph rounding, DPMI
handle, parent and DS failures, errno, preserved registers and stack.
The exact build reuses the earlier 29-byte DPMI sequence, including
22 compiler bytes. It places the other 356 bytes from `sbrk386.obj`.
The resulting 326 compiler bytes and 59 inline bytes include each
instruction once. Open Watcom's [sbrk386.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/heap/c/sbrk386.c)
corroborates the DS read, selector query and resize helpers. Both
members now pass the CodeBuilder service number in C.

## When to keep assembly

Use the [component inventory](BINARY-DEPENDENCIES.md#component-inventory)
with a complete marker report. The README splits active standalone and
inline assembly, including their tables and alignment, into two groups.

- **ASM to keep** includes documented original assembly and the minimum
  inline instructions required for a defined, exact implementation. Examples include
  Build's rasterizer object, matching inline helpers from `PRAGMAS.H`
  and HMI assembler modules. The [short Build helpers](ADDITIONAL-BUILD-SOURCES.md#tekwar-and-witchaven)
  also reproduce the complete calling objects. Twenty-three [Watcom assembly members](BINARY-DEPENDENCIES.md#watcom-assembly-evidence)
  have corroborating source declarations. WASM reproduces eight whole
  objects, including four numeric conversions and both DOS search and
  error handling. The [inline helper check](#watcom-inline-helpers)
  covers the surviving parts of verified pragmas in 28 more members.
  Preserve the instructions, ABI and patchable operands in symbolic source.
- **ASM to reconstruct** is the open balance. Check runtime and SDK
  providers first. Prefer rebuilding verified source for matching libraries.
  Revisit C-origin functions in complete translation units. Leave
  unresolved bytes visible even when a compiler trial fails.

A hardware operation may require a small assembly boundary. That alone
does not establish how the surrounding function was written. A missed
compiler match is also insufficient evidence of original assembly.
Prefer completing the module or its native link over chasing isolated
register moves. The checkpoint recomputes both groups from active
ownership and checks the bundled preservation count against the audit.
Selected precompiled libraries are excluded from both groups.

### Network and video boundaries

The ten marked ranges below contain 26 bytes across five complete objects.
Twenty-four bytes perform hardware or CPU state operations. Two bytes
implement a C operation with the original 386 behavior. The inventory
records those two bytes separately from evidence of historical assembly.
None of the 26 bytes adds to the C total.

| Owner | Bytes kept | Evidence |
| --- | ---: | --- |
| IPX initialization, shutdown and socket changes | 14 | One `INT 2Fh` and six `INT 7Ah` instructions in [MULTI.OBJ](BUILD-SOURCE-REFERENCES.md#networking-and-packet-provenance). C supplies the registers and checks AL. |
| [Real-mode return](../src/network/simulateint.c) | 4 | Clear DF and read DS into AX after the DPMI call. Watcom generates the following two-byte load of ES. |
| [Cirrus detection](../src/runtime/graphics_adapter.c) | 6 | GRAPH member 50 saves BP, invokes `INT 10h` and restores BP at member offset `0x304`. |
| [Mode mask](../src/runtime/graphics_set_mode.c) | 2 | GRAPH member 51 shifts EDX by CL at offset `0x24`. The 386 uses only five count bits. |

The [network check](../tools/capstone_helpers.py) verifies the donor publics,
instruction boundaries, literal bytes and all 623 ordered fields in 8,928
bytes. The [segment fixture](../tools/check_network_segments.py) returns
with a dirty ES and DF. Reading ES instead of DS, skipping the clear
or skipping the final ES load each breaks the repair.

The [later Cirrus call](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/svgainfo.c#L219-L222)
is commented out. The 10.0a object sets AX to `0x12ff` and BX to `0x80`,
clears CX and DX, and accepts AX from 2 through `0x31`. All four
adapter calls share the same word arguments. The [fixture](../tools/check_graphics_adapter_override.py)
checks the register inputs, overwrites BP and observes the VESA fallback.

The [later C implementation](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/setmode.c#L100-L106)
clears bit 7 and shifts a one by the remaining count. For counts 32–127
that shift is undefined in 32-bit C. Using an unsigned one and masking
the count to 31 is defined, but changes the mask on DL or adds an AND.
Rotating one changes the opcode. Trials with 9.5b, 10.0a and 10.5
retained the two-byte shift helper. The [mode fixture](../tools/check_bios_display.py)
checks all 256 low bytes against primary, secondary and unsupported masks.
Revisit this helper if a defined expression reproduces the complete object.

The [complete mode member](../src/runtime/graphics_set_mode.c) now owns
both routines, the 18 masks and the no-clear flag. The former separate
mask table and the two zero bytes of the flag moved into its initialized
DATA. The [transfer](../tools/data/watcom-graphics-set-mode-transfer.json)
compares the fourteen remaining video and text routines in both ordinary
and marked builds. Their ordered fixups still agree after following the
renamed mode setter. The two moved routines retain the same 14 inline
bytes, including the two BIOS calls. This consolidation adds no C
instruction credit.

### Watcom inline helpers

The [site list](../tools/watcom_inline.py) records the historical member,
current object, helper start and caller lines. The [offline check](RESTORATION-WORKFLOW.md#historical-runtime-ownership)
uses Watcom 10.5 to assemble 45 instruction bodies from the first Open
Watcom revision. The probe replaces the calling conventions with empty
test wrappers. It never runs the instructions. The checker compares every
body with the 10.0a libraries and the demo, including parts already
generated from C. The complete 28 members cover 6,115 CODE bytes,
223 OMF fields and 154 LE sites.

| Scope | Helper sites | Bytes in complete helpers | Compiled from C | Retained inline |
| --- | ---: | ---: | ---: | ---: |
| DOS CLIB3R | 60 | 451 | 158 | 293 |
| GRAPH | 17 | 102 | 36 | 66 |
| Total | 77 | 553 | 194 | 359 |

The [DOS file helpers](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/watcom/h/tinyio.h#L1260-L1397)
include service selection, carry handling and the split seek result.
The four [write calls](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/handleio/c/write.c#L386-L427)
use the same `os_write` helper. The [string copy](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/string/c/strcpy.c#L43-L56)
matches both byte tests, both branches and the saved destination.
The two-byte `enable` member occurs elsewhere in the image. Three calls
from game input, network initialization and shutdown establish its entry
at raw `0x85a09` before the check accepts `STI`.

The [CGA](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/grcga.c#L108-L132)
paths share a color rotation. The [palette and transfer helpers](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/graphlib/c/fast256.c#L146-L205)
include the DPMI and Phar Lap branches. The [earlier Cirrus service](#network-and-video-boundaries) has separate
object evidence. Only `sub esp,eax` belongs to `__doalloca`.
The subsequent three-byte pointer stores in `write` and `scrollwr` remain
open for 10.5, even where one marker covers both operations. The optional
[9.5b compiler](EXACT-BUILD.md#optional-watcom-95b-runtime) emits both stores from C.

### Process library inline boundaries

The [process inventory](../tools/component_inventory.py) checks four
specific operations against their CLIB3R members, raw offsets, lengths and
instructions. The original 10.0a member 224 contains the 12-byte
[DOS switch-character query](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/process/c/_slashc.c)
and two two-byte stack adjustments. Watcom 10.5 `h/malloc.h` (SHA-256
`9d4b552237794772aedebad9266980e7af89c695d40544ca6db16597c3a6ad84`)
declares `__doalloca` with `sub esp,eax` and returns ESP. The
[launcher](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/process/c/spve.c)
uses two checked stack buffers. The 386 header supplies evidence for
the instructions, without identifying the compiler used for Fate.

Member 272 retains the nine-byte trap, jump and WVIDEO signature in
[the debugger call](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/watcom/h/enterdb.h).
The [runtime declaration](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/startup/c/enterdb.c)
uses a far argument. The compiler emits the two pushes and stack cleanup.
The 25 retained bytes stay in the inline assembly count.

## Inline assembly audit

See [current attribution](C-RESTORATION-PROGRESS.md) for the measured split
between C instructions, compiler tables, inline assembly, standalone
assembly, precompiled libraries and any unattributed bytes. The saved
marker file measures the raw objects. Both exact profiles build all
CODE from source. The [optional library comparison](EXACT-BUILD.md#watcom-105-without-precompiled-code)
can replace standalone assembly ranges. Count those bytes as precompiled
only for that comparison. The compiler instruction total is unchanged.

Start with a successful exact build and its fresh `c.json` and `assembly.json`.
Run with Capstone on Python's import path and use the pinned DOSBox executable.

```powershell
python tools/stage_watcom_markers.py work/restoration-build work/inline-audit --dosbox <DOSBox.exe> --batch-size 128
python tools/report_watcom_markers.py work/restoration-build work/inline-audit work/inline-audit.json
```

For subsequent audits, choose a fresh output directory and add
`--reuse-from work/inline-audit` to the batched stage. Use the previous
retry directory for a retry stage. Reuse requires a completed local build
and a matching `marker-cache.json` receipt. The driver checks DOSBox,
compiler, runner, configuration, flags, instrumented sources, transitive
includes and both output digests. It records both spellings of a staged C
include when the same graph uses its registered DOS alias. Ambiguous
basenames, missing dependencies and damaged pairs force a recompile.
An unchanged stage can reuse all outputs without starting DOSBox.
Omit `--reuse-from` for a fresh build. The complete
`count.bat` plan stays in the directory and the comparison always runs
against the current production objects. These marked objects are for
measurement only.

During exploration, add `--incremental` to `report_watcom_markers.py` to
reuse unchanged object comparisons in the build directory. Every slice
still checks its placement and current diagnostic log. Marker compilation
has a separate `--reuse-from` option. Recompute the final report without
`--incremental` and check the inventory against the verified image.

The first command compiles a disposable source copy with markers around
instruction-emitting Watcom auxiliaries. The report counts original bytes
after checking aligned instructions, branch targets, and relocation operands
against the marked objects. Watcom switch dispatches also require matching
table targets in their original order. Unsupported routines and non-routine CODE spans
remain unattributed in the raw report. The published totals separate verified
compiler tables from unresolved instruction bytes. The production link uses
the original objects.

For small-model graphics, verify both packed tables and their dispatch
targets against the enclosing CODE segment. Keep table bytes outside
the routine totals. A standalone CS or DS override can prefix a diagnostic
end marker. Count only the prefix byte when the full memory instruction,
remaining instructions and all OMF fields match. A control transfer or
another marker in this case leaves the measurement unresolved.

The default markers can merge at shared branch joins. If the report lists
conflicting or unbalanced markers, retry those objects with distinct
end markers and add the retry directory to the report.

```powershell
python tools/stage_watcom_markers.py work/restoration-build work/inline-retry --dosbox <DOSBox.exe> --batch-size 96 --retry-report work/inline-audit.json
python tools/report_watcom_markers.py work/restoration-build work/inline-audit work/inline-final.json --retry-marker-dir work/inline-retry
```

The retry also separates two pairs of repeated graphics helpers. The
diagnostic marker suffixes keep Watcom from folding their tails after
instrumentation. The ordinary source, flags and linked objects stay the
same. The two planar step callbacks have an inline length byte before
the actual entry, which is independently referenced by eight device
tables per callback. Count the byte and the five-byte rotate and carry
sequence as inline. The compiler supplies the return.

For literal short jumps in the heap and planar code, the marker and
ordinary encodings must agree. The audit rebinds every placement, checks
the original LE targets and decodes the displacement at the linked
address. The target must be an instruction boundary in a registered,
hash-verified C or assembly span. Compiler branches to an adjacent entry
must still reach the exact ends of both diagnostic and ordinary publics.
The audit does not rewrite these branches.

The encounter caller starts after a 160-byte literal pool. Its two markers
shift four branch displacements and later OMF fields. The ordinary context
retains its complete production guards. The diagnostic context independently
pins the instrumented public and fixup records, checks the same literal
prefix and both local references, then uses the normal instruction, branch
and relocation comparison. One complete six-byte invocation lies inside
the 289-byte loop placement.

A placement may cover part of an inline invocation only when both ends
fall on instruction boundaries. In the runtime cases the complete public
and its OMF records are pinned, and the ordinary bytes and fixups are
checked at every placement. A failed check leaves the extent unmeasured.
The raw report groups compiler tables and alignment with unmeasured
instructions. Use its separate `unknown_bytes` and `non_routine_code_bytes`
totals when interpreting the published counts.
