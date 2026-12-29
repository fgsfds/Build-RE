# Unresolved C restoration attempts

All routines below remain assembly. Profiles are defined in the
[workflow](RESTORATION-WORKFLOW.md); detailed sources, commands, objects and
comparisons are in the listed ignored `work/` paths. Those local artifacts may
be absent from a fresh checkout. Earlier prose is recoverable from Git history.
New probes should explain the remaining mismatch rather than repeat closed
source/flag permutations. Failed compilations and partial matches earn no credit.

## Timer frequency limiter — 36 bytes (`limit_timer_frequency`)

9.5b 486/time reproduces the layout except four register MOV encodings; 9.01
386 and 10.5 size emit 32 bytes with CDQ. Neighboring task routines also use
load-form MOV/CMP/XOR, while nearby music code and its accepted C object use
store forms. Duke's `TS_SetTimer` corroborates the arithmetic, not the emitter.
Next: inspect a period prebuilt `TASK_MAN` member with this encoding fingerprint
before more register/flag variants. Evidence: `work/timer-limit-research/EVIDENCE.JSON`,
`work/timer-encoding-research/EVIDENCE.md`.

## FLI frame reader — retail 149 / patched 139 bytes (`read_fli_frame`)

Retail-only `watcom-9.5b-386-stack` trials recover the 44-byte stack check and
native register saves. A shared abort label reduces the main span from 172 to
148 bytes, but argument scheduling differs. Empty register barriers recover some
ordering and add spills; separating the cursor expression removes the count spill
but spills the framebuffer instead, retaining 24 locals versus native 20. Preserve
the six-byte return shared with the delta decoder. Next: period stack/register
lifetime policy, using the existing `stream.h` ABI. Evidence:
`work/fli-reader-research/EVIDENCE.JSON`, `work/fli-reader-lifetime-research/EVIDENCE.md`.

## FLI byte-run decoder — retail 200 / patched 190 bytes (`decode_fli_byte_runs`)

Retail includes a ten-byte stack-check prefix. Legal 10.5/9.01/9.5b/experimental
10.0 trials emit 185–227 bytes with wrong frame, parameter homes and loop order.
9.01 flat/time emits 195; an explicit guard emits 221; both retain EBP where
the original uses ESP-relative homes. EBP-constrained E1122 partial objects are
invalid. Preserve control 128's no-advance case, zero-repeat input advance and
the dispatcher's 200-line count. Next: preserved FLI source/compiler context.
Evidence: `work/fli-frame-research/`, `work/fli-byte-run-candidates/`.

## Task creation — 107 bytes (`create_task`)

9.01 emits 106, first differing at `+3` with an EBP frame, priority spill and CDQ.
9.5b emits 105 without that frame but uses ESI instead of EBP and different MOV
encoding, stores and padding. Duke task sources corroborate the 32-byte layout,
but differ in startup errors and lists. Next: period code-generation evidence
before another register/layout trial. Reference: Duke `task_man.c`/`.h` in
[historical sources](RECONSTRUCTION.md#historical-sources).
Evidence: `work/create-task-candidates/`, `work/create-task-probe{1,2}/`.

## Gravis voice interrupt handler — 124 bytes (`runtime_platform_37580`)

[Deer’s GF1WISR](https://github.com/fgsfds/Deer-RE/blob/687504c1d26d68109ce58077b62b498d2ba7c6f7/src/audio/gf1wisr.c)
with `watcom-10.5-gf1` gives the correct frame. The pending flag uses
CX instead of BX at +44, +50 and +54. Forcing BX changes the word AND to
a load, mask and store. The MIDI entry matches independently. Preserve
its compiler-provided `__GETDS` call and inline DS to ES transfer.
Evidence in `work/move26/probe279/c040` and `work/move26/probe286`.

## Voice runtime initializer — 216 bytes (`initialize_voice_runtime`)

The 32 records of 221 bytes end at the DMA voice index (`ACTIVE_VOICE_COUNT` in
the assembly). The outer loop reads the hardware limit from `VOICE_COUNT`.
Each record has fifteen ten-byte buffer entries at +67 and a callback at +217.
The closest 486 builds still put the record in ESI. The original holds the
record in EAX, buffer index in EBX, address in EDX and outer count in ECX.
Check the lifetime of EAX across the flag stores before changing the loop.
See `work/voice-runtime-init-research/{EVIDENCE,BOUND-REVIEW}.JSON` and
`work/move26/probe708/c003`.
