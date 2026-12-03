# Unresolved C restoration attempts

## `trigdat.c` (`GetMyAngle_`, `AnglePick_`, `AngleDelta_`)

Under Watcom 10.0 GA `/5r /s /ox /bt=dos`, `AngleDiff_` matches all 30/30 bytes
and `GetMyAngle_` matches the exact 383-byte size, but `GetMyAngle_` swaps
`ebx`/`edx` at entry and omits `push edi` (`0x57`), while `AnglePick_` (`27` vs
`25` bytes) and `AngleDelta_` (`78` vs `80` bytes) differ in `short`/`int`
promotion around `AngleDiff` and `abs_` (`work/c-probe/wat100_tc3/`). Next
hypothesis: inspect `GetMyAngle_` register lifetimes for the `edi` spill on
`512 - AngTable[...]` and test `short AngleDiff(int, int)` vs `AnglePick`
return promotion.

## `aistuff.c` (September `aistuff_early.s`)

US and EU `aistuff.s` (`InitTimeSlot_`, `GrabTimeSlot_`) match 33/33 bytes under
`/5r /s /or /bt=dos`, while September `aistuff_early.s` is `154` vs `152` bytes
due to an extra `ebp` save/restore in `GrabTimeSlot_` (`work/c-probe/batch1_c/`).
Next hypothesis: reorder loop/index variables in `GrabTimeSlot` without CSEing
`TimeSlot[(i + localclock) & 15]` so `ebp` is not needed.

## `record.c`, `mono.c`, `rgb.c`, `mathutil.c`

Initial probes (`work/c-probe/batch1_c/`, `work/c-probe/batch1_d/`) are close in
size (`record.c` `650/637`, `mono.c` `612/658`, `rgb.c` `792/832` under `/otexan`)
but need per-function disassembly diffs; `mathutil.c` also uses `#pragma aux`
`FixedMul`/`FixedDiv` inline instructions. Next hypothesis: diff `GetRecord_`,
`PutRecord_`, `OpenRecord_`, and `RGB_MakeWeightTable_` function-by-function
using `omf_sections` publics.
