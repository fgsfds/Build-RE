# Unresolved C restoration attempts

## `trigdat.c` (`GetMyAngle_`, `AngleDelta_`)

Under Watcom 10.0 GA `/5r /s /or /bt=dos`, `AngleDiff_` (`30/30`), `AnglePick_`
(`27/27`), and `AngleDelta_` (`78/78`, 1-byte `edx`/`ecx` reg diff) match
sizes/structure, and `GetMyAngle_` matches the exact register assignment
(`ebx=-x, ecx=y, esi=y<<11`) at `385/383` bytes without `push edi` (`0x57`)
(`work/c-probe/batch2_c/`). Next hypothesis: force `edi` spill on
`512 - AngTable[...]` in `GetMyAngle_`.

## `aistuff.c` (September `aistuff_early.s`)

US and EU `aistuff.s` (`InitTimeSlot_`, `GrabTimeSlot_`) match 33/33 bytes under
`/5r /s /or /bt=dos`, while September `aistuff_early.s` is `154` vs `152` bytes
under both `/5r` and `/4r` due to an extra `ebp` save/restore in `GrabTimeSlot_`
(`work/c-probe/batch3_a/`). Next hypothesis: reorder loop/index variables in
`GrabTimeSlot` without CSEing `TimeSlot[(i + localclock) & 15]`.

## `record.c`, `mono.c`, `rgb.c`, `bubbles.c`, `light.c`, `mathutil.c`

- `record.c` (`/4r /s /or /bt=dos`): `GetRecord_` (`125/125`) and `PutRecord_`
  (`82/82`) match 0 diffs; `OpenRecord_` (`237/227`), `ExecRecord_` (`106/101`),
  and `CloseRecord_` (`100/102`) need `record_mode` switch/control-flow
  refinements (`work/c-probe/batch3_a/`).
- `mono.c` (`/5r /s /or /bt=dos`): `MonoInUse_` (`3/3`), `MonoClose_` (`29/29`),
  and `MonoQuery_` (`6/6`) match 0 diffs; `MonoClear_`/`CACopy_`/`CAFill_` match
  structure; `MonoOut_` is `480/534` (`work/c-probe/batch2_b/`).
- `rgb.c` (`/5r /s /otexan /bt=dos`): `792/832` (`work/c-probe/batch1_c/`).
- `bubbles.c` (`/4r /s /ox /bt=dos`): `InitBubbles_` (`41/41`) and
  `GetBubbleSprite_` (`10/10`) match 0 diffs and `DestroyBubble_` first 70 bytes
  match with the verified 1995 `spritetype` layout in `src/c/build95.h`; next
  hypothesis: increment `nFreeCount` after `nBubblesFree[nFreeCount]` store
  (`work/c-probe/batch3_a/`).
- `light.c` (`/4r /s /ox /bt=dos`): `1,815/1,816` (`15/22` functions at exact
  size including `GrabPalette_` `81/81`, `RestorePalette_` `24/24`, `FadeIn_`
  `30/30` without `<string.h>` inlining); next hypothesis: match
  `LoadPaletteLookups_`, `GetCurPal_`, `FadeToWhite_`, `FixPalette_`,
  `TintPalette_`, `SetWhiteOverscan_`, `SetOverscan_` (`work/c-probe/batch3_light/`).
- `mathutil.c` uses `#pragma aux` `FixedMul`/`FixedDiv` inline instructions.
