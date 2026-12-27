# Unresolved C restoration attempts

## Run-list returns

In [runlist.c](../src/c/runlist.c), the original cleanup and explosion
loops share the final register restores in the channel processor. Watcom
currently emits the common return in the cleanup routine. The explosion
loop has the correct 141-byte size, and the channel processor matches
through its last local pop. Resolve the sharing decision in the complete
translation unit before giving these three functions credit.

## `mono.c`, `bubbles.c`, `mathutil.c`

- `mono.c` (`/5r /s /or /bt=dos`): `MonoInUse_` (`3/3`), `MonoClose_` (`29/29`),
  and `MonoQuery_` (`6/6`) match 0 diffs; `MonoClear_`/`CACopy_`/`CAFill_` match
  structure; `MonoOut_` is `480/534` (`work/c-probe/batch2_b/`).
- `bubbles.c` still differs in `BuildBubble_` and `FuncBubble_`. Resolve their
  assertion text and argument order before tuning register allocation.
- `mathutil.c` uses `#pragma aux` `FixedMul`/`FixedDiv` inline instructions.
