# Animation library

[animlib.c](animlib.c) combines the eleven GPL helpers from
[Deer-RE](https://github.com/fgsfds/Deer-RE/tree/e9b195928c723631bbddd1959018ca19dd2a883b/src)
adapted from [Redneck Rampage ANIMLIB.C](https://github.com/NBlood/Redneck-Rampage-RE/blob/main/ANIMLIB.C).
The source retains the notices. See [the GPL text](../audio/COPYING).
EPB uses direct or intrinsic copies in place of the donor's debug wrapper.
The two sets of state, diagnostic strings and call targets come from EPB.

| Contribution | Primary | Secondary |
| --- | ---: | ---: |
| Compiler packing | 1 | 4 |
| State extent | `0x20992` | `0x20994` |
| State storage | Supplied by caller | MACT SafeMalloc and SafeFree |
| Page copy | CRT memcpy | Watcom intrinsic |
| CODE | 1,045 | 1,005 |
| Interprocedural alignment | 92 | 10 |
| C instruction bytes | 953 | 995 |
| Loader records | 35 | 31 |

The secondary build defines `ANIM_SECONDARY`. It exports distinct names
and uses its own data. Both builds call the primary check, page lookup,
page load, renderer, decoder and draw helpers. The secondary frame entry
therefore returns its own image address after drawing into primary state.
The retained [primary](../animation_primary.asm) and
[secondary](../animation_secondary.asm) controls independently verify the
code and original relocation sites. Nine zero bytes before each object
and three after the primary belong to the gaps between adjacent objects.

The code assumes valid LPF page counts, in-range offsets and bounded
decoded output, as well as the DOS compiler's unsigned plain characters
and little-endian packed fields. The [isolated checks](../../tools/check_animlib.py)
exercise both layouts and all entry points with synthetic buffers. They
intercept MACT error, allocation and release calls and the external CRT
copy. The intrinsic copy and every call between the modules run directly.
