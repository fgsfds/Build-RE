# Native link evidence by subsystem

Use the [link checks](RESTORATION-WORKFLOW.md#historical-linking) for the
whole image. Consult only the section covering the changed units.

## DOS runtime and storage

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
40-byte record. WLINK places 68 bytes of heap DATA before the 1,984 bytes
from [gfstate.asm](../src/conventional/gfstate.asm). Within GF1 DATA the
13 port words precede the DMA latch bytes at +26. The interrupt depth
and 11 callback dwords occupy offsets 36 through 83.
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
The MPU-401 defaults at +304 and +308 are port 330h and delay 500.
The padded MPUDELAY option follows at +312. The random state starts
at 1 at +324. Both the seed setter and the generator call its accessor.
The 32-bit DMA error code and four descriptions follow at +328, +332, +348,
+380 and +408. Check the stored zero and the complete padded strings.

The fourth block, [iostate.asm](../src/conventional/iostate.asm), shares
[dosmap.inc](../src/game/dosmap.inc) and [ioslots.inc](../src/game/ioslots.inc)
with NASM. Verify the 20 error codes, the 20 handle modes and the 20 packed
streams separately. The pointer at +108 addresses the modes at +28.
Check its WASM fixup, WLINK address and LE loader write. The five active
streams occupy 26 bytes each. The second byte of the third flags word
is the stderr public. The 15 unused records end just before the 0x61
marker. The remove wrapper jumps directly to the DOS delete routine.
Both the string writer and the formatting callback call the same text
byte writer. Its buffer allocation and two flushes use the shared
stream runtime. The patch seek wrapper uses the DOS seek entry.
Exclude its final alignment byte and the nine-byte companion.

The file-open wrapper follows the 690-byte startup module. Preserve
the fingerprint across both pieces. The wrapper reads the creation
mode at EBP+16, supplies zero sharing flags and calls the adjacent
shared opener. The native build resolves the same call through
`openfd` and `sopen`. Resolve map, tile and archive callers through
`openfd` and keep the tile allocation entry distinct from cache reset.

Map loading and clip tracing share the eight-byte argument cleanup
in WLINK. Atlas text uses the four-byte cleanup. The IPX and VESA exits discard 4 and 40 bytes of locals before
the six- and five-register restores. These shared link helpers earn
no additional coverage. Verify the two separate 50-byte DPMI images
and the extra node slot in the engine BSS.

Heap, GF1, runtime and file BSS occupy 8, 9,564, 16 and 4 bytes in that
order. The framed vector wrapper contributes an empty paragraph-aligned
BSS segment. The three packed startup records end at 3,138. WLINK places
BSS at 3,152 after 14 alignment bytes. Engine arrays follow at 12,744.
The timer wrapper uses the same instructions
and calls a distinct GF1 public. Verify CODE padding separately
from stored DATA and project loader writes relative to each object.

Resolve the integer parser, scanner, stream and console fields by their
owning modules in the link map. Absolute fields require loader writes.
Check the destination object for both CODE and DATA. Check the two integer conversion entries and all three math
error entries even when they share a single external call. The extra
console byte and availability routines occur only in the patched games.

## Formatting and x87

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

Compile both field writers together. The mantissa has three short branches
back to the exponent writer's `pop esi` and `ret`. Check both entries and
all three targets in the full 265-byte object, the game and the native link.
For general format, `-om` emits the logarithm on the x87 stack. Check the
cast's call to `__CHP` and the FPU setup jump to `__init_80x87`. Both
assembly helpers use the same sources under NASM and WASM.

Three assembly members match complete `_TEXT` contributions from
`32/02/MATH387R.WPK` on the [9.5b media](TOOLCHAIN-RECOVERY.md#watcom-95b)
before Patch B. Use this library for comparison only. For each image,
check the destinations and LE records before clearing the four-byte OMF
fields and comparing the member hashes in `omf_leaf.py`.

- [DOSINITE](https://github.com/open-watcom/open-watcom-v2/blob/29a0323978834da7599500a1ed208fa4303f2ea5/bld/clib/fpu/a/dosinite.asm)
  spans 597 bytes with four calls and 36 absolute fields. It owns 73
  bytes of DATA for saved system registers, interrupt state and flags.
- [POW387](https://github.com/open-watcom/open-watcom-v2/blob/29a0323978834da7599500a1ed208fa4303f2ea5/bld/mathlib/a/pow87.asm)
  spans 344 bytes. Its two calls reach the error dispatcher and
  `__@DEXP`, two bytes past the exponential's `mov al,4` entry.
- [EXP387](https://github.com/open-watcom/open-watcom-v2/blob/29a0323978834da7599500a1ed208fa4303f2ea5/bld/mathlib/a/exp87.asm)
  spans 200 bytes with one call and three absolute fields. Its first
  16 bytes hold two range limits. The 16-byte power and 12-byte exponential
  stack wrappers already compile from C. The three members therefore
  contribute 1,097 bytes of retained assembly per game image.

Watcom 9.01's x87 modules require `__init_387_emulator` and `__8087` in
the native link. Some also reference `_fltused_`. Include them when the
actual runtime dependencies are available from source. Preserve all public
entries in each object, including calls resolved within that same object.
Each LEDATA starts a new set of fixup offsets. The external symbol
ordinals carry over between records. Check signed data addends once
against the effective address in the executable. The math dispatcher
uses a one-based index and the diagnostic path uses the third stream.
See [runtime source credits](../LICENSES/README.md#watcom-math-runtime).

## Startup and file handling

The 9.01 selector reads and vector lookup adapt
[Fate's segment and vector ABI](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime)
and [Deer's DOS services](https://github.com/fgsfds/Deer-RE/tree/66896e14ee563ca918fa1462a6a1b4427944e995/src/runtime).
The patched-only console status routine ends at its return. Its following
zero belongs to `runtime_padding_8.asm`, also used after the delay thunk.

The third priority-32 callback calibrates the DOS delay. In the original
images the counter sits between the stream list head and the pitch table.
The trial link gives it a separate uninitialized word in rtstate. Verify
both four-byte DATA references, the FLI player's call to the five-byte
thunk and its tail jump to the delay routine. Watcom 9.01 generates 97
instruction bytes. Count the two time reads, the measured read with its
service number and the delay poll with its flag comparison as 12 inline
bytes per image. These loops use DOS interrupt 21h, function 2Ch.

A CPU check with a simulated DOS clock covered all 56 instructions in
330 cases per image. It checked rollover from 59 to 0, the last sample of
each calibration, zero delay, minimum one poll, rounding and 32-bit
wraparound through both delay entries. It does not measure wall time.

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

## Game audio and port I/O

Use Watcom's byte and word I/O intrinsics, as in
[Deer-RE](https://github.com/fgsfds/Deer-RE/tree/5dfb6e060e42494631285ffcd43c36fa3b0e6654/src/runtime).
The compiler generates all four wrappers. The byte writer
stages its arguments in EBX and ECX to preserve the high bytes of EAX.

Link the sample loader to the four handle services and the cache pointer
in engine BSS. Keep the two channel 1 DMA entries in one object. The
setup and IRQ routines both call the first entry. It falls through at
byte 78 to the routine that the IRQ also calls directly. Check the
175-byte first CODE record across that public boundary.

The DSP polling sequence saves the command in AH across reads of AL.
Count the three DSP writes in each of initialization and DMA programming
and the single write in shutdown. Also count both DPMI blocks, the cache
fill, reset, PIC mask and two-byte mixer load. The saved vector's selector
is four bytes into the same far pointer as its offset. Check the setup
stores and the runtime vector service before accepting the shutdown call.

The initializer follows the effect palette routine and ends at shutdown.
No direct call or LE pointer to its entry was found in the four images.
Verify both boundaries, the IRQ address and its calls to the mixer and
DMA setup. The IRQ jumps to the PIC acknowledgement 588 bytes into the
communications handlers. Its shared return already belongs to that unit.

Link the mixer with the loader's cache and the four channel tables.
The reverse parameter order in [gameaud.h](../src/c/gameaud.h) preserves
the EAX/EDX interface and lets Watcom push the count directly. Verify
the initial and refill calls before accepting a change to this ABI.

The channel selector takes the last idle prefix match. On a miss, it
chooses the first slot at the smallest signed position, then copies the
first matching *other* slot or calls the sample loader. It writes just
the filename prefix. Check both conditional exits and the final jump
against [the shared epilogue](../src/game/sampret.inc) at +1061 in
`draw_flat_planes`. The selector and the mixer share all 1,024 volume
entries. The two-byte block copy counts as inline assembly.

## AudioLib tracks

`MIDITRK.OBJ` has three publics. The fixed-width number reader starts at
0, the variable-length delay reader at 40 and the linked track reset at
112. Watcom emits a self-relative external reference to the second
public from the third. WLINK must resolve this call inside the same
contribution. Check all 13 dispatcher calls to the same entry, the
adjacent status-length table and the track head and count 72 bytes
apart in each original. The native link resolves the two globals by
name, independently of their layout in the original BSS.

The MPU-401 object has twelve public entries. Check all 17 local
transfers against those offsets, including the note-off tail jump at
+264. Only the option lookup and integer conversion call other modules.
All eight absolute fields must have a loader write to the corresponding
port, timeout or option. The 14 alignment bytes remain outside coverage.

## AudioLib DMA

Keep all eight 32-byte channel descriptors in CODE. Check the five
references to them, the four switch destinations and both references
to the switch table as CODE loader writes. The seven absolute writes
targeting DATA resolve to the error state and the four messages.
Programming a transfer and reading the current address both call the
validator. The remaining-count routine reads the table directly.

The error routine starts 16 bytes after its table. Check the transfer,
address and count entries in a single object at +0, +216 and +308.
The five functions contribute 523 instruction bytes per game. Compare
the table, descriptors, eight padding bytes and two three-byte compiler
companions separately and exclude them from the instruction totals.

## AudioLib lists

`LLMAN.OBJ` comes from `audio_list.c` with the 9.5b AudioLib profile.
The two public entries are 40 bytes apart. Check both `RET 4` instructions
and the alignment after insertion as part of the complete 130-byte object.
The caller passes the node, head, tail and next offset in EAX, EDX, EBX
and ECX, with the previous offset on the stack. Both functions accept
packed pointer slots. Neither span has LE fixups.

## Gravis audio

GF1NOTE uses 32 packed 33-byte voice records, four signed layer indices
per voice, 32 four-byte note records and 32 channels of 18 bytes each.
They follow the timer mask at GF1 BSS offset 7,540. Two synth levels,
a vibrato counter and one alignment word follow the channels. Check the
layer operand as a signed displacement of -2 from the layer array. The
9.5b patch setter stores its six-byte field offset in the binding. The
10.5 wait routine carries the vibrato-depth offset of 11 in the operand.
The pitch bend routine addresses the word at offset 2. The balance setter
stores the byte at offset 10 in both its reset and port-write paths.
Apply each offset once against the same channel public. The two balance
stores carry distinct fixups even though they share the same target.
Only the live path takes the IRQ guard and writes GF1 page, register and
data ports. The seven-byte alignment companion stays outside coverage.

After the voice rates, verify 12 rounded Q10 semitone ratios and 127
truncated millihertz frequencies relative to A440. Note 127 is zero.
Interpolation at 127 also reads the MIDI service depth at +512 from
the start of the scale. Check its five references in the MIDI handler.
WASM splits GF1 DATA at offset 1,012. The next dword selects linear
volume conversion and starts at one, as in the shared music defaults.
Seven tables of sixteen dwords start at 1,016. The frequency table
follows at 1,464. The 128-byte volume curve
in the game is already part of the shared DMA include. In the native
link its public is 152 bytes after the DMA page table, following the
sixteen saved interrupt records, an alignment word and a runtime flag.

The [vibrato setter](../src/c/set_vibrato.c) handles modulation and
controller reset. Both calls in the [MIDI handler](../src/c/midi_parameter.c)
reach the same 352-byte procedure. Zero input clears channel depth and
copies the incoming BL into the rate field. Other inputs set the rate to
200. The getter for BL and the register constraints emit no instructions.
PUSHF, CLI and POPF account for five bytes. The compiler emits the other
347. Check all seven DATA operands and five calls, including four uses
of the same active voice counter.

The first active voice installs the timer. The last one to stop removes
it. A wave can supply its own depth while channel modulation is off.
The [installer](../src/c/register_music_callback.c) passes 187 in EDX
and the tick entry in EAX. The entry starts 16 bytes after the four
phase destinations begin. Check the absolute CODE pointer at installer
offset 10, its relative call at 15, all four phase targets and the
jump table address. The installer adds 28 linked bytes. The phase table
and trailing compiler helpers remain outside instruction credit.

An isolated CPU comparison ran 7,936 cases on each campaign and prologue
and on the native link. The setter and both timer wrappers executed
together. The hooks recorded both critical section calls, the timer
arguments and every recalculation request. All five runs agreed on the
31,453 events, including 512 starts and 134 stops, the channel bytes,
the counter, the restored interrupt flag and the preserved registers.

The [memory manager](../src/c/gf1_memory.c) and [patch release](../src/c/unload_patch.c)
use the shared [DRAM probe](../src/game/gfdram.inc). Its 426 bytes remain
assembly for C restoration. WASM emits eight byte reads and 17 byte
writes as relative calls. Check the two imports, all 25 FIXUPP entries
and the original NASM branch destinations. The five manager entries
are at +0, +172, +480, +708 and +808 in the same object. Their initialized
flag is the first of four bytes at GF1 DATA +1,980. The bank mask uses
the word at GF1 BSS +7,082, immediately before the transfer descriptor.
The original images use separate addresses for the mask and descriptor.

A synthetic CPU check ran the actual card accessors and intercepted
only the port instructions. Each original image and the WLINK trial
passed 672 calls with zero through four physical banks, aliasing of
upper addresses and both interrupt states. Compare the 15-byte headers,
forward and backward links, free totals and largest payload. Exercise
the 64-byte split threshold, a split before another allocation, both
merge directions, exhaustion and unloading a two-layer patch. All
62 direct call sites in the seven routines ran. Each layout performed
174,552 port writes and 31,228 reads with identical data and order.

The [note initializer](../src/c/gf1_note_init.c) adds 216 bytes to
the native link in each image. Its C bytes already matched. WASM gives
the existing fill routine a C entry at offset zero and names the spare
byte at GF1 DATA offset 963 for the active flag. Verify six DATA operands
and three calls. The CODE pointers at offsets 173 and 187 must resolve to
the volume and voice callbacks. The calls immediately after the pointers
register them in that order.

A synthetic CPU check ran the initializer, the fill routine, both
selectors and the callback store together. Each of the four original
images and the WLINK build passed the same 128 cases. The cases covered
all 16 combinations of occupied slots, both interrupt states and four
initial data patterns. Registration succeeded 72 times. Both volume
slots were busy in 32 cases, so the voice selector never ran. In 24
cases voice registration failed after volume registration succeeded.
Check all 32 voice and channel records, both synth levels, the interrupt
flag and the callback slots, including the retained first callback on
failure of the second.

The [note volume callback](../src/c/note_volume_handler.c) advances or
resumes an envelope, handles sustain and tremolo, and restores the loop
boundary when the envelope ends. The note initializer passes its
address at offset 173 to the volume callback installer. Verify the CODE
relocation and the following call together. Within the callback, WLINK
resolves 33 calls and 33 data references across six compiler records.
The channel tremolo depth lies 14 bytes into each 18-byte record.
The paired byte-register constraint preserves both cleared values until
the new control and flags are ready. It emits no instructions. All 1,004
bytes come from C.

For each campaign and prologue image, 6,144 synthetic cases matched
the native link. Each run checked all 33 call sites, 92,094 intercepted
I/O and delay events, the exact sequence of writes to each voice, the
return code, saved registers, stack and interrupt flag. The cases include
410 inactive voices, 4,123 ramps, 1,433 envelope ends and 178 sustain
events. Of the sustain events, 133 exercised tremolo.

[Silence patch notes](../src/c/silence_patch_notes.c) runs two passes
inside one critical section. The first stops each active voice whose
wave belongs to any layer of the patch. The second checks the active
flags and wave pointers again before waiting. The packed wave stride
is 73 bytes and a voice occupies 33 bytes. The empty register declarations
emit no instructions. In the first search the compiler reloads the voice
pointer into EDI while the remaining wave count stays in ECX.

Check the call from patch unload at offset 20, all four relative calls,
both voice array addresses and both 16-bit count reads. WLINK places
248 bytes. The interrupt guards account for five of those bytes and
the C compiler supplies 243. The trailing helper is excluded.

A CPU comparison used 3,840 synthetic cases per image and on the
native link. It covered zero through four layers, empty layers, wave
boundaries, voice counts from zero to 32 and both initial interrupt states.
Stop hooks could clear active flags or remove a wave pointer. Each run
recorded 3,928 stops and 1,460 waits with identical call order, memory
changes and preserved registers. No audio device was used.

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

Check the eight DMA and sixteen IRQ latch bytes, including zero for
unavailable selections. Compare the [EPB DMA table](https://github.com/fgsfds/EPB-RE/blob/58ae6627978beb381eb5af1d331b94f3ad3a3a25/src/audio/globals.c).
The C byte views allow a full zero-extended index. The compact link
preserves the hardware ranges. Bytes beyond those ranges can belong to
different neighboring fields. The DMA busy flag at +152 is also the
startup result. The IRQ selectors start at +156 and page ports at +172.

The [EPB startup entries](https://github.com/fgsfds/EPB-RE/blob/eb83600202bd6a9c99fa7612c89fa515a4d26bc1/src/audio/gfentry.inc)
give the six-byte layout. Check entries 13–15 of Lot7P's zero-based
table against the DMA, voice and timer initializers. Each has a zero flag,
priority zero and one CODE address. In the trial, verify the three OMF
fixups and DATA-to-CODE loader writes at 3,122, 3,128 and 3,134. The
loader supplies the final pointer's two high zero bytes. Check the
absolute callback at DMA startup +61 separately from the relative call
at +66. Exclude the table and alignment helpers from instruction credit.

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

For the [Gravis GF1 routines](../LICENSES/README.md#gravis-ultrasound),
start with `watcom-10.5-gf1`. It produces four-byte function alignment and
records `_TEXT` with `DGROUP` in the same LNAMES record. The page selector,
register selector and low and high data ports are consecutive words.
Check the packed voice array against the initializer and control path.
Each of the 32 records is 221 bytes. The following word is the current
DMA voice index. The timer finishes the right channel first, then scans
from the next voice to the hardware limit and wraps once. Check the
timer callback address and the index store together in the initializer.
The reset routine clears only nine bytes per ten-byte slot. It writes
the playback address before the loop end, converting 16-bit addresses
before subtracting one.

The stereo splitter uses `watcom-10.5-gf1-loop`. Check the single
DGROUP reference at +21 against the start of the voice array. The
DMA descriptor pointer at +20 of each record points to a virtual
address followed by a physical address. Only the first dword
supplies the destination for the selected channel. The 124-byte
span includes the alignment instruction before the trailing public.

[Synth volume](../src/c/change_synth_volume.c) clamps the input to
0 through 127 and stores the selected or doubled level before entering
the critical section. Verify both callers and both reads of the 128-byte
curve in the per-voice update. The loop walks 33-byte voice records and
uses the 18-byte channel record to select the synth and channel volume.
The two register identities emit no instructions. The five bytes for
PUSHF, CLI and POPF count as inline assembly. The
[channel setter](../src/c/change_channel_volume.c) uses unsigned bounds
of 1 through 127, writes channel byte 1 and scans matching active voices.

Both setters call the [per-voice update](../src/c/change_voice_volume.c).
Check its 25 DATA operands and 23 calls in both link layouts. The two
signed synth reads at +102 and +138 load a dword at -2 from the indexed
word and shift out the low half. Both table reads name the same curve.
The hardware level comes from register 0x89. Test the held third step,
the signed interpolation and the release path that suppresses a rise.
Of 1,080 bytes, the IRQ guards use five and the compiler emits 1,075.

The [pitch-bend entry](../src/c/midi_pitch_bend.c) takes the channel
in EAX and the two 7-bit data bytes in EDX and EBX. Check the dispatcher's
tail jump at +1540. Its controller writes the range that this routine reads
at +25. Range zero sets unity. Otherwise the driver interpolates between
two Q10 semitone ratios and takes the reciprocal for negative bends.
Both table operands at +154 and +168 name the same twelve dwords.
The relative field at +220 reaches the channel setter. All 232 bytes
come from C. The empty register declarations emit no instructions.

The native data module keeps all 500 bytes of the original channel
defaults together. Check the pitch range 52 bytes after the first ratio
and the separate frequency table at +500. The channel defaults must
have no loader writes in the release images.

The [tremolo calculation](../src/c/calculate_tremolo.c) uses the channel
settings when its depth is nonzero, otherwise the wave settings. Check
both calls from the voice update and note-on in each release. Its 296
bytes use the voice and channel arrays and the hardware count. The
register constraints emit no instructions. The four trailing alignment
functions are outside the credited spans.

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
loader record for the shared error word. Verify all five unload calls in
the loader and the separate call from `audio_backend_query_2d180`. The
28-byte patch holds four layer pointers at +2 and signed wave counts
at +18. Silence the notes before freeing nonzero sample addresses, then
clear the layer count before removing channel references.

Check `runtime_platform_36e0c`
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

## SpaceWare and mouse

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

## Game and renderer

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

[clip_move.c](../src/c/clip_move.c) uses `watcom-9.5b-noalias`. The
campaign passes three separate player coordinate arrays at three calls.
The prologue does so at two. Array spacing is 16 bytes in the release
and 8 in the update. The sprite caller passes adjacent X and Y fields
and separate Z and sector locals. Verify all four pointers at every call.

The wall builder writes the object and endpoint arrays. Movement alone
reads and writes the three-hit history, using indices 3 through 1. Check
both sites against the queue base. The sign test goes through EAX and EBX
using empty register contracts. Count only the 53-byte square root and
the three-byte frame release as inline assembly. The exit at `near_tag`
+1529 pops three registers and returns with RET 24.

Use `watcom-9.5b-noalias` for both entries in
[clip_trace.c](../src/c/clip_trace.c). Check the caller before using
`-oa`. At the call to +351, `clip_move` pushes the addresses of its Y
and X locals at +16 and +20, accounting for the first push. At the other
call, EAX and EDX point to +28 and +24. All four locals are separate
from the endpoint arrays written by `clip_build`. Check its count store
and the four array stores at +931 through +952. Preserve the declaration
order, the volatile winning index and the separate numerator calculation.

The nudge jumps to the 16-byte frame release in `draw_flat_planes`. The
trace releases 52 bytes before entering the three pops and RET 8 in
`draw_wall_columns`. Count that release, six absolute values and both
signed scale operations as 47 inline bytes.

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

`engine_state.c` supplies real BSS arrays to WLINK. Check their sizes,
OMF public offsets and map owners. The trial places the two register
restores together. Lot7P jumps from the end of the ART initializer to the
serial installer's exit. Check both return paths and both animation entry
points against callers in each game.

The native window module calls its own angle builder and the separate
tile loader. Verify all 320 angle and clip entries. The wall projector
uses a 256-entry sector stack and 4,096 scan slots. Check these against
the 512-byte gap before the framebuffer copy state and the 16,384-byte
stride between left and right screen coordinates. Both projector exits
discard 36 bytes before the palette restore. The collision nudge exits
on a signed positive determinant through the plane renderer's 16-byte
cleanup. Use the no-alias profile for both clip tracing entries.

The text renderers use the last six bytes of the wall column drawer.
The palette remapper uses the five-register exit at +1131 in the wall
visibility module. The map grid and line drawer share the box test's
RET 4. Assemble these returns from the same includes with NASM and WASM.
Omit their bytes from WLINK credit.
Verify the planar text call back to its own drawing entry separately
from the string length, allocation, cache reset and remapping calls
between modules. Keep Build's random seed in engine state. The runtime
generator owns a separate seed.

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

The [timer reset and segment test](../src/c/timing_and_box_test.c)
share one 365-byte Watcom 9.5b module. Six DATA references cover the ten
profiling counters, the frame count, the tick and animation counters,
and two pointers to packed serial clocks. The segment test begins at +52. Its fifth argument is the
size of the square, popped by the callee. Check both calls from the
campaign or prologue and the eight renderer jumps to the shared +359
epilogue, including atlas text and number drawing. WLINK resolves the
six DATA fields through engine BSS. Its separate renderer return helpers
receive no additional credit.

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

## Interrupts and networking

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

In WLINK the IPX sender is at +0 and the serial queue entry at +617 in
the same object. The join and leave helpers share the broadcast call.
Match the serial and IPX pointers separately from the 64-entry packet
history in engine BSS. The original runtime has CLI/RET and STI/RET
at +641 and +688. Assemble the same includes in the native register
restore module. The gates and shared exits receive no separate credit.

## Map, palette and display

[The FLI player](../src/c/fli_player.c) compiles as one 386 flat-model
module per release. The update defines `LOT7P_UPDATE` for the two input
checks and uses `-s` to omit the stack probes. The six public functions
occupy 1,186 bytes in retail and 1,174 in the update, including a 24-byte
CODE pointer table in each. Verify all 44 retail and 42 update OMF fixups
before selecting any section. Keep the frame reader immediately before
the dispatcher so Watcom can share the final five pops and RET with the
delta decoder. These modules currently contribute to the exact build only.

Check the calls from the early interface, both player calls to the reader
and the 200-scanline argument to the byte-run decoder. For chunk 16, the
player advances six bytes past the header and subtracts only four from
the copy length. Control 128 leaves the source cursor unchanged in both
decoders. A zero-length byte-run repeat still consumes the value byte.
The palette uploader transfers 256 triples and clears the overscan register.

The profiling report exits twice through the ART loader's six-register
return. Verify the ten 20-byte padded names in `engine_data` and the
74-byte format block in `shared_data`, including both bar glyphs.
Keep the timer volatile. Watcom reads it again after the zero check.

The archive loader and visibility query share the native engine arrays.
WLINK resolves the archive seek, twelve item reads, sprite reset and
insertion, and both pattern fills. The visibility query uses a 512-word
sector queue and calls the linked segment intersection routine. Its
final jump reaches a six-byte helper that restores EBP, EDI and ESI
and removes four arguments. Compare the helper with the return at +312
in the tile copy routine. Only the original tile copy earns those bytes.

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
