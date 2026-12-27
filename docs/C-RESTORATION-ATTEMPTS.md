# Unresolved C restoration attempts

## Run-list returns

In [runlist.c](../src/c/runlist.c), the original cleanup and explosion
loops share the final register restores in the channel processor. Watcom
currently emits the common return in the cleanup routine. The explosion
loop has the correct 141-byte size, and the channel processor matches
through its last local pop. Resolve the sharing decision in the complete
translation unit before giving these three functions credit.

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
