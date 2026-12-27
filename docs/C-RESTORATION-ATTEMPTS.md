# Unresolved C restoration attempts

## `aistuff.c` (September `aistuff_early.s`)

US and EU `aistuff.s` (`InitTimeSlot_`, `GrabTimeSlot_`) match 33/33 bytes under
`/5r /s /or /bt=dos`, while September `aistuff_early.s` is `154` vs `152` bytes
under both `/5r` and `/4r` due to an extra `ebp` save/restore in `GrabTimeSlot_`
(`work/c-probe/batch3_a/`). Next hypothesis: reorder loop/index variables in
`GrabTimeSlot` without CSEing `TimeSlot[(i + localclock) & 15]`.

## `record.c`, `mono.c`, `rgb.c`, `bubbles.c`, `mathutil.c`

- `record.c` (`/4r /s /or /bt=dos`): `GetRecord_` (`125/125`) and `PutRecord_`
  (`82/82`) match 0 diffs; `OpenRecord_` (`237/227`), `ExecRecord_` (`106/101`),
  and `CloseRecord_` (`100/102`) need `record_mode` switch/control-flow
  refinements (`work/c-probe/batch3_a/`).
- `mono.c` (`/5r /s /or /bt=dos`): `MonoInUse_` (`3/3`), `MonoClose_` (`29/29`),
  and `MonoQuery_` (`6/6`) match 0 diffs; `MonoClear_`/`CACopy_`/`CAFill_` match
  structure; `MonoOut_` is `480/534` (`work/c-probe/batch2_b/`).
- `rgb.c` (`/5r /s /otexan /bt=dos`): `792/832` (`work/c-probe/batch1_c/`).
- `bubbles.c` still differs in `BuildBubble_` and `FuncBubble_`. Resolve their
  assertion text and argument order before tuning register allocation.
- `mathutil.c` uses `#pragma aux` `FixedMul`/`FixedDiv` inline instructions.
