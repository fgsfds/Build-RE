# Exact build and verification

For discovery, Ghidra and integration, use the [restoration workflow](RESTORATION-WORKFLOW.md).

On 64-bit Windows, run from `Deer-RE` with Python 3.10 or later on PATH.
The build compiles C spans with the bundled Watcom 10.5 DOS compiler in DOSBox;
DOSBox is used for compilation only.

```sh
python tools/verify_ci_build.py
```

The script checks the [input hashes](../tools/inputs.sha256), builds
`work/ci-build/RDH.EXE`, and verifies its [pinned file size and SHA-256](RDH.md).

On other platforms, supply your own NASM executable. Run the command from
`Deer-RE`.

```sh
python tools/build_rdh.py tools/inputs/rides-again/dos-stub.bin tools/inputs/rides-again tools/inputs/watcom/LIB386 RDH.EXE --nasm /usr/bin/nasm
```

## Comparing with an original copy

The standard build and [GitHub Actions](../../.github/workflows/deer.yml) use
the pinned size and SHA-256. To inspect the layout against an independently
supplied original, run from `Deer-RE`:

```powershell
$original = 'C:/path/to/original/RDH.EXE'
$inputs = 'tools/inputs'
$upstream = "$inputs/rides-again"
$stub = "$upstream/dos-stub.bin"
$watcom = "$inputs/watcom/LIB386"
$nasm = "$inputs/nasm/nasm.exe"
python tools/coverage_report.py $original
python tools/verify_relocations.py $original $stub $upstream $watcom --nasm $nasm
```

The coverage report accounts for stored payload spans and page padding. The
relocation verifier compares the reconstructed loader prefix. The builder
also accepts `--compare $original` for a full byte comparison.

## Input provenance

- `rides-again/` contains the three Build objects, the audio and MACT
  libraries, and the first 11,392 bytes of `enginerr/GAME.EXE` for the DOS
  stub. [Pinned Redneck-Rampage-RE checkout](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353)
- `watcom/LIB386/` contains the three Watcom 10.5 runtime libraries used
  by the linker. [Watcom 10.5 CD](https://winworldpc.com/download/0a5bbe4e-1209-11e9-9b71-fa163e9022f0)
- `watcom/binw/` contains Watcom C32 10.5 and its DOS loader, used to compile
  reconstructed C spans.
- `dosbox/` contains the pinned Windows DOSBox 0.74-3 runner and its SDL
  libraries; see the included [DOSBox license](../tools/inputs/dosbox/COPYING.txt).
- `nasm/` contains the Windows assembler also used by Fate-RE and its
  [BSD license](../tools/inputs/nasm/LICENSE).


## TekWar and Witchaven

[willtate/tekwar](https://github.com/willtate/tekwar/tree/6fc2e2b6832dba70a2688254aa7608336182915f/SRC)
and [willtate/whaven](https://github.com/willtate/whaven/tree/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC)
mirror [Les Bird's Capstone releases](https://lesbird.github.io/capstone/index.html).
Use `TEKGAME.C` and `GAME.C` for the 14 common Watcom pragmas and their
callers. Both releases carry identical `BUILD.H`, `ENGINE.OBJ`,
`CACHE1D.OBJ` and `A.OBJ` files. They supply compiled engine routines
alongside game source. Check the two `MULTI.OBJ` revisions separately.

The [Deer comparison](../tools/data/capstone-build.json) finds four
complete public ranges from the shared `ENGINE.OBJ`, covering 131 bytes
and six ordered operands in RDH 1.06.

| Deer entry | Address | Check before reuse |
| --- | ---: | --- |
| [insertsprite](../src/insertsprite.c) | 0x40d50 | Insert by status first, then return the sector insertion result. |
| [deletesprite](../src/deletesprite.c) | 0x40ecd | Remove from the status list before the sector list. |
| [initmouse](../src/initmouse.c) | 0x4517a | Store the low byte of the reset result. |
| [getmousevalues](../src/getmousevalues.c) | 0x45190 | Check the same mouse state at object 3 offset 0xa09e before reading motion or buttons. |

The two list wrappers never index a sprite. Their agreement carries no
evidence for the 43-byte packed sprite layout in the earlier `BUILD.H`.
Keep Deer's 44-byte stride in the list owners. The wrappers only need
the two calls. The [object test](../tools/test_engine_helpers.py) compares
the raw code and every ordered operand against the earlier object before
applying the RDH addresses. The
[11.0 profile](BUILD110.md) remains the whole-module comparison.

## Optional compilers

The [complete Build source build](BUILD110.md) uses Watcom C32 11.0 for
ENGINE and CACHE1D. This is the profile behind the README progress table.
The [11.0c source build](ENGINE11.md) provides matching subsets. The
standard checkout and CI continue to use the bundled tools.

## Local DOSBox Staging runner

For restoration work using a local DOSBox Staging installation, stage its
complete Windows distribution under ignored `work/dosbox-staging/` and run:

```powershell
python tools/verify_ci_build.py --dosbox work/dosbox-staging/dosbox.exe
```

The runner override preserves pinned compiler and library input checks and the
whole-executable size and SHA-256 acceptance gate. The compiler uses dummy SDL
video and audio drivers and `-noconsole`. The subprocess call waits for its
runner to terminate, including killing and waiting on timeout. Serialize runs
and confirm that this checkout's runner has exited before another launch.
The default CI command continues to use the bundled runner.

## Configuration strings and settings

The CONFIG routines share [cfgtext.h](../src/cfgtext.h). Following the
[fixed-size string placement in Fate-RE](https://github.com/fgsfds/Fate-RE/blob/2d790fadfdca386db7f680633b732f376bce247f/src/fate/save_game_strings.c),
[config_text.c](../src/config_text.c) defines the writable strings once in Watcom's `_DATA`
segment. The other units use external declarations. The verifier compares
all 89 public offsets with the nine consumers' bindings, checks termination
and four-byte alignment, and verifies all 1,512 bytes at `0xa0278..0xa085f`.
These bytes count as initialized data and make no contribution to the code
percentages.

[actions.h](../src/actions.h) gives the game buttons and the name table
the same order. [action_names.c](../src/action_names.c) contributes 628
bytes of aligned literals at `0xa0004` and 52 relocated pointers at
`0xa93d0`. The same checks cover the script keywords. Each pointer must
refer to the start of its own string.

[Setup](../src/cfgvars.h) occupies 27 dwords at object three offset
`0xc0050`. The defaults clear a single aim byte at `0x8c36a`. Reading
the setup file passes that address to `SCRIPT_GetNumber`, which writes
a long across the aim byte and the first three weapon flags.
[The player record](../src/player.h) names both views at offset `0x55a`.
Saving uses the selected player's byte.

## Hunting state

Both profiles compile the following initialized globals with Watcom 10.5.
The full build reuses the verified WMAKE objects. The bundled build
compiles them alongside the other C units.

| Source | Original address | Bytes | Public globals |
| --- | --- | ---: | ---: |
| [hunt_log_text.c](../src/hunt_log_text.c) | `0xa3db4` | 672 | 29 |
| [hunt_sound_text.c](../src/hunt_sound_text.c) | `0xa4054` | 776 | 32 |
| [trophy_text.c](../src/trophy_text.c) | `0xa435c` | 672 | 28 |
| [hunt_action_text.c](../src/hunt_action_text.c) | `0xa45fc` | 1,664 | 56 |
| [hunt_world_text.c](../src/hunt_world_text.c) | `0xa4c7c` | 768 | 29 |
| [hunt_status_text.c](../src/hunt_status_text.c) | `0xa4f7c` | 804 | 29 |
| [game_defaults.c](../src/game_defaults.c) | `0xa9370` | 92 | 22 |
| [game_configuration_defaults.c](../src/game_configuration_defaults.c) | `0xa94a0` | 656 | 23 |
| [input_defaults.c](../src/input_defaults.c) | `0xa99d4` | 16 | 4 |
| [packet_defaults.c](../src/packet_defaults.c) | `0xa9e30` | 16 | 4 |
| [hunt_defaults.c](../src/hunt_defaults.c) | `0xaa258` | 168 | 12 |
| [score_state.c](../src/score_state.c) | `0xaa300` | 148 | 15 |
| [scope_state.c](../src/scope_state.c) | `0xaa394` | 40 | 9 |
| [hunt_state.c](../src/hunt_state.c) | `0xaaab0` | 260 | 34 |

Each object must supply exactly one fully initialized `_DATA` block.
Check every name and offset against its consumers, then compare all 6,752
bytes. In the configuration block, the menu and demo input cursors
share the word at `0xa969c`. The board and script filenames each have
128 bytes. Keep the original credit strings and their terminators.
Match alternate spellings to the same public offset. The two interpolation counts start at `0xa93b0`
and `0xa93b4`. The four bytes before the action pointer table stay separate.
The four sound lists supply 17, 18, 18 and 14 sound numbers to
[the level loader](../src/configure_hunt_level.c). Include the alignment
after the fourth list, the packed score table and the water waveform.
The menu reads the low word of the four-byte hunt request value.
Reject code and holes. Only the score state has a relocation. Its final
pointer at `0xaa390` targets the writable 44-byte array at `0xa435c`.
Both [initials entry](../src/edit_score_initials.c) and
[the hunt summary](../src/show_hunt_summary.c) write into this buffer.
Keep the four empty trophy text slots and the separate weapon diagnostics
even when the strings match.

## Uninitialized game storage

[hunt_bss.c](../src/hunt_bss.c) reserves 12,692 bytes for the log handle,
twenty packed hit records and three arrays of 1,024 ceiling heights. Each
fire routine saves and restores sector heights in its own array. Verify the
five original addresses separately from the order of the Watcom BSS symbols.

[game_bss.c](../src/game_bss.c) reserves 465,814 bytes in 118 public variables.
The WMAKE object adds two bytes after the short globals to align the settings
record on a dword boundary. Check that alignment separately from the original
addresses.

The active actor's script data pointer at object three offset `0xc3360`
is followed by the sprite pointer at `0xc3364`. Actor and player indices
are separate shorts at `0xc3374` and `0xc3376`.

The [debug storage](../src/dbgvar.h) at `0x218060` spans 52 bytes. The
writer permits ten dword slots. The display reads the first five and uses
a 32-byte text buffer at `0x218074`, overlapping slots 5 through 9. The
hunt status display stores the frame count in slot 3.

The 256-byte mirror palette starts at object three offset `0x21e350`.
The 68 short sector indices at `0x21e990` end at the mirror count.
Hunt feedback flags and mode occupy the dwords at `0x21ea20` and `0x21ea24`.

The [CD drive list](../src/cdrom.h) starts at object three offset
`0x21ea48` and has one byte per drive letter. The 50-byte [real-mode
request](../src/dpmireg.h) starts at `0x21ea64`. Its last word is the stack
segment. The separate DOS buffer offset, selector and real-mode segment
follow at `0x21ea96`, `0x21ea98` and `0x21ea9a`. Drive queries use the segment.
Freeing the DOS allocation uses the selector.

The [prediction state](../src/predict.h) includes 256 backups of X, Y, Z,
view angle and horizon. Each angle takes two bytes. The other four values
take four bytes each. The five arrays occupy 4,608 bytes starting at
object three offset `0x1c280`. Current and previous values, velocities,
sector and jump state occupy another 56 bytes.

[Reset](../src/clear_fifo.c) clears all three input cursors. Their later
uses identify the store destinations. [Prediction](../src/predict_movement.c)
advances `fake_move_fifo_plc` at `0xbcd40`. [Simulation](../src/do_move_things.c)
advances `move_fifo_plc` at `0xbd70c`. The [input timer](../src/game_input_timer.c)
advances `move_fifo_send_plc` at `0xbf390`. Its packet construction also
distinguishes the five input accumulators from the two lag counters.

The [scanner](../src/lexer.h) shares its source cursor, label storage pointer,
label count, line counter and 2,048-byte token buffer with the command
parser. Its two dispatch tables occupy 728 bytes of data. The
[keyword array](../src/script_keywords.c) contributes two initialized spans.
WCC aligns 147 keywords and three filenames in 1,656 bytes of literals.
The verifier relocates each of the 150 pointers to its corresponding
literal in LE object three. Neither span adds code credit.
The [settings record](../src/userdefs.h) starts at object offset `0xbf570` and
occupies all 2,703 bytes up to the player name. The setup reader, menus,
input, level entry and script code use the same field offsets. The password
starts 1,156 bytes into that record. Compile-time checks protect its layout.

The [player layout](../src/player.h) gives level entry, inventory, palette,
noise, scoring, view and weapon code the same 1,571-byte stride. The 16 players occupy 25,136
bytes before the quote table at object offset `0x92040`. Its 192 rows of 64 bytes
end at the first recorded input. The user message pointer and its timer are
separate reservations at `0xbd9b0` and `0xbf564`.

Each water-sprite record occupies three bytes. Each [actor state](../src/motion.h)
occupies 71 bytes. The 4,096 actors use 290,816 bytes. The target, previous and saved
[interpolation arrays](../src/interpol.h) each hold 2,048 entries.
The [sector animation arrays](../src/animate.h) each have 64 slots.
Each slot uses a sector number, a pointer, a velocity and a goal.
Moving walls use two 2,048-entry arrays of offsets from the pivot.
The Y offsets start at `0xb8c90` and the X offsets at `0xbac90`.
The [sprite queue](../src/insert_sprite_queue.c) holds 1,024 short
indices at `0x8b280`. Its cursor is in BSS at `0xbf56a`. Its active
length starts at 64 in the [game defaults](../src/game_defaults.c).
The slider reads a 16-bit mouse button mask and a 32-bit yaw value.
The [sound tables](../src/soundtbl.h) hold 500 sample records of 13 bytes,
four six-byte owners per sample and 500 flag bytes. The parser and loader
share a separate table of 14-byte filenames. The parser writes the same
pitch limits, priority and distance that playback reads. These additional
tables and the file sizes remain external to the current WLINK trial.
The [ten-byte input record](../src/packet.h) is shared by input polling,
the network, prediction, playback, weapons and scripts. One local input
starts at `0xbf530`. Sixteen synchronized inputs start at `0xb8bf0`
and 256 frames of sixteen inputs start at `0x9beb0`. The input poll counter,
sneak clock, mode and previous height all start at zero. Packet timeout
and resend interval start at 60 and 4. The last send times are 16 longs
at `0xcf500`, directly before the connection list.
The remaining reservations hold actor types, frag counts, the network
checksum table, player count, connection list, local and viewed player
indices, actor script pointer, gravity and three level settings.
The nearest-player search uses the local index at data offset `0xcf65e` in
single-player mode. Multiplayer checks the connected players' live sprites.

[Packet storage](../src/packet_bss.c) reserves another 33,620 bytes.
Check the 14 labels against their individual data offsets, including the
two 16 by 256 tables of shorts and the 16 KiB byte ring. Leave the eight
bytes after the driver pointer at `0xcf64c` unassigned. The two initialized
objects hold the packet defaults and [driver strings](../src/packet_text.c).

Watcom places the four bytes of the local delimiter array at file offset
`0x2fdf0` in CODE. Check the reference to the array separately from the
entry at `0x2fdf4`. Only the instructions count toward coverage.

Check every symbol boundary against its declared size. Each original
range must fit entirely past the file-backed pages in LE object three.
The independent link can place these variables in a different order.
The map and OMF labels must agree and every selected caller must resolve
to its original target when linked into Deer. Reject initializers,
relocations, missing labels, gaps and overlaps. These reservations add no
bytes to the file or to CODE coverage.

## MemCheck exception and stack entries

Watcom with `/of /os` compiles the nine entries in
[`mc_exceptions.c`](../src/mc_exceptions.c) together, including the three
error reporters with a shared exit. The [DPMI and stack handlers](../src/mc_handlers.asm)
require explicit selector operations, register snapshots and return frames.
NASM emits one OMF object for these routines. The [layout checks](../tools/memcheck_layout.py)
require its 14 public entries, two local continuation addresses, 52 external
data operands and ten calls to C. They also check the seven calls into the
ModR/M classifier. Three alignment bytes and the separate 16-byte pattern
used by the guard writer and checker are excluded from instruction counts.

The [allocation index](../src/mctree.h) passes a ten-byte key, value
and flags record to the [handle store](../src/handles.h). The pointer to
the index, entry count, signed status, record size and filename sequence
occupy `0xad3ec` through `0xad3ff`. Each error pointer at `0xad400`
names the next packed literal starting at `0xa8178`. The next pointer,
at `0xad42c`, targets the [default callback](../src/handle_noop.c) at
`0x86b09` in the first object. The [linker checks](../tools/verify_control.py)
distinguish these 11 data targets from the code target.

## Standalone alignment

The [alignment declarations](../tools/verify_control.py) keep each boundary
under its original name. Generate Watcom's one-, two- or three-byte NOP
for the next DWORD, or zero fill up to the specified linker boundary.
The [coverage check](../tools/standalone_alignment.py) requires a preceding
return or unconditional jump, the exact bytes, and no LE site or target in
the gap. These are layout bytes and contribute to neither C nor assembly.
The single-byte NOPs at `0x1a043` and `0x5103b` follow the returns
from `get_inc_angle` and `store_slot`. Keep both outside their code spans.

The 14 zero bytes at `0x88852` align the [heap switch](../src/runtime/heapen.c)
after the GF1 timer returns. Only the following 16 bytes count as C.
The four-byte delimiter string at `0x2fdf0` follows one byte of alignment.
The initialization of multiplayer arguments reads it at `0x2fe05`.

## Assembly attribution

After exact acceptance of current sources, run:

```powershell
python tools/code_attribution.py work/ci-build/RDH.EXE
```

The report separates generated instructions, guarded substitutions, verified
inline assembly, mixed code awaiting classification, standalone assembly
source and remaining precompiled code. The sum excludes declared data and
separately placed alignment. Some registered bytes can contain additional
data. Only verified compiler bytes contribute to the C lower bound. The
complement is a conservative upper bound on assembly. The registered-only
percentage uses a smaller denominator and excludes the remaining objects.

Five Creative switch tables in `midieng.c`, `nrpn.c` and `sbkload.c` account
for 134 four-byte offsets and eight alignment bytes inside CODE. The
[audio verifier](../tools/audio_layout.py) checks each unsigned range test,
indexed jump, alignment gap and segment-relative operand. The
[library verifier](../tools/link_libraries.py) checks the pinned members
and compares the relocated bytes and LE fixups with the accepted image.
All profiles exclude these 544 bytes from code. The extended profiles use
[TASM](../src/audio/README.md#creative-awe32) for the complete CODE
sections of `midieng.c`, `nrpn.c`, `sbkload.c` and `hardware.c`.
MIDIENG contributes 7,098 assembly bytes after excluding 186 bytes of
controller tables and alignment. NRPN contributes 2,587 after excluding
221 bytes. SBKLOAD contributes 4,747 after excluding 137 bytes.
HARDWARE contributes 2,660 bytes. These totals include internal NOP
alignment. The original members supply DATA. The extended exact build
uses no precompiled audio instructions.

A guard can overlap an earlier replacement or a verified inline helper.
For the affected Deer routines, the [verifier](../tools/verify_control.py)
tracks written bytes as the code changes length. It checks repeated writes
and intersections with inline instructions against `GAME_GUARD_OVERLAPS`.
The [overhead map](../src/draw_overhead_map.c) now compiles without
substitutions. Its 416 bytes of fixed-point math and absolute value
instructions still count as inline assembly.

Eight line setup routines compile without substitutions. The original
[A.ASM instructions](../src/enginera/raster.asm) account for 41 retained
inline bytes. The two horizontal mask paths use x86 shift counts modulo 32.
The vertical paths save ECX after two shared writes and restore it after
the last mask write. Their shifts also take the low five count bits. The
rotate in [setuphlineasm4](../src/setuphlineasm4.c) has a writable count
at A+0x182, set by [sethlinesizes](../src/sethlinesizes.c).

The [slope setup helpers](../src/slopeset.h) read the two sizes from AL
and AH. The one-column path shifts twice. The two-column path shifts and
rotates to span both ends of the word. These four instructions account
for eight bytes. The [paired horizontal step](../src/setupqrhlineasm4.c)
keeps ADD and ADC together and writes both low words before returning
the high word. Its 16 bytes include the two relocated addresses.
[Tests](../tools/test_rasterizer.py) check each expansion against A.OBJ.
Empty register bindings contribute no inline bytes.

The README uses the full source build. Its four source rows partition the
code-bearing bytes. The WMAKE / WLINK bar overlaps these rows and shows
the WLINK result, including the WASM rasterizer and the remaining NASM
runtime objects.
The [status page](C-RESTORATION-PROGRESS.md#native-build) reports WMAKE separately.

- **ASM to keep** covers the selected A.ASM rasterizer bytes, DOS runtime
  assembly, MemCheck DPMI and stack handlers, the x87 emulator and startup
  jumps, the Apogee mixer and reverb,
  the original GF1 assembly modules, AWE32 MIDI, NRPN and hardware control, MACT joystick
  polling and the measured helpers in those source builds. It also includes reviewed game helpers such as
  fixed-point math and buffer operations, the small-model
  [string copy loop](../src/runtime/strcpy.c) and runtime DOS, stack
  and selector operations selected in
  [the coverage tool](../tools/restoration_coverage.py).
- **ASM to reconstruct** includes guarded instructions, standalone ranges
  still under review and any unclassified mixed code.
  Inline workarounds for register or frame allocation stay here until
  reviewed. This includes the ES saves in `mc_tree_insert`. Count only
  emitted instructions. A new helper needs evidence before moving to
  the keep group.
- **Precompiled code** includes only the remaining pinned code providers.
  Source availability alone does not change this share. A replacement
  must build and match before its bytes leave this group.

The distinction between retained and pending assembly describes the work
plan. It does not establish the original language of every unresolved byte.

`python tools/restoration_coverage.py work/ci-build/RDH.EXE --check` checks
the README and detailed status tables for the full and bundled profiles.
It validates the [Build measurements](BUILD110.md#reproduce-the-inline-measurement)
and [audio and linker measurements](CONVENTIONAL.md) against the current
sources. Use `--write` after a verified build.
This command checks the recorded measurements without compiling sources.

## Binary dependencies

Keep pinned Build objects, Watcom runtimes and third-party libraries separate
from recovered source. Check input digests, selected OMF sections, each
symbolic binding and the loader records. Original hand-written routines
remain assembly even when moved into a C file. Never classify a reused
object or extracted byte range as recovered C. A redistributable source
replacement needs provenance and license notices as well as the exact
checks below. Do not add copied executables or new binary dependencies to
the repository.

Pinned objects can preserve an exact baseline during migration. Every one
that supplies instructions still blocks [final acceptance](RESTORATION-WORKFLOW.md#historical-linking),
including members selected implicitly from an archive. Verify the source
replacement and its bindings before retiring the old provider.

## Watcom runtime

All exact builds use the [recovered runtime](../src/runtime/README.md).
The bundled compiler builds the C members except [scale](../src/runtime/scale.c).
For that member the default build links 350 precompiled bytes. The full
build compiles them with Watcom 10.0b from the `--apogee` kit and verifies
the two floating-point division checks before crediting C.
In the bundled build NASM assembles the DOS services, string comparison,
heap primitives, memory fills, stack checks,
startup and exit dispatchers, x87 setup, logarithms, truncation and decimal
conversion. The decimal converter contains an embedded 176-byte power
table. The coverage tool checks its entries and counts the other 278
bytes as assembly.
The [heap](../src/runtime/grownear.c) and [break adjustment](../src/runtime/sbrk386.c)
expand the same [extender services](../src/runtime/rtbreak.h) at distinct
sites. Check each expansion. Exclude the six bytes spelling WVIDEO
after the [debugger trap](../src/runtime/enterdb.c) from all code counts.
NASM also builds the [software x87 emulator](../src/runtime/README.md#software-x87-emulator)
and its startup callbacks. Verify each member against the pinned archive
before linking the new CODE and DATA. Both EMU387 members are comparison
inputs. The full build uses all 19 math code members from source.
Both builds regenerate every registered CLIB3R member. Compare their
sections, labels, external symbols and relocations against the archive.
The [source inventory](../tools/runtime_layout.py) rejects unregistered
CLIB3R code and data placements. The source assembly figure
combines standalone assembly and checked inline instructions. The broader
upper bound also includes guarded replacements and unclassified libraries.

## Build rasterizer

The full WMAKE profile assembles [a.asm](../src/build/a.asm) with
Watcom 10.5 WASM. It preserves the original instructions, with the
register diagrams transcribed in ASCII. The bundled build uses NASM to
assemble [raster.asm](../src/enginera/raster.asm) as 32-bit OMF. Both
versions come from the supplied
[A.ASM](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera/A.ASM).
Its writable CODE segment has class DATA because setup routines modify the
drawing instructions. Preserve label-relative operands, zero alignment and
branch widths. NASM 3.02 in the pinned inputs supports the two unused
external declarations retained with `required`.

A.OBJ serves as the comparison input. The linker checks all 6,995 bytes,
50 public entries, 17 external declarations, segment attributes and 483
ordered fixups before resolving the newly assembled segment. The WASM
object must also match every OMF record including the source name.
The exact link reuses this object when available. The NASM port differs
in its header and record packaging. Existing C replacements retain their
own bytes and relocation sites with either assembler. Count the remaining assembly and padding
once under `module_assembly_bytes_upper_bound`. A missing or incorrect
assembler fails a source build. Standalone object inspection without NASM
can still read the pinned file.

The [opaque](../src/vlineasm1.c) and [masked](../src/mvlineasm1.c)
column loops sample the old phase and replace only the low byte of the
shifted index. A transparent texel still advances the masked phase and
destination. Watcom emits 27 and 22 of the 39 original bytes respectively.
The [opaque](../src/vline_layout.asm) and [masked](../src/mvline_layout.asm)
instruction pairs guard the rest, including the shifts that Watcom folds
away when the initial count is 32. Setup writes these counts at A+04eeh
and A+0517h. The stride operands remain in the compiler instructions.
Both empty register constraints emit zero bytes.
[Tests](../tools/test_actor_layout.py) check the raw compiler digests,
guard boundaries, writable offsets and absence of relocation fields.

The [horizontal loop](../src/prohlineasm4.c) keeps both X and Y steps in
Watcom code. Their ordered fields move from offsets 46 and 52 to 42 and
48. The [paired instructions](../src/prohline_layout.asm) cover the
palette address, combined texture lookup and loop branch. The other 44
of its 60 bytes come from the compiler.

The [translucent column](../src/tvlineasm1.c) writes its palette address
at A+06afh before the first texture read. The external Watcom operand at
offset 8 binds directly to that address. The original uses a segment
offset in A.OBJ. Reversing the blend swaps the palette and background
byte registers. The [guarded instructions](../src/tvline_layout.asm)
include the jump over two zero alignment bytes, both zero bytes and the
entire store and phase update. This leaves 26 compiler bytes out of 60.

The [masked horizontal line](../src/rmhlineasm4.c) returns immediately
for a nonpositive count. Otherwise it writes the destination base into
A+16e9h before reading the first texel. The Watcom store retains its
FLAT operand, moving from offset 23 to 13. The X borrow backs up one
texture column and the Y borrow backs up one texel. A transparent texel
still advances both coordinates. The [instruction pairs](../src/rmhline_layout.asm)
charge 55 of 84 bytes, including the jump over eleven alignment zeros
and all eleven zeros. The compiler supplies the other 29 bytes.

The [paired slope columns](../src/slopevlin2.c) keep both phase
additions and both palette reads in Watcom code. The first texture read
follows the first Y step. The second texture read precedes its Y step.
The [instruction pairs](../src/slopevlin_layout.asm) keep the two Y
references in order and use the carry from each phase addition.
Together the four FLAT fields move from offsets 31, 45, 97 and 120 to
16, 22, 51 and 63. The compiler supplies 30 of 90 bytes.

The [slab renderer](../src/drawslab.c) uses separate byte, word and
dword loops for widths up to two and for width four. Other widths
advance through aligned column groups. The [instruction pairs](../src/drawslab_layout.asm)
preserve all eight writable palette addresses and eight row strides.
In four groups Watcom assigns the texture base to EBP and its index
to ESI. The original exchanges the registers, keeping the same address
and load. Watcom supplies 63 of 385 bytes. The remaining 322 include
the two versions of the dword loop test and every setup operand.

The [stretched scan line](../src/stretchhline.c) alternates between
two texture cursors and packs each four pixels into a dword. Watcom
supplies 70 of 121 bytes, including all four writes that set the
fractional steps. Their FLAT fields move from offsets 77, 82, 87 and
92 to 40, 45, 50 and 55. The [instruction pairs](../src/stretchhline_layout.asm)
preserve the four writable subtraction operands at 67, 77, 91 and 103.
The low two bytes of ECX count groups independently. An initial zero
in CL adds 256 groups.

The [rotating scan line](../src/rhlineasm4.c) writes up to three
single pixels before drawing groups of four. Watcom supplies 72 of
271 bytes, including all five height masks and both writes that set the
destination offsets. Their FLAT fields move from 27 and 36 to 17 and 26
and target the dword and byte stores at 256 and 84. The
[instruction pairs](../src/rhlineasm4_layout.asm) account for the six
zero alignment bytes and both versions of the scalar texture step.
The compiler uses EBP for the Y step there. The original subtracts
the masked height through EBP.

## C replacements inside pinned Build objects

Registered CODE entries may replace complete intervals inside CACHE1D, ENGINE
or A. The original object hashes and full linked payload remain verified.
The object linker then emits only the portions outside the registered spans,
and standalone verification compiles and emits the C replacements into those
gaps. Replacement relocation declarations must exactly match the pinned object.
Overlapping spans, module-boundary crossings and partial relocation operands
are rejected before collection. Final object coverage, loader order, size and
SHA-256 checks still apply.

The attribution report subtracts local C spans and source assembly from the remaining
pinned-object bucket. Its registered/legacy standalone denominator includes
them, while the whole-program denominator counts each byte once. The report's
registered_pinned_object_bytes field records the transferred scope. Keep scratch
probes under work and confirm both CODE registration and measured attribution
after integration.
