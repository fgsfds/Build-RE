# AudioLib source attribution

The GPL implementations of `pitch.c`, `sndsrc.c`, `fx_man.c`, `music.c`,
`irq.c`, `gus.c`, `gusmidi.c`, `awe32.c` and `sndscape.c`
and the AudioLib device and dispatch headers come from
[Deer-RE’s AudioLib 1.1 sources](https://github.com/fgsfds/Deer-RE/tree/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio)
and the [Apogee version reconstruction](https://github.com/gamesrc-ver-recreation/audiolib/tree/c363124d376d373441a21b3304eb44d32c0a69f7/SOURCE).
The Sound Source declarations use the corresponding `sndsrc.h`. See
[COPYING](COPYING) and the notices in each source.

The full 300-entry scale table matches EPB. Two hardware shifts preserve
x86 count masking. The Sound Source detection timer uses one memory
increment because the first callback can precede initialization of its
stack counter. Both drivers use [al_lock.h](al_lock.h) for DPMI.
The Sound Source text record retains all nine string offsets and opaque
padding. The seven uninitialized globals retain their individual names,
offsets and 28-byte extent.

`fx_man.c` preserves the six original string offsets in a 187-byte CONST
record. Seven references target that record at the original segment base.
The volume dispatch table includes four direct entries into two other
drivers. The instruction count excludes all 93 FX and 31 music dispatch
entries and the alignment before them. `music.c` keeps the last fade
volume and the target volume distinct. Defining the target near the fade
callback reproduces its offset at the start of the 64-byte BSS section.
The build checks all six symbols, including the callback table.

`irq.c` uses the shared DOS register declarations with the original
Watcom far-pointer convention. The callback entry normalizes a possible
16-bit stack with 17 bytes of audited inline assembly. The six-byte
real-mode handler is built in DOS memory at runtime. Its two unaligned
operands are packed fields. These six bytes are outside the executable
CODE section. The callback register image preserves two padding bytes
ahead of the far pointer. All eight BSS symbols retain their offsets.

The Gravis drivers use the original stack checks and full-width comparisons
with Watcom 10.5. The register contract in `al_i386.h` emits no instructions.
The five interrupt-control bytes in `al_intr.h` count as inline assembly.
`ultracfg.c` and `gus.c` share the eight-byte configuration record. A missing
ULTRASND leaves the output untouched. Initialization still reads the IRQ byte.

The shutdown and playback modules disagree about voice packing. In the
original playback object, `GUSWAVE_InitVoices_` stores handles at offsets
24 and 132. The shutdown object reads and clears offsets 21 and 126.
The union in `_guswave.h` preserves both views of the same 216 bytes.
In both releases the MIDI loaded flags immediately follow the two-pointer
voice pool. The lookup for an unused mapping reads the high byte of the
pool's end pointer, which is zero at the original DOS addresses.

The AWE32 driver uses [Deer-RE's independent ABI declarations](https://github.com/fgsfds/Deer-RE/blob/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio/aweabi.h).
The vendor code and sound data remain external. Seven entry points save ES,
set it to DS for the Pascal calls and restore it, for 84 inline bytes in total.
The full-width port comparisons leave a missing port at `0xffff`. The
initialization error falls through to the MPU message. Both messages
remain in the original 154-byte pool. The packed packet is 42 bytes,
followed by two alignment bytes before the bank sizes.

`sndscape.c` uses the same revision of `dma.h` and `_sndscap.h` as
Deer-RE. Its 30 strings retain their original offsets in a 1,249-byte
record. The default directory occupies 12 bytes including the terminator.
Only the displayed diagnostic drops the backslash in `C:SNDSCAPE`.
The INI reader assumes a nonempty file with newline-terminated lines of
at most 80 bytes and a directory of at most 19 bytes. It preserves the
original unchecked final read. Use only trusted, well-formed input.

Declaring the saved stack pointer near its handler places it at BSS
offset 40. All 13 globals match. The 80 bytes of interrupt and sample
tables and 19 error dispatch entries in CODE are data. Saving and
switching stacks accounts for 20 inline bytes. Five pairs of critical
section helpers add 25. The remaining 5,002 instruction bytes come from C.

`ll_man.c`, `dma.c` and `debugio.c` adapt the GPL Apogee sources from
[LameDuke reconstruction](https://github.com/missingno7/lameduke_recon/tree/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib).
The license notices are preserved. See [COPYING](COPYING).

| Source at the inspected revision | Git blob |
| --- | --- |
| [`ll_man.c`](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/ll_man.c) | `06b99a0ade9fe3f9ad75b02aa47a9ff7f3ef6a4a` |
| [`dma.c`](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/dma.c) | `4e8c24a14eb7ac7ba16dfabfe5689315fdc27653` |
| [`dma.h`](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/dma.h) | `e1f60647306d85633b6216ded8dd4d311adcf5c7` |
| [`debugio.c`](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/audiolib/debugio.c) | `db46556c30e84614ed1d45cd3f83b0f55550ace0` |

EPB uses its own intrinsic and ABI declarations. The enums from `dma.h`
are local to `dma.c`. Both releases use the same 100-byte message pool.
The named `DMA_Text` binding uses the original CONST base. Its four
references retain their offsets of 0, 16, 48 and 76. The three bytes
between the final two strings are opaque padding. The 256-byte port
table and two 16-byte jump tables are excluded from instruction credit.
The formatter preserves the original promoted-byte calls. No source
from the separately licensed Build engine is included in these modules.

`task_man.c` and `ts_task.h` adapt the GPL Apogee scheduler and the
3D Realms task and linked-list sources. The original notices remain in
`task_man.c`. The audio build (`audtask`, with `AUDIO_TIMER`) uses user
allocation hooks and DPMI locks. The MACT build (`latetask`) uses
`SafeMalloc` and `SafeFree`. Both compile the same translation unit.
Each binds its own list and saved interrupt vector. The shared task
definition also describes the callback argument in `game/timedos.c`.

`mpu401.c` is adapted from James R. Dose / Apogee Software's MPU-401 driver, distributed as part of Duke Nukem 3D's AudioLib under GPL version 2 or later. Original notices remain in the source; [COPYING](COPYING) contains the supplied GPL version 2 text.

Pinned source: [MPU401.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/MPU401.C), commit `ef609159bd352985a0c63734a11241d86c873fe5`, Git blob `e812b70e3c46c14e540fc2872c70ac294c0b3da8`. The recovered original bytes independently reproduce that Git blob hash; the original is retained under ignored `work/omf-mpu/upstream/`.

The EPB adaptation supplies the exact compiler intrinsic declarations instead of redistributing compiler headers, uses unsigned port arithmetic to define wrap for all addresses, and spells out the existing memory-unlock rollback calls. It adds target-width checks and strict original CONST/DATA identity registration. There are no authored assembly instructions. Complete code, data, entry and relocation acceptance is documented in [the OMF restoration audit](../../docs/OMF-C-RESTORATION.md).

The GUS wrappers `gusuart.c`, `gusdma.c`, `gustimer.c` and `gusirq.c` are reconstructed directly from the pinned EPB object modules, with original runtime helpers retained. They do not import a Duke implementation. Their complete section, ABI, packed-state and implicit flag contracts are recorded in the same restoration audit.

`ultracfg.c` likewise reconstructs the complete native `gf1utils.c` parser directly from pinned EPB OMF bytes. Its environment string, relocated pointer and cursor remain original objects; no upstream implementation is imported.

`gusmixer.c` reconstructs the six complete native mixer controls from pinned EPB `gf1mixer.c` OMF. It retains the original shared mask, control-port object and port-output helper.

`dpmi.c` is adapted from James R. Dose / Apogee's [DPMI.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DPMI.C), the same pinned Duke commit, Git blob `ea87f517bf4aca3c9d16642b680649e72de73d2a`. The recovered 5,580-byte original independently reproduces that blob. Original notices and GPL terms remain in the modified source; the supplied [COPYING](COPYING) applies. The dated adaptation retains original register storage, supplies audited compiler/interrupt declarations and uses unsigned region-address subtraction. One explicitly authored selector store is retained for exact encoding and counted as seven assembly bytes. No DOS-memory allocation pragmas from DPMI.H are imported.

The register union and segment-record declarations now live in [`dosregs.h`](../runtime/dosregs.h), shared by `dpmi.c` and the reconstructed CRT `int386`/`int386x` wrappers. The header retains the Apogee/Dose attribution, GPL terms and reference to the supplied license. Additional target-width and signed-word checks qualify the same native layout. Moving the declarations leaves DPMI's complete 410-byte CODE, seven authored selector-store bytes and 33 LE sites unchanged; its source/header audit pins are refreshed. The two CRT wrapper implementations are reconstructed directly from EPB's pinned Watcom objects, rather than copied from Duke's DPMI implementation.

`useropts.c` adapts the GPL AudioLib `USER.C` reconstruction at Duke revision `69037cb710a2017f55da983754fc72e225789cc0`, `src/audio/user.c`, originally sourced from gamesrc-ver-recreation/audiolib `c363124d376d373441a21b3304eb44d32c0a69f7`. The original notices remain. Declaring the promoted prefix character before the loop index in the first helper and after the pointer in the second recovers both functions without register pragmas. The source records the CRT vector and null sentinel contract.

## GF1 records

Four literal members reproduce the EPB AudioLib data directly in C.
[GLOBALS](globals.c) supplies 38 bytes of port defaults and DMA selectors,
plus 13 bytes of zero storage. The type of the unused zero-valued
`gf1_pstatus` is inferred. No relocation identifies a pointee.
[DIVISOR](divisor.c) stores the truncated hardware rate for each voice
count. [VOLTAB](voltab.c) and [GF1SCALE](gf1scale.c) preserve the
original integer lookup values, including the zero at key 127.

The [data member check](../../tools/omf_data.py) compares the whole
compiled object against its pinned counterpart and derives the positions
from existing consumers in each release. These four members supply
716 initialized bytes and no instructions or loader records.

The ten functions in [GF1SOUND](gf1sound.c) are reconstructed from
EPB's own object. The 32 pairs of state and control bytes precede the
two 32-bit timing values. The public frequency divisor and private ramp
period use different tables indexed by the configured 14 to 32 voices.
The 128-entry volume curve precedes the hardware clamp to 5..251.
The driver treats a nonzero state as allocated and additionally tests
the hardware stop bits when queried. Mode bit 2 selects byte addresses.
Otherwise the bank is preserved while offsets are converted to words.

The compiled object matches all 1,671 CODE bytes, 76 DATA bytes, 72 BSS
bytes and 118 fixups. The 17 padding bytes and 47 bytes of FLAGS and
interrupt instructions are excluded from the 1,607 C bytes. The failure
return from voice allocation and the normal return each restore FLAGS.

`gf1note1.c` and `gf1pat1.c` reconstruct eight complete routines from
the EPB objects. The [voice and note declarations](gf1notes.h) follow
[Deer-RE's GF1NOTE layout](https://github.com/fgsfds/Deer-RE/blob/200c3d4fbae04ed40184060c10b39ac1529376f7/src/audio/gf1note.c).
The two arrays have strides of 33 and four bytes. The queries compare
only the low channel byte and skip inactive voices. The volume queries
take the peak before subtracting eight with a floor of zero.

The patch accessors use the existing packed 28-byte descriptor and
73-byte wave records. Reading can increase a layer's wave count.
Writing copies the complete record before the nested hardware update.
The volume register read and wave setter each preserve 16-bit FLAGS
around balanced calls under a fixed EBP frame. Their ten inline bytes
are separate from 628 compiler-generated bytes and eight padding bytes.

## Assembly

The three Gravis modules below are NASM ports of
[Deer-RE's recovered assembly](https://github.com/fgsfds/Deer-RE/tree/687504c1d26d68109ce58077b62b498d2ba7c6f7/src/audio).
Both releases use the same original `AUDIO_WF.LIB` members. The assembler
source uses their register conventions, short forward branches and
remaining NOPs. The OMF comparison includes unused imports, empty segments,
the two groups, all publics and the original sequence of typed fixups.

| Member | CODE entries | Instruction bytes | Data and padding in CODE | Fixups | LE records |
| --- | ---: | ---: | ---: | ---: | ---: |
| [GF1SEM](gf1sem.asm) | 4 | 104 | 8 | 9 | 8 |
| [GF1INIT2](gf1init2.asm) | 2 | 79 | 20 | 3 | 3 |
| [GF1AINIT](gf1ainit.asm) | 1 | 91 | 16 | 2 | 2 |

The semaphore uses 16-bit FLAGS saves and nested exclusion. Its relative
call to `process_interrupt_` resolves inside CODE. The 22-byte semaphore
data and four-byte port data replace 28 bytes of generic zero fill,
including two bytes of dword alignment. The port initializer adjusts
thirteen words. The delay preserves incoming ZF through its first IN.
The initializer walks the six-byte entries between the two DGROUP
boundaries in ascending priority and keeps table order on ties.

### Gravis initialization records

The eight data-only members in [link order](../../tools/gravis_entries.py)
use [one NASM macro](gfentry.inc). Each module defines a state byte
referenced by a driver and contributes one six-byte record to `_GF1INIT`.
The callback import precedes the first segment declaration. Declaring it
inside `_DATA` instead made NASM use DGROUP as the frame. All eight
original fixups use the target frame and a zero addend.

Compared the new objects with WDIGITAL, WTIMER, GF1WSND, GF1WUART,
GF1WNOTE, GF1WDMA, GF1WVOIC and GF1WMEM from the same `AUDIO_WF.LIB`
used in Deer-RE (SHA-256
`47d3f7d479eea7b68cc98a3d54fec35522f35f078b4a54b0ad86e00c06dc1a9a`).
All section bytes, group order, imports, publics and typed fixups match.
Neither the archive nor copies of these members are build inputs.

The exact build still needs the existing table boundaries. It uses
the native public symbol of each callback in its selected CODE object.
The INIT records replace eight manual pointers and their relocation
entries per release. The word-aligned state bytes replace sixteen bytes
of zero fill. These are data contributions and earn no CODE credit.

### Mixers and reverb

The [AudioLib 1.1 sources in Deer-RE](https://github.com/fgsfds/Deer-RE/tree/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio)
supply the GPL mixer and reverb routines. See [COPYING](COPYING). The
19960116 selection uses the earlier fast 8-bit reverb loop.
The NASM adaptation shares [register encodings](../regreg.inc) with the
rasterizer. Its writable loops patch immediates and displacements at run
time. MIX_OPERAND is the original placeholder for a four-byte field.
The 16-bit input, 16-bit mono loop uses the long conditional exit.

| Member | Entries | Instructions in bytes | Alignment | FLAT fixups |
| --- | ---: | ---: | ---: | ---: |
| [MVREVERB](mvreverb.asm) | 4 | 143 | 8 | 2 |
| [MV_MIX](mv_mix.asm) | 4 | 894 | 7 | 56 |
| [MV_MIX16](mv_mix16.asm) | 4 | 968 | 3 | 57 |

[The object check](../../tools/build_audio.py) compares both symbol sets,
segment and group definitions, imports, every byte and each typed fixup
at its operand offset. TASM groups some fixups by target. NASM emits them
in site order. The original objects serve as comparison inputs for these
members. The fresh NASM objects supply the linked bytes and relocations.

`MV_Mix16BitStereo16` adds both channel contributions to the previous
right sample. The mono pair loops skip an odd final sample. The mono
position includes the next sample or pair already fetched by the loop.
The [optional CPU checks](../../tools/check_audio_mix.py) verify those
behaviors, clipped output, guard bytes, fractional rates and reverb
shifts using synthetic buffers.

The inline counts also retain the original AWE32 ES saves and restores,
IRQ stack normalization, SoundScape stack switches and the interrupt
helpers in GUS MIDI and SoundScape. Their instruction bodies match the
corresponding AudioLib sources and INTERRUP.H. They account for 151
bytes across 31 expansions per release.
