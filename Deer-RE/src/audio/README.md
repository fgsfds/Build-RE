# Apogee Sound System 1.1, Gravis UltraSound and Creative AWE32

The 21 Apogee C modules and three assembler modules supply the Apogee driver,
sound manager, MIDI interface, software mixer and reverb used in Deer 1.06.
The extended exact build uses all 21 Gravis modules and the complete
MIDIENG, NRPN, SBKLOAD and HARDWARE code sections. Only the Gravis
patch loader uses guarded stack instructions from [gf1frame.asm](gf1frame.asm).
This directory contains no sound banks or game assets.

## Sources and notices

The [version reconstruction](https://github.com/gamesrc-ver-recreation/audiolib/tree/c363124d376d373441a21b3304eb44d32c0a69f7/SOURCE)
of the Apogee release supplies the driver code and public interfaces. Its
[build notes](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/README.md)
identify the matching library as AL_11. The selector `LIBVER_ASSREV=19960116`
chooses this branch of the reconstruction. It does not date every module.

Copyright 1994–1995 Apogee Software, Ltd. See the individual source files for
the original authors, including James R. Dose. The Apogee sources are
distributed under the [GNU GPL version 2 or later](../../GPL-2.0.TXT).
The [original release notes](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/readme.txt)
and [license](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/gpl.txt)
accompany the upstream sources.

Deer-RE changes on 2026-12-25 include attribution, whitespace, ASCII
comment borders and DOS header substitutions. The independent
[GF1](gf1abi.h) and [AWE32](aweabi.h) declarations describe the portions of
the hardware interfaces used by these callers. Neither vendor SDK header is
included. The packed GF1 patch descriptor has a 28-byte stride and the
MIDI driver passes a 16-bit DMA buffer size. The 42-byte AWE packet precedes
a four-byte aligned bank-size array. The vendor implementations own the
opaque fields.

## Creative AWE32

[MIDI setup and voice control](midieng.asm) rebuilds the CODE section
of MetaWare High C 2.5k member `midieng.c` in `AUDIO_WF.LIB`. Its 7,284
bytes include 7,098 bytes of instructions and internal alignment. Two
controller tables and their alignment occupy the other 186 bytes. The
archive supplies DATA. Initialization sets up sixteen 30-byte channel
records and calls the program selector for each one.

The program selector scans up to 64 bank slots. Channel 9 chooses the
highest percussion program at or below the request, keeping the later
entry on a tie. Other channels take the first exact match in the selected
bank. Both searches can fall back to bank zero. The caller ignores the
status returned in AX.

For each note the driver scans the preset and instrument zones. It
tests key and velocity ranges, copies the defaults for each matching
sample and applies the collected SoundFont parameters. It reserves up
to four voices before programming their envelopes, pitch, level, pan
and loop addresses. A note with zero velocity follows the note-off path.
Sustain marks a released key until the pedal comes up.

Controller numbers 38 and 64 have direct handlers. Two jump tables cover
0 through 11 and 91 through 123. Their unused entries share a default
handler. The table addresses precede the case addresses in the original
fixup order. Assembly-time checks tie each table to its indexed jump.

Polyphonic pressure returns immediately. Channel pressure stores the
quotient of the input divided by 30 and updates the active voices.
Pitch bend reads the high byte of the bend range, defaulting to two
semitones. The channel lookup masks the channel number to four bits.
The subsequent voice comparison uses the full input word.

The system exclusive (SysEx) parser compares two patterns. A pattern
byte of FEh matches any input byte. The FFh terminator dispatches the
preset only while the input length still covers that position. Byte
eight, counted from zero, selects one of eight reverb or chorus presets.
The original DATA section holds the patterns, tables and both callbacks.

TASM 3.1 assembles the four register routines together with their
Pascal stack interface. The selector occupies a four-byte slot above the
value on writes. Reads take just the selector. The caller's interrupt
state is restored after the last port access.

The word read saves AX through ECX. The doubleword read combines two
input words but the original then pops the saved flags into EAX, replacing
that result. Both operations are preserved. Each routine reads the same
external base port and leaves EBX, ESI, EDI and EBP intact.

The voice allocator compares scores in three interleaved groups, taking
the later voice on a tie. The last score can trigger a second scan, even
when a lower score was found. Both scans use the original doubleword
reader with its flags return. The allocator writes the new tag to a
20-byte voice record and restores the caller's interrupt state. A private
routine adds or replaces individual values in a 124-byte SoundFont record.

[Nonregistered parameters](nrpn.asm) installs three callbacks for
data entry and controller bytes 98 and 99. Each channel stores up
to 32 generator/value pairs. Bank 127 selects a generator through
the original 58-entry map. The driver applies saved values to the
voice template and updates matching active voices through the word
register routines. The two descending 128-word tables supply the
attack, decay and release thresholds.

TASM shortens two conditional jumps near the limit of a signed byte
and fills the gap with NOPs. The local macro keeps the six-byte
form and computes each relative operand from its target label.
Assembly-time checks also tie the three callback addresses and
the forward switch entries to their destinations.

[Bank and waveform loading](sbkload.asm) divides the available sample
RAM into up to 64 banks. Bank sizes are in bytes and DRAM offsets are
in words. Streaming uses blocks of up to 4,096 words or 8,192 unsigned
bytes. The writer reserves ten voices, filters the samples and releases
the voices after each transfer. The first block inserts 48 zero words.
Flushing sends two filter outputs before the trailing silence.

The preset loader compacts the bank in place, drops the modulator
chunks and writes a seven-pointer directory after the records. The
waveform interface builds a single preset and puts the same directory
at the front of an 88-byte buffer. Both paths use the 34-case generator
converter. Its jump table and one alignment byte occupy 137 bytes of
CODE. The attack and decay thresholds remain in the library DATA.

[Hardware control](hardware.asm) detects the card, resets 32 voices,
loads the two original initialization tables and measures sample memory
in steps of 32,768 words. The register reads and writes use the same
Pascal interface. The original 520-byte DATA section supplies the two
tables and their boundary markers. The sample timer stops after 65,536
unsuccessful polls.

The voice setup routine programs voices 30 and 31 during initialization
and termination. After twelve calls to the register writers it disables
interrupts if necessary and polls bit 12 of the address port until it rises
and falls. The final two doubleword writes follow restoration of the
caller's interrupt state.

## Gravis UltraSound

The GF1 sources were reconstructed from the Gravis members of the pinned
`AUDIO_WF.LIB`. Watcom 10.5 builds banked sample addressing, card detection,
error messages, IRQ handlers, voice allocation, the ULTRASND parser,
waveform register values, both timers, DRAM transfers, sample allocation,
digital playback, MIDI controllers, note handling and DOS services. TASM 3.1 with
`/ml` assembles the port relocation, semaphore and startup routines. The
initialization list has six-byte records between `Gf1InitStart` and
`Gf1InitEnd`. Its boundary segments must survive even though they
contain no storage.

The configuration record maps the base port and the two IRQ and DMA
pairs in eight bytes. The voice allocator uses a 32-bit mask and 32
twelve-byte records. It consults the active voice count on each iteration.
The far sample and pointer types in [gf1drv.h](gf1drv.h) reproduce both
the SDK segment declaration and the alignment of the voice records.

[GF1PATCH](gf1patch.c) checks the 129-byte file header and reads the
63-byte instrument description. The loader reads 47-byte layer headers
and 96-byte sample headers, then streams the waveform data in DMA
chunks. For 8-bit playback of a 16-bit waveform it keeps each high
byte and halves the size and loop offsets. Unloading silences active
notes before freeing waveforms.

The patch loader advances by 73 bytes per waveform. The packed record in
[gf1abi.h](gf1abi.h) keeps that stride and the two fractional loop offsets
share a byte. The timer routines save and restore flags on both success
and registration failure. Each emitted copy counts as inline assembly.

[GF1ISR](gf1isr.c) dispatches MIDI, DMA, timer, voice and volume interrupts.
The IRQ source register uses the low five bits for the voice number and
active-low bits 7 and 6 for voice and volume requests. The two masks track
which voices each handler chain has acknowledged. TIMER writes the low
byte of the four-byte control shadow that GF1ISR reads. Compile GF1ISR
with Watcom 10.5 and `/d1+` to keep the status byte in CH across callbacks.
The marker builds measure every flag save, restore and interrupt disable.

The DRAM routines split each card address into a page and a 16-bit offset.
A transfer advances the page on offset wrap and preserves the high-byte
phase of 16-bit samples. Each detected 256 KiB bank has its own block list.
Each block begins with a 15-byte packed record and reserves 32 bytes before
the sample. The allocator splits only when the tail can hold another header
and sample, and merges adjacent free blocks within a bank. Compile GF1MEM
without inline expansion so the block transfers remain separate calls.

GF1MIDI stores seven arrays of sixteen channel settings. Pitch bend uses
the coarse sensitivity and interpolates between semitones. OS keeps two
17-byte DMA descriptors and sixteen interrupt vectors. It uses byte counts
on the first controller and word counts on the second. Two bytes separate
the page ports and the first vector. The verifier checks both symbols
before restoring the alignment bytes. OS keeps the vector wrappers as
calls and uses a register constraint for the high count byte.

GF1DMA advances the physical address and source pointer together. It
writes a partial first block through the DRAM port to reach the next
32-byte boundary. The interrupt handler uses a packed 19-byte record
to split the remaining DMA transfer at each 64 KiB page boundary.
The wait loop handles pending interrupts and starts with a timeout
counter of 120,000.

GF1INIT configures shared or separate interrupt and DMA lines. It
resets all 32 voices before enabling the requested count, clamped to
14 through 32. Repeated loads increment the driver reference count.
The final unload ramps down the voices and releases the IRQs. The two
six-byte saved vectors have their own public symbols. The OS module
keeps its sixteen-vector table separately.

DIGITAL reads the same 15-byte card header as GF1MEM. Each of its
32 voice records contains a ring of fifteen 10-byte buffers. Stereo
playback splits the source into two DMA transfers and advances the
ring after the second channel. The DMA callback polls voices in
round-robin order. The voice callback retires played buffers and
requests more data. The application callbacks run with DS saved.

[GF1NOTE](gf1note.c) maintains 32 channels, 32 voices and up to four
layers per patch. The 33-byte voice record holds the waveform pointer,
envelope state and per-voice vibrato counters. Timer 2 advances the
vibrato phase. The zero-amount path in gf1_midi_set_vibrato preserves
the incoming EBX value for the rate. The compiler emits no instructions
for that register declaration. Note-on searches each layer for a matching
waveform, sets frequency and envelope registers, then records the voice
list for the note. A zero velocity follows the note-off path.

Watcom 10.5 builds the complete GF1NOTE member for both WLINK and
the exact linker. Note-on reuses its layer counter across the two
passes. A cleared dword takes the low byte for the balance and
envelope writes. These lifetimes and the order of declarations
preserve the compiler's original stack layout.

Only GF1PATCH still exchanges two stack slots. [GF1FRAME](gf1frame.asm)
assembles both sets of complete MOV instructions. The exact linker
checks the compiler sequence before selecting the original layout.
The 15 accesses in the loader count as 45 guarded bytes.

The error switch has a 76-byte dispatch table, the delay module starts
with five zero bytes and the vibrato switch has four 32-bit destinations.
All three regions participate in the binary checks and
are excluded from instruction counts. Saving flags, disabling interrupts,
setting ES and saving and restoring DS count as inline assembly.
Register constraints with empty bodies contribute no instructions.

## Verification

The [makefile](../conventional/audio.mak) follows the per-file options
in [AUDIO.MAK](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/AUDIO.MAK).
Watcom 10.0b builds the Apogee C modules and TASM 3.1 assembles the three mixers.
The [build guide](../../docs/CONVENTIONAL.md) describes the compiler inputs,
inline audit and independent WLINK trial. The original library remains the
reference for every restored member and supplies the Creative DATA.
The WLINK trial still uses the original Creative and GF1PATCH members.
