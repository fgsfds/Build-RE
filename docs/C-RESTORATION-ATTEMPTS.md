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
