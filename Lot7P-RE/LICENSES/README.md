# Historical source attribution

`src/c/radix_value.c` adapts the `radix_value` helper and
`src/c/string_to_integer.c` adapts the `_stol` helper from Open Watcom's
`bld/clib/convert/c/strtol.c`, retaining its Sybase copyright and license notice.
`src/c/integer_wrappers.c` adapts its signed and unsigned conversion wrappers.
The source is pinned to revision
[`6b9cb4438959d845a2b4dd4bf19f7908ecd608e9`](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/clib/convert/c/strtol.c).

The accompanying [Sybase Open Watcom Public License version 1.0](Sybase-Open-Watcom-1.0.txt)
is reproduced from the upstream
[`license.txt` at revision b97dd4e41d5565caf7a114202961235caa070836](https://github.com/open-watcom/open-watcom-v2/blob/b97dd4e41d5565caf7a114202961235caa070836/license.txt).

Adaptations made on 2026-12-02: the restored helpers expose Lot7P public names, use
explicit external register contracts, omit unrelated conversion code and
headers, and have updated source descriptions. The radix helper takes an
unsigned byte and calls the separately restored ASCII lowercase routine.
Its digit ranges and invalid-digit sentinel retain the historical behavior.
The integer parser takes a character string and optional end-pointer slot,
uses the wrapped character-table index, and retains Lot7P's unsigned
previous-value overflow check. The newer upstream threshold-table check is
omitted. Error codes, limits and external declarations follow the pinned
32-bit Lot7P ABI. The two conversion wrappers forward three register arguments
and select mode zero or one; their signed conversion is pinned to the original
32-bit implementation. Git history records the modifications.

This notice identifies that source's provenance; it does not assign this license
to unrelated repository files.

## Apogee DMA routines

`src/c/dma_validate_channel.c` adapts `DMA_VerifyChannel` from James R. Dose's
Apogee `DMA.C`, pinned to
[`icculus/duke3d` revision f5145b2a745853fede7635d1a1704e69578809ea](https://github.com/icculus/duke3d/blob/f5145b2a745853fede7635d1a1704e69578809ea/source/audiolib/dma.c).
It retains the 1994 James R. Dose and 1994-1995 Apogee copyright notices and
GPL-2.0-or-later terms. [GPL version 2](GPL-2.0.txt) is reproduced from that
revision's [LICENSE.txt](https://github.com/icculus/duke3d/blob/f5145b2a745853fede7635d1a1704e69578809ea/LICENSE.txt).

Modified on 2026-12-02: the standalone adaptation uses Lot7P public names,
explicit fixed error values, a volatile error sink and the compatible existing
32-byte unsigned-long descriptor type. It keeps the complete signed range
check, status/error flow and unconditional error publication. Compile-time ABI
checks and an unplaced companion support exact qualification. This provenance
notice identifies the adapted validator; it does not assign its license to
unrelated repository files. The full historical reference is retained with
its notices under ignored research work.

`src/c/dma_error_message.c` also adapts `DMA_ErrorString` from the same pinned
source under the same GPL-2.0-or-later terms and copyright notices. Modified on
2026-12-02: the standalone routine uses Lot7P names, external message arrays
and volatile cached error state, while preserving the recursive switch. Its
compiler-generated jump table remains CODE data; its interior entry, internal
relocations, padding and unplaced companion are qualified separately.

[`src/c/dma_ports.c`](../src/c/dma_ports.c) adapts `DMA_SetupTransfer`,
`DMA_GetCurrentPos` and `DMA_GetTransferCount` from the same Apogee source,
also preserved in [LameDuke DMA.C](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/dma.c).
On 2026-12-29 the adaptation fixed the mode to Lot7P's auto-initialized
read, used the shared descriptors, and made the length adjustment wrap
at 32 bits. [EPB's port declarations and arithmetic](https://github.com/fgsfds/EPB-RE/blob/e6f0e8fc3304e80f2119339dda911c621316aea6/src/audio/dma.c)
provided a comparison.

## MPU-401 MIDI output

[The MPU-401 driver](../src/c/mpu401.c) adapts Apogee's MPU401.C by
James R. Dose (January 1, 1994) from the Deer audio sources. It retains
the Apogee notices and [GPL-2.0-or-later terms](GPL-2.0.txt). Lot7P uses
its own port and delay storage, command-line lookup and callback order.
The driver contains no music data.

## Sound Blaster error messages

[The driver error switch](../src/c/blaster_message.c) follows the recovered
Lot7P dispatch and the [DMA error routine](../src/c/dma_error_message.c).
It uses the same Apogee and James R. Dose notices and GPL-2.0-or-later
terms. The messages remain in the game's shared DATA.

## Apogee sound-effect manager

[Error lookup](../src/c/fx_error_message.c), [device detection](../src/c/detect_fx_device.c), [initialization](../src/c/fx_operation_00.c),
[callback setup](../src/c/fx_operation_02.c), [pitch](../src/c/fx_operation_06.c),
[VOC playback](../src/c/fx_operation_07.c) and [3D VOC playback](../src/c/fx_operation_08.c)
adapt the corresponding routines in [LameDuke FX_MAN.C](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/fx_man.c).
[FM callback installation](../src/c/configure_music_callbacks_0.c) and
[music shutdown](../src/c/stop_music_device.c) adapt `MUSIC_InitFM` and
`MUSIC_Shutdown` from [LameDuke MUSIC.C](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/music.c).
The 2026-12-29 changes restore Lot7P's device numbers, driver signatures,
error paths, unsigned distance arithmetic, callback slots and fade handling.
Copyright (C) 1994 James R. Dose. All Rights Reserved.
Copyright (C) 1994-1995 Apogee Software, Ltd.
These files retain the [GPL version 2](GPL-2.0.txt) or later terms
and warranty disclaimer.

## Apogee MIDI track readers

[The track readers](../src/c/midi_tracks.c) adapt `_MIDI_ReadNumber`,
`_MIDI_ReadDelta` and `_MIDI_ResetTracks` from
[Deer's MIDI.C](https://github.com/fgsfds/Deer-RE/blob/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio/midi.c)
and its [event macro](https://github.com/fgsfds/Deer-RE/blob/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio/_midi.h).
Modified on 2026-12-29 for the earlier linked track format, unsigned shift
arithmetic and Lot7P's public names. Copyright (C) 1994 James R. Dose.
All Rights Reserved. Copyright (C) 1994-1995 Apogee Software, Ltd.
Distributed under the [GPL version 2](GPL-2.0.txt) or later, without warranty.

## Apogee audio lists

[`src/c/audio_list.c`](../src/c/audio_list.c) adapts `LL_AddNode` and
`LL_RemoveNode` from [LameDuke LL_MAN.C](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/ll_man.c).
The 2026-12-29 changes use Lot7P's packed pointer slots and public names.
Both this module and the DMA port routines retain the 1994 James R. Dose
and 1994-1995 Apogee Software, Ltd. notices and the GPL-2.0-or-later terms.
See [GPL version 2](GPL-2.0.txt).

## Apogee pitch conversion

[`src/c/pitch.c`](../src/c/pitch.c) adapts James R. Dose's `PITCH_Init` and
`PITCH_GetScale` from [Apogee PITCH.C](https://github.com/icculus/duke3d/blob/f5145b2a745853fede7635d1a1704e69578809ea/source/audiolib/pitch.c).
The [LameDuke reconstruction](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/pitch.c)
provides the active table-generation loop and fixed-point formula.
Copyright (C) 1993 James R. Dose. All Rights Reserved.
Copyright (C) 1994-1995 Apogee Software, Ltd.
The adaptation retains the GPL-2.0-or-later terms and warranty disclaimer.
See [GPL version 2](GPL-2.0.txt).

Modified on 2026-12-29 to use Lot7P's shared table and readiness flag,
Watcom's intrinsic power operation, and explicit wrapping subtraction.
Two shifts preserve x86 count masking for pitches outside the usual range.

## Gravis UltraSound

[LameDuke's NEWGF1.H](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/newgf1.h)
confirms the digital playback callback signature, its four event values,
the arguments to `gf1_play_next_buffer` and the four-layer patch layout.
The reset, refill, timer, queue and stereo routines follow Lot7P's own
code. The unloader in `src/c/unload_patch.c` adapts
[Deer's GF1PATCH](https://github.com/fgsfds/Deer-RE/blob/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/audio/gf1patch.c).
No Gravis library or header is required to build them.

The note driver routines and `src/c/gf1note.h` adapt the packed voice,
layer and channel types and control flow in Deer's
[GF1NOTE](https://github.com/fgsfds/Deer-RE/blob/200c3d4fbae04ed40184060c10b39ac1529376f7/src/audio/gf1note.c)
and [GF1ABI](https://github.com/fgsfds/Deer-RE/blob/200c3d4fbae04ed40184060c10b39ac1529376f7/src/audio/gf1abi.h).
Lot7P uses its own startup and callback records, separate Watcom
optimization settings, and its own pitch interpolation and port bindings.

The card detector in `src/c/gf1_detect_card.c` adapts
[Deer’s GF1DETCT reconstruction](https://github.com/fgsfds/Deer-RE/blob/687504c1d26d68109ce58077b62b498d2ba7c6f7/src/audio/gf1detct.c).
`src/c/make_physical_address.c` and `src/c/gf1_set_address.c` adapt
[its GF1ADDR routines](https://github.com/fgsfds/Deer-RE/blob/687504c1d26d68109ce58077b62b498d2ba7c6f7/src/audio/gf1addr.c).
These are reconstructions of the Gravis members of Deer's `AUDIO_WF.LIB`.
Lot7P uses its own port functions, interrupt guards and voice state.
The voice settings, channel pairing, frequency calculation and repeated
register writes follow Lot7P's instructions. The packed records in
`src/c/gfvoice.h` preserve the 221-byte stride and the 15 buffer slots
used by the driver. Count three inline bytes on entry to a guarded
section and two at each restore.
The [playback entry](../src/c/play_digital.c) adapts
[Deer's DIGITAL member](../../Deer-RE/src/audio/digital.c). It retains
Lot7P's packed partner index and ramp byte, both stop callbacks and
the release of the first voice when stereo allocation fails.
`src/c/stop_voice.c` also keeps the two instructions that save and
restore DS around the user callback. The start and volume paths use
register constraints that generate no additional instructions.

`src/c/gf1_timers.c` adapts [TIMER](https://github.com/fgsfds/Deer-RE/blob/dbf5837c7dfa2ed55008d4f0fb63325a7fc33b8b/src/audio/timer.c).
`src/c/gf1_update_waveform.c` adapts [GF1WAVE](https://github.com/fgsfds/Deer-RE/blob/dbf5837c7dfa2ed55008d4f0fb63325a7fc33b8b/src/audio/gf1wave.c)
and the [packed waveform record](https://github.com/fgsfds/Deer-RE/blob/dbf5837c7dfa2ed55008d4f0fb63325a7fc33b8b/src/audio/gf1abi.h)
from the same Deer driver. Lot7P passes a 32-bit handler address and
indexes its rate table by voice count, including 14 leading zero words.

`src/c/read_ultrasnd.c` adapts [Deer's GF1UTILS parser](https://github.com/fgsfds/Deer-RE/blob/4bebeaf091367e32268d7fcdf5a1e346a8cf5eff/src/audio/gf1utils.c)
and [configuration record](https://github.com/fgsfds/Deer-RE/blob/4bebeaf091367e32268d7fcdf5a1e346a8cf5eff/src/audio/gf1abi.h).
`src/c/gf1_voice_init.c` adapts the initializer in [GF1VOICE](https://github.com/fgsfds/Deer-RE/blob/4bebeaf091367e32268d7fcdf5a1e346a8cf5eff/src/audio/gf1voice.c).
Lot7P's voice initializer and priority adjustment share the 12-byte slot
declaration in `src/c/gfslots.h`.

`src/c/start_dram_transfer.c`, `src/c/transfer_voice_data.c` and
`src/c/voice_startup_callback.c` adapt
[Deer's Gravis DMA transfer routines](https://github.com/fgsfds/Deer-RE/blob/c6c71caae35abe4f4d5abe242a615ca82553366b/src/audio/gf1dma.c).
`src/c/gf1xfer.h` shares the packed record with the stop routine.
Lot7P retains its own call order, typed port wrappers and compiler
constraints for page counts and unaligned transfers.

The transfer count in `src/c/gf1_dma.c`, patch reader in
`src/c/patch_file_read.c` and vector handlers in `src/c/gf1_irq.c` adapt
[Deer's Gravis OS routines](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/audio/os.c).
`src/c/upload_voice_data.c` adapts the sample transfer loop from
[Deer's GF1DRAM](https://github.com/fgsfds/Deer-RE/blob/4342727af8999085d08d9c581131383410490bab/src/audio/gf1dram.c).
Lot7P uses its own far vector wrappers, port interfaces and register
constraints. The count reader wraps to 16 bits before doubling the
word count.

`src/c/gf1_memory.c` adapts the allocator and bank queries from
[Deer's GF1MEM](https://github.com/fgsfds/Deer-RE/blob/4342727af8999085d08d9c581131383410490bab/src/audio/gf1mem.c).
The interrupt declarations in `src/c/gf1irq.h` follow its
[driver interface](https://github.com/fgsfds/Deer-RE/blob/4342727af8999085d08d9c581131383410490bab/src/audio/gf1drv.h).
Lot7P uses its own block transfer routines, loop tests and register
constraints. All four allocation, release and query paths preserve
the original interrupt guards, including three exits from allocation.

The driver load, unload, card setup, vector installation, interrupt
clearing, interface, ramp-down and reset routines adapt
[Deer's GF1INIT](https://github.com/fgsfds/Deer-RE/blob/e679ca2bba12d7a3b322bd258971bed47b257951/src/audio/gf1init.c).
Lot7P passes the input selector through a 32-bit stack argument,
uses its own interrupt service addresses and preserves the requested
voice count while resetting all 32 voices. The loader shares the
ULTRASND record in `src/c/gf1cfg.h` with the parser.

`src/c/gf1_irq_service.c` and `src/c/midi_irq_service.c` adapt both entries in
[Deer's GF1WISR](https://github.com/fgsfds/Deer-RE/blob/e679ca2bba12d7a3b322bd258971bed47b257951/src/audio/gf1wisr.c).
The GF1 entry uses the voice critical depth and defers nested requests on bit 1.
The MIDI entry keeps its nesting counter in shared initialized data and
dispatches through callback words 9 and 10. Watcom generates the
interrupt frame and the call to `__GETDS`.

The callback types in `src/c/process_interrupt.c` were compared with
[Deer's Gravis interface](https://github.com/fgsfds/Deer-RE/blob/c26725f0ff416c89e51a3a41d1f30256384d301d/src/audio/gf1drv.h).
Lot7P's dispatcher uses its own DMA and timer controls and independent
wave and volume request masks. The shared critical exit in
`src/game/gfleave.inc` retains the original hand assembly.

[Deer's GF1INIT2](https://github.com/fgsfds/Deer-RE/blob/02bc147e1edaac866eafc38a15d29cb322387655/src/audio/gf1init2.asm)
and [GF1SEM](https://github.com/fgsfds/Deer-RE/blob/02bc147e1edaac866eafc38a15d29cb322387655/src/audio/gf1sem.asm)
identify the original assembly port delay, 13-word relocation loop and
interrupt guards. Lot7P retains its short branches, padding, 16-bit flags
and register encodings. The port routines and conditional entry share
their existing Lot7P instructions between NASM and WASM.

## Build engine

`src/c/clip_move.c` and `src/c/clip_trace.c` adapt Ken Silverman's
`clipmove`, `keepaway` and `raytrace` from
[LameDuke ENGINE.C](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C).
Lot7P uses four parallel endpoint arrays, explicit 32-bit wrapping
arithmetic and shared returns in the renderer and tag search. Sliding
uses the table square root and two signed divisions by the wall length.
See the [Build source license](../BUILDLIC.TXT).

`src/c/tile_animation_offset.c` adapts Ken Silverman's `animateoffs` from
[engine.c at f3dce0a](https://github.com/icculus/buildengine/blob/f3dce0a10bff90e1ed5cf8ec186b3731237a86da/engine.c).
The variant in [Fate-RE](https://github.com/fgsfds/Fate-RE/blob/013e1470d6ab0e11d2302f23df760d5a6316d065/src/engine/animateoffs.c)
uses the later two-argument ABI. Lot7P takes one signed tile index and uses
its own state declarations. The [Build source license](../BUILDLIC.TXT)
accompanies the code.

`src/c/draw_vga_line.c` adapts the planar spans and register contracts
from [Fate's line drawer](https://github.com/fgsfds/Fate-RE/blob/a4192fe66d6fe329aeaa7f7b6aaaacf53d4e5ca1/src/engine/drawline16.c).
Lot7P clips the endpoints in a different order, uses separate byte writes
for the VGA mask and shares its stack return with the box test.

`src/c/draw_map_grid.c` follows [Fate's Build grid](https://github.com/fgsfds/Fate-RE/blob/2cac815ce213741c28f7068cbb56d2aef6d94343/src/engine/draw2dgrid.c).
Compare [Deer's latch and column writes](https://github.com/fgsfds/Deer-RE/blob/5cba31cb65b3833418f3b5232dfbcb17e5623c56/src/draw2dgrid.c).
Lot7P computes each mask by shifting and uses the variable-count
fixed-point multiply. The viewport and planar mode setters follow the
Lot7P code and early map layout.

`src/c/draw_planar_text.c` adapts [Fate's printext16](https://github.com/fgsfds/Fate-RE/blob/6b66d83f7f4e376914aa8a94d35ba25a63e02d86/src/engine/print_text_16.c)
to the early shift-based mask, VGA aperture and message wrapper. Compare
[its screen text](https://github.com/fgsfds/Fate-RE/blob/6b66d83f7f4e376914aa8a94d35ba25a63e02d86/src/engine/draw_screen_text.c)
with `src/c/screen_text_and_projection.c`. Lot7P draws each row from
left to right and selects the write plane for each visible pixel.

The visibility walk in `src/c/can_see.c` seeds both sectors and tests
both vertical openings. Compare [Fate's later cansee](https://github.com/fgsfds/Fate-RE/blob/6b66d83f7f4e376914aa8a94d35ba25a63e02d86/src/engine/cansee.c).
The visibility, hitscan and tag walks call the same segment test in
`src/c/intersect_segments.c`. This follows Lot7P's own mode and Z
interpolation rules and uses the arithmetic helpers from `src/c/clip_trace.c`.

The PCX writer in `src/c/screen_capture.c` uses Lot7P's four-plane reader,
256-byte output buffer and filename counter. References include
[Fate's PCX writer](https://github.com/fgsfds/Fate-RE/blob/6b66d83f7f4e376914aa8a94d35ba25a63e02d86/src/engine/screencapture.c)
and [Deer's Build engine](https://github.com/fgsfds/Deer-RE/blob/5cba31cb65b3833418f3b5232dfbcb17e5623c56/src/build/engine.c).
`src/c/draw_number.c` and `src/c/draw_atlas_text.c` follow Lot7P's own
tile format. The latter uses the `drawpixel` and `mul5` helpers from
[Build PRAGMAS.H](https://github.com/fgsfds/Deer-RE/blob/5cba31cb65b3833418f3b5232dfbcb17e5623c56/src/build/pragmas.h).

The adjacent-sector query in `src/c/neighbor_height.c` follows Lot7P's
own signed index loop, 32-byte records and register convention. For
comparison, the later Build implementations in
[Fate](https://github.com/fgsfds/Fate-RE/blob/013e1470d6ab0e11d2302f23df760d5a6316d065/src/engine/neighbor_height.c)
and [Deer](https://github.com/fgsfds/Deer-RE/blob/e47e477/src/nextsectorneighborz.c)
walk a wall pointer and use a different record layout.

`src/c/sprite_lists.c` adapts Ken Silverman's Build list management using
[Fate's reset](https://github.com/fgsfds/Fate-RE/blob/412bd521c85e1e57367fd61d6f3aaefb374c1004/src/engine/initspritelists.c),
[insertion](https://github.com/fgsfds/Fate-RE/blob/412bd521c85e1e57367fd61d6f3aaefb374c1004/src/engine/spriteinsert.c),
[removal](https://github.com/fgsfds/Fate-RE/blob/412bd521c85e1e57367fd61d6f3aaefb374c1004/src/engine/spritelists.c)
and [change routines](https://github.com/fgsfds/Fate-RE/blob/412bd521c85e1e57367fd61d6f3aaefb374c1004/src/engine/spritechange.c).
[Deer's unlink routine](https://github.com/fgsfds/Deer-RE/blob/e6ace45a595e4212fcb65061ca8557833d06dceb/src/deletespritesect.c)
also confirms the order of the free-list updates. Lot7P uses 40-byte
records, a shared exit for the reset and a negative result when the
requested list is unchanged. The source carries the required notices.

For `src/c/load_map_file.c` and `src/c/save_map_file.c`, the record order
and sprite-chain walks were compared with Deer's
[loadboard](https://github.com/fgsfds/Deer-RE/blob/c26725f0ff416c89e51a3a41d1f30256384d301d/src/loadboard.c)
and [saveboard](https://github.com/fgsfds/Deer-RE/blob/c26725f0ff416c89e51a3a41d1f30256384d301d/src/saveboard.c),
based on Ken Silverman's `ENGINE.C`. Lot7P uses version 4, 32-byte sectors
and walls, and 40-byte sprites. Its separate `src/c/load_map.c` reads
from the game's indexed map archive.

Three early Build routines use [Fate's engine at 58b153f](https://github.com/fgsfds/Fate-RE/tree/58b153fbc338bfddf0701803d8a5b050b540335a/src/engine)
as a reference. `src/c/tile_copy.c` adapts `copytilepiece.c` (originally
`vanilla_duke3D` revision `05ba48edb2da5b3256736039b03a853e1ea0ceef`,
`SRC/ENGINE.C` lines 2793–2828) to the early art cache. `src/c/drag_point.c`
adapts `dragpoint.c` to the 4,096-wall walk and Lot7P's predecessor search.
`src/c/sprite_movement.c` uses `sprite_position.c` for the position setter.
The adjacent movement entry follows Lot7P's own scaling, clipping and
collision logic.

`src/c/sector_and_input.c` adapts `updatesector.c`, `rotatepoint.c`,
`getmousevalues.c` and `printscreeninterrupt.c` from
[Fate's Build sources](https://github.com/fgsfds/Fate-RE/tree/eb4acfb19ebfb9188fc0f7f271eb41546409b935/src/engine).
[Deer's sector search](https://github.com/fgsfds/Deer-RE/blob/15612f8f2ae1f37f75846cf75402ae90e4c0d12b/src/updatesector.c)
also informed the comparison. Lot7P reads the hinted wall range even
when the initial sector test fails and shifts each rotation product
separately. The four fixed-point operations and the DOS and BIOS calls
contribute 43 inline assembly bytes per image.

[Deer's loadtile.c](https://github.com/fgsfds/Deer-RE/blob/15612f8f2ae1f37f75846cf75402ae90e4c0d12b/src/loadtile.c)
informed `src/c/load_tile.c`. Lot7P keeps separate lengths and file
offsets for 4,096 tiles. It uses a negative cache entry to request space
and performs an absolute DOS seek before reading the tile.

The final entry in `src/c/tile_cache.c` adapts the dimension checks
and logarithm loops in
[Deer's allocatepermanenttile.c](https://github.com/fgsfds/Deer-RE/blob/15612f8f2ae1f37f75846cf75402ae90e4c0d12b/src/allocatepermanenttile.c).
Lot7P reserves space at the end of the cache, leaves at least 256 KiB
for temporary tiles and returns -1 on failure. The two other entries
implement its own circular queue and invalidation rules.

The archive initialization loop follows
[Deer's loadpics.c](https://github.com/fgsfds/Deer-RE/blob/15612f8f2ae1f37f75846cf75402ae90e4c0d12b/src/loadpics.c)
with Lot7P's per-archive ranges and tile lengths. The frame release in
`src/c/initialize_art.c` follows the register convention in
[Fate's cansee.c](https://github.com/fgsfds/Fate-RE/blob/eb4acfb19ebfb9188fc0f7f271eb41546409b935/src/engine/cansee.c).
It accounts for four inline bytes before the external jump. The serial
installer uses another two bytes for its code segment selector.

The multiplayer modules were checked against Fate's Build-derived
[interrupt bridge](https://github.com/fgsfds/Fate-RE/blob/2d32c8b06ab23e5c8edf1a5d2196b37668d518a5/src/network/simulateint.c),
[peer controls](https://github.com/fgsfds/Fate-RE/blob/2d32c8b06ab23e5c8edf1a5d2196b37668d518a5/src/network/netctrl.c)
and [connection setup](https://github.com/fgsfds/Fate-RE/blob/2d32c8b06ab23e5c8edf1a5d2196b37668d518a5/src/network/netinitconnection.c).
`src/c/dos_memory_and_interrupt.c` uses Lot7P's own DPMI calling convention.
`src/c/control_packets.c` and `src/c/ipx_nodes.c` use one-byte peer IDs
and a node-to-slot table. `src/c/prepare_serial_buffers.c` and
`src/c/serial_init_and_ipx_shutdown.c` restore the DOS buffer offsets,
UART setup and IPX timer handling from Lot7P.

For `src/c/ipx_init.c`, `src/c/serial_shutdown.c`,
`src/c/ipx_and_serial_send.c` and `src/c/send_game_packet.c`, references
include Fate's Build-derived [IPX context](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/network/ipxctx.c),
[IPX sender](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/network/netsend.c),
[UART shutdown](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/fate/serial_shutdown.c),
[serial escaping](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/network/comsend.c)
and [packet sender](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/network/sendpacket.c).
Lot7P uses a 4 KiB transmit ring, escape bytes 81h and 7Eh, a 64-entry
history and fixed IPX socket 4949h. Its address tables, receive callback
and real-mode service routine follow the Lot7P executables.

The UART loop in `src/c/communications_interrupts.c` uses
[Fate's Build-derived serial handler](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/network/comhandler.c)
as a reference. The 4 KiB receive ring, IPX header length and common
interrupt return follow Lot7P. The adjacent ART and clock routines
locate `src/c/report_profile.c` and its ten counters in Lot7P.

The bank calculation in `src/c/set_vesa_mode.c` was checked against
[Fate's VBE mode selector](https://github.com/fgsfds/Fate-RE/blob/06b24f05cb0b7defd6be09833893031b1ee6765a/src/runtime/graphics_extended_mode.c).
Lot7P queries the BIOS through its own DPMI block and computes the shift
before setting the mode. The VGA timings in `src/c/setup_copy_display.c`
and the vector, network and cache cleanup in `src/c/engine_shutdown.c`
follow Lot7P's Build routines.

[Fate's sector clipping](https://github.com/fgsfds/Fate-RE/blob/cc758f5dfcd467992a98b9f2b06b27e9822d451e/src/engine/scansector_clipping.c)
helped identify the projection and rounding in `src/c/project_wall_span.c`.
Lot7P uses its own portal admission test and the table lookup from
`src/c/angle_and_sqrt.c`. It stores the original view coordinates
alongside the clipped depths.

[Fate's drawrooms](https://github.com/fgsfds/Fate-RE/blob/cc758f5dfcd467992a98b9f2b06b27e9822d451e/src/engine/drawrooms.c)
helped identify Ken Silverman's two-pass wall ordering and automap
updates in `src/c/draw_rooms.c`. Lot7P compares the returned group
number, calls separate surface and portal renderers and uses the
bracket keys to adjust the stereo view.

[Fate's frame presenter](https://github.com/fgsfds/Fate-RE/blob/59df3ddd31325e1bf59b1d59d17e5768def93d81/src/engine/nextpage.c)
and [Deer's Build pragmas](https://github.com/fgsfds/Deer-RE/blob/a16987e91f897fe9a07352d69e21fcd31fed91a3/src/build/pragmas.h)
helped identify the copy path and register conventions. Lot7P supplies
the 200-line setup, retrace timing and two plane passes in
`setup_display.c`, `measure_retrace.c` and `copy_display_buffer.c`.

The untinted column loop in `src/c/remap_palette.c` adapts Ken Silverman's
[makepalookup](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/makepalookup.c).
[Fate's palette loader](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/load_palette.c)
helped identify the table and renderer calls in `src/c/load_palette.c`.
Lot7P infers the shade count from the file length, can reserve memory
from the tile cache and mirrors a packed triangle of color pairs.

`src/c/angle_and_sqrt.c` adapts Ken Silverman's
[getangle](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/getangle.c)
and compares the [ksqrt lookup](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/ksqrt.c)
with Lot7P's [renderer macro](../src/game/table_sqrt.inc). Lot7P reads
unscaled angles and uses 32-bit table entries with ten fractional bits.
The Newton iteration builds that table in `src/c/initialize_engine_tables.c`.
[Fate's loadtables](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/loadtables.c)
helped identify the table and font reads. The planar and linear column
loops in `src/c/draw_translucent_pass.c` follow Lot7P's own dispatch
order. Compare [Fate's transmaskwallscan](https://github.com/fgsfds/Fate-RE/blob/57e5fffad69795465934406c68d52e551720e010/src/engine/transmaskwallscan.c).

## Watcom math runtime

The error record and dispatchers in `src/c/matherr.h`,
`src/c/math_error_dispatch.c` and `src/c/runtime_math_error_callback.c`
adapt the recovered [Deer math dispatcher](https://github.com/fgsfds/Deer-RE/blob/d3b24b838e0e95dba66b226ebfe33eec83cb61c1/src/runtime/math2err.c),
[error declarations](https://github.com/fgsfds/Deer-RE/blob/d3b24b838e0e95dba66b226ebfe33eec83cb61c1/src/runtime/rterror.h)
and [diagnostics](https://github.com/fgsfds/Deer-RE/blob/d3b24b838e0e95dba66b226ebfe33eec83cb61c1/src/runtime/_matherr.c).
Lot7P's Watcom 9.01 has 21 function names and uses the third packed stream
directly. The two stack entries follow Lot7P's x87 callers.

`src/c/runtime_binary64_helpers.c` uses the classification logic from
[Deer's nan_inf.c](https://github.com/fgsfds/Deer-RE/blob/d3b24b838e0e95dba66b226ebfe33eec83cb61c1/src/runtime/nan_inf.c).
[Deer's fpow10.c](https://github.com/fgsfds/Deer-RE/blob/d3b24b838e0e95dba66b226ebfe33eec83cb61c1/src/runtime/fpow10.c)
confirms the eight decimal factors. Lot7P writes four-byte tokens, receives
its floating arguments on the stack and reads ten-byte scale records.

## Decimal conversion

The formatter, parser, stream writer and errno entries adapt recovered
Watcom source in Deer-RE at [f9653d8](https://github.com/fgsfds/Deer-RE/tree/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime).
The closest counterparts are [efgfmt.c](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/efgfmt.c),
[strtod.c](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/strtod.c), [fputs.c](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/fputs.c) and
[seterrno.c](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/seterrno.c). Lot7P returns the formatted pointer in
DX:EAX, accepts both D and E exponents and uses its own range tests.
It temporarily changes buffering on unbuffered streams. Its math error
setters share one store.

Fate's [format_engine.c](https://github.com/fgsfds/Fate-RE/blob/2575053d16bfab6265ff0f3b6b3d4debca40ec25/src/runtime/format_engine.c)
showed how to declare the writer's register contract on its function type.
Lot7P's `format_output.c` keeps the writer in ECX, advances a separate
argument cursor in ESI and reads conversion data through ES. The buffer
and stream writers share a 28-byte state. The two-stage conversion in
`format_value.c` follows the same Watcom design. Lot7P uses a segmented
result, separate int and long conversion entries, and a length byte or
word for uppercase S. Its near and far arguments, prefixes and padding
are checked against the original DOS program.

Two original Watcom assembly members explain the boundaries inside the
former mixed groups. [AMODF386](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/amodf386.asm) supplies the fraction
split and digit accumulator with their shared normalizer. [I64TS386](https://github.com/fgsfds/Deer-RE/blob/f9653d8e9308a5c0dc60f4708b9ba196b8c7fbb4/src/runtime/i64ts386.asm)
supplies the integer comparison, rounding, decimal output and CS-relative
power table. The corresponding Lot7P routines retain their own encodings
and control flow, including the multiply by ten in the rounding path.
Only their instructions count as retained assembly. The power table is data.

`src/c/float_to_text.c` and the mantissa in `src/c/format_exponent.c`
adapt [Deer's ftos.c](https://github.com/fgsfds/Deer-RE/blob/f0647b9be627640adf48db6c2e4feddf61051132/src/runtime/ftos.c).
Lot7P uses its own width checks and truncates the base-ten logarithm
toward zero. The exponent and mantissa share a register restore and return.

[Fate's CHP](https://github.com/fgsfds/Fate-RE/blob/58b153fbc338bfddf0701803d8a5b050b540335a/src/runtime/chp.asm)
and [INI87386](https://github.com/fgsfds/Fate-RE/blob/58b153fbc338bfddf0701803d8a5b050b540335a/src/runtime/ini87386.asm)
identify the Watcom assembly helpers for truncation and coprocessor
detection. The latter also appears in [Deer](https://github.com/fgsfds/Deer-RE/blob/f0647b9be627640adf48db6c2e4feddf61051132/src/runtime/ini87386.asm).
The shared Lot7P sources preserve extra waits and the near conditional jump.

## Watcom file handles

The descriptor functions in `open_handle.c`, `open_shared_handle.c`, `set_handle_raw_mode.c`
and `read_handle.c` draw on Fate's
[open_file.c](https://github.com/fgsfds/Fate-RE/blob/2575053d16bfab6265ff0f3b6b3d4debca40ec25/src/runtime/open_file.c)
and [read_descriptor.c](https://github.com/fgsfds/Fate-RE/blob/2575053d16bfab6265ff0f3b6b3d4debca40ec25/src/runtime/read_descriptor.c),
and Deer's [open.c](https://github.com/fgsfds/Deer-RE/blob/0562f2d1766b54ad86fb8bebcc0ced35c2c14602/src/runtime/open.c)
and [read.c](https://github.com/fgsfds/Deer-RE/blob/0562f2d1766b54ad86fb8bebcc0ced35c2c14602/src/runtime/read.c).
Lot7P uses 16-bit DOS handles, checks attributes before truncation, retries
creation on any failed open with CREATE and translates input in place.
The inline DOS instructions follow Lot7P's own Watcom 9.01 library.

## Formatted input

The input loop and conversion routines adapt [Deer's scnf.c](https://github.com/fgsfds/Deer-RE/blob/a705c9563efcd638741960ae2799c5fa76dfcb5e/src/runtime/scnf.c)
to the Lot7P 9.01 string callbacks and character table. Lot7P consumes a
literal `%%` without incrementing the count used by `%n`. The first flag
update is four inline bytes. It clears the end bit in the caller's
uninitialized flag storage before either callback can read it.
The callback types in `scanctx.h` express the register preservation needed
for the 9.01 far destination loops. The seven routines in
`scan_conversion_helpers.c` keep Lot7P's zero-width and failed conversion
stores. The scanset mask belongs to the existing shared data.

## Watcom startup, interrupts, strings and heap

The environment copy uses the layout in
[Fate's environment_copy.c](https://github.com/fgsfds/Fate-RE/blob/d9892f64a123209054182882f0ee6340c1cbaf7e/src/runtime/environment_copy.c)
and [Deer's setenvp.c](https://github.com/fgsfds/Deer-RE/blob/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime/setenvp.c).
The main and exit paths adapt Deer's
[cmain386.c](https://github.com/fgsfds/Deer-RE/blob/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime/cmain386.c)
and [exit.c](https://github.com/fgsfds/Deer-RE/blob/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime/exit.c).
Lot7P uses a far environment source, allocates the mask after the vector,
and reserves stack space before setting the heap growth increment.

The 8087 startup code and DOS interrupt wrappers adapt Deer's
[chk8087.c](https://github.com/fgsfds/Deer-RE/blob/a460e199377549d06688a05ea40e061aefd4a826/src/runtime/chk8087.c),
[int386.c](https://github.com/fgsfds/Deer-RE/blob/a460e199377549d06688a05ea40e061aefd4a826/src/runtime/int386.c) and
[intx386.c](https://github.com/fgsfds/Deer-RE/blob/a460e199377549d06688a05ea40e061aefd4a826/src/runtime/intx386.c).
Lot7P tests the high control byte directly and calls its own 45-byte coprocessor probe.
The save, restore and detection instructions contribute 18 inline bytes per image.

The [Deer string and memory sources](https://github.com/fgsfds/Deer-RE/tree/a460e199377549d06688a05ea40e061aefd4a826/src/runtime)
informed `strchr`, `strncmp` and the `strlen`, `strcat` and `memcpy` intrinsics.
Lot7P compares the complete character argument and uses the Watcom 9.01
intrinsic spellings. The [Deer pair copy](https://github.com/fgsfds/Deer-RE/blob/3ce42f6a4709e7e8ca955755d93114509812e6b9/src/runtime/strcpy.c)
also matches all four Lot7P placements when compiled with 9.01. Its full-width
ADD EAX,2 makes the helper 30 inline bytes long. The outer save, restore
and return contribute three compiler bytes.

The substring search adapts [Deer's strstr](https://github.com/fgsfds/Deer-RE/blob/a705c9563efcd638741960ae2799c5fa76dfcb5e/src/runtime/strstr.c).
Lot7P uses a signed length and Watcom 9.01 intrinsic declarations.
The compiler emits all three overlapping instruction sequences.

The following assembly members match the pinned 9.01 archive identified
below. Indexes start at zero. Compare the first CODE segment after
normalizing the listed four-byte call operands to zero. All four editions
agree. The six-byte errno setter after DOSFILE lies outside that member.

| Index | Member | Bytes | Call operands | Normalized CODE SHA-256 |
| ---: | --- | ---: | --- | --- |
| 35 | FDFS | 88 | None | `fdede3229a5b94b723c4748aad6a227391474dce8e05e27776f6cf050ff5dac9` |
| 40 | DOSIO | 49 | +31 to DOSERROR | `e853901f8df48bb8560e45072662d060e16c9d558b215040f8a1f863aad41896` |
| 44 | DOSFILE | 30 | +9 and +25 to DOSERROR | `763be5535f13ec9efcb5447fa20025f67b417243d242130a0acaca4c7f57a129` |
| 45 | DOSERROR | 19 | +9 to `set_dos_error` | `d272460effdbc72c3c24d90de0a276542bba5db68daa08d9716abc652fc31c0f` |

The DOS date and time readers match the 53-byte DOSGTIME assembly member
of the same 9.01 archive (index 41, CODE SHA-256
`80ca54f6dfd4a0cf937cfadc75c18170eac7628a8a67315455d4dc4d013c249c`).
The selector saver, stack probe, limit check and overflow handler form STK
(index 331, 70 bytes, CODE SHA-256
`2df9f2566abd8bfb38015569917290e0582f270e1ebd01abd2440244ea7204d1`).
Normalize the two selector references at +2 and +48, the stack bottom at
+36, the adjacent overflow message at +56 and the fatal transfer at +66
to the library's zero operands for comparison. All four editions agree.

The four register-frame routines and the interrupt table match the original
handwritten `int386xa` member of the same 9.01 library identified below.
[Deer's dispatcher](https://github.com/fgsfds/Deer-RE/blob/3ce42f6a4709e7e8ca955755d93114509812e6b9/src/runtime/intxa386.asm)
and [Fate's frame layout](https://github.com/fgsfds/Fate-RE/blob/3fbf4f011dc93407d7a122b2197420eb130be065/src/runtime/dosframe.inc)
helped identify the common module. Lot7P retains its own register encodings
and both unprefixed LEAs. The 984 bytes use two table references at
+60 and +175. With the relocatable fields zeroed as in the library,
the member's CODE SHA-256 is
`bacde55193ac528058126f7c7887dd82296f1b3f6da4a64b8edd48d8bd8d6799`.

[Deer memalloc](https://github.com/fgsfds/Deer-RE/blob/a460e199377549d06688a05ea40e061aefd4a826/src/runtime/memalloc.asm)
and [Fate memallocator](https://github.com/fgsfds/Fate-RE/blob/58b153fbc338bfddf0701803d8a5b050b540335a/src/runtime/memallocator.asm)
confirm the selector and block layout. Lot7P has one near heap and uses
different allocation and release wrappers. Each wrapper reads DS in two
inline bytes. Both assemblers use the original Lot7P block operations.
The 443 instruction bytes match member 17 of the local Watcom 9.01
`CLIB3R.LIB` (SHA-256 `ecd2de252a68b2504fe89f97085dc6bce6f6a2cf62435ebdb9b6d325762b58a0`).
The archive is only a comparison input.

The two public entries in `src/c/runtime_break.c` adapt Deer's
[sbrk386.c](https://github.com/fgsfds/Deer-RE/blob/e82f4c099c3fed977e5de50074e8a3bf67bd05fd/src/runtime/sbrk386.c)
and [rtbreak.h](https://github.com/fgsfds/Deer-RE/blob/e82f4c099c3fed977e5de50074e8a3bf67bd05fd/src/runtime/rtbreak.h).
They share a register restore. Lot7P uses separate allocations for extender
IDs 1 and 9 and discards the DPMI handle. The shared DOS and DPMI interfaces
are in `dosheap.h` and `dpmireg.h`.

Fate's [near_heap_growth.c](https://github.com/fgsfds/Fate-RE/blob/507dd0913d6a962a947c1713b174f579fa7c2931/src/runtime/near_heap_growth.c)
informed `src/c/allocate_dpmi_region.c` and `src/c/heap_retry_allocation.c`.
The early runtime has one free list, descending 12-byte span headers and
eight-byte end tags. Its DOS fallback accepts allocations up to 64 KiB.
Both heap modules and the break handler use Lot7P's own service sequences.
