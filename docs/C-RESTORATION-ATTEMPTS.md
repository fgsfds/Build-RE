# Unresolved C restoration attempts

## `trigdat.c` (`GetMyAngle_`, `GetMyAngle` / `AngleDelta_`)

Under Watcom 10.0 GA `/5r /s /or /bt=dos`, `AngleDiff_` (`30/30`), `AnglePick_`
(`27/27`), and `AngleDelta_` (`78/78`, 1-byte `edx`/`ecx` reg diff) match
sizes/structure, and `GetMyAngle_` matches the exact register assignment
(`ebx=-x, ecx=y, esi=y<<11`) at `385/383` bytes without `push edi` (`0x57`)
(`work/c-probe/batch2_c/`). Next hypothesis: force `edi` spill on
`512 - AngTable[...]` in `GetMyAngle_`.

## `aistuff.c` (September `aistuff_early.s`)

US and EU `aistuff.s` (`InitTimeSlot_`, `GrabTimeSlot_`) match 33/33 bytes under
`/5r /s /or /bt=dos`, while September `aistuff_early.s` is `154` vs `152` bytes
due to an extra `ebp` save/restore in `GrabTimeSlot_` (`work/c-probe/batch1_c/`).
Next hypothesis: reorder loop/index variables in `GrabTimeSlot` without CSEing
`TimeSlot[(i + localclock) & 15]` so `ebp` is not needed.

## `record.c`, `mono.c`, `rgb.c`, `bubbles.c`, `mathutil.c`

- `record.c` (`/4r /s /or /bt=dos`): `GetRecord_` (`125/125`) and `PutRecord_`
  (`82/82`) match 0 diffs; `OpenRecord_` (`237/227`), `ExecRecord_` (`104/101`),
  and `CloseRecord_` (`100/102`) need `record_mode` switch/control-flow
  refinements (`work/c-probe/batch2_d/`).
- `mono.c` (`/5r /s /or /bt=dos`): `MonoInUse_` (`3/3`), `MonoClose_` (`29/29`),
  and `MonoQuery_` (`6/6`) match 0 diffs; `MonoClear_`/`CACopy_`/`CAFill_` match
  structure; `MonoOut_` is `480/534` (`work/c-probe/batch2_b/`).
- `rgb.c` (`/5r /s /otexan /bt=dos`): `792/832` (`work/c-probe/batch1_c/`).
- `bubbles.c` (`/4r /s /ox /bt=dos`): `1275/1278` with `InitBubbles_` (`41/41`)
  and `GetBubbleSprite_` (`10/10`) at 0 diffs; `spritetype` is 43 bytes and
  `sectortype` is 37 bytes (`filler` absent in 1995 Build headers); next
  hypothesis: make `lotag` `unsigned short` and `DoSubRunRec(short)` (`work/c-probe/batch2_d/`).
- `mathutil.c` uses `#pragma aux` `FixedMul`/`FixedDiv` inline instructions.
