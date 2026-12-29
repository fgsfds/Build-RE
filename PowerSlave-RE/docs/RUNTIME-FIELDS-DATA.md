# Scanner masks, runtime state and hexadecimal fields

These declarations add 73 named data bytes and five independently proved
alignment bytes per release. All generators operate without an original,
library, input catalog or published source file. The full build still needs
reference bytes for other unrestored intervals.

## Character masks and saved selector

`__Bits` and `_lst_mask` are separate eight-byte tables, each generated as
`1 << bit` for bit indices zero through seven. Original masked-byte users
establish the element width and count. Both complete historical CONST2
contributions match all three originals. They retain separate storage and
receive sixteen data bytes of credit.

The stored `SS_seg` is the explicitly declared zero word at the start of
the historical stack module's DATA contribution. Original initialization
stores SS and stack checking compares the saved word. The existing diagnostic
string remains separately registered. Archived bits code (62 bytes) and stack
code (72 bytes) match all three originals after resolving their operands.
Archived scanner code differs; only its matching declared mask data is claimed.
There are seven incoming records and no stored fixups per release.

## Runtime defaults and callback

| Field | Named bytes | Alignment bytes |
| --- | ---: | ---: |
| `__8087` and `__real87`, both zero byte flags | 2 | 2 |
| `_nexttok`, null tokenizer cursor pointer | 4 | 0 |
| `_next`, unsigned random state initially one | 4 | 0 |
| `___umaskval`, zero permission-mask dword | 4 | 0 |
| `___WD_Present`, zero debugger-present byte | 1 | 3 |
| `___abort`, original terminate callback pointer | 4 | 0 |

The actual archived successor pieces establish minimum DWORD fill:
`strerror` DATA68 follows the two FPU bytes and `ftos` DATA4 follows the
debugger flag. The full 68-byte successor is reproduced after resolving all
sixteen historical pointer operands. This is two bytes of FPU fill, rather
than treating `__real87` as padding. Neighboring unexplained abort bytes remain
excluded. See the [linker mechanism](WATCOM-DATA-ALIGNMENT.md).

The archived tokenizer matches the first 149 code bytes of original debug
contributions measuring 150 / 150 / 161 bytes; their remaining text or tail is
outside that comparison. EU abort code also differs in setup order at offset
seven. The complete data fields and original descriptors match. The old abort
default points to `__terminate_`, preserving the historical binding instead of
the newer source's null initializer. Its sole outgoing descriptor is kind 7,
flags 16, Object 1, with the original target and page per release.

Open Watcom sources below are pinned to commit
`ea9d6d3f47b163555dc12174dd367316c18a168b`. Full notices, modification dates and
per-file contributor years are preserved in the assembly,
[SCAN-STACK-NOTICE.txt](SCAN-STACK-NOTICE.txt) and
[RUNTIME-SCALARS-NOTICE.txt](RUNTIME-SCALARS-NOTICE.txt), under the
[Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).
Historical archive fingerprints are recorded in
[runtime alignment](WATCOM-DATA-ALIGNMENT.md).

## Hexadecimal alphabet pointer and place values

The published HMI
[PROFILE.C](https://github.com/ExiguusEntertainment/AmuletsArmor/blob/848248804c70339b87d682cb4999ed3b35ca84ca/Source/PROFILE.C)
declares a near `szHexNumbers` pointer to `0123456789ABCDEF` and eight
`wMultiplier` values. Its companion
[SOSDEFS.H](https://github.com/ExiguusEntertainment/AmuletsArmor/blob/848248804c70339b87d682cb4999ed3b35ca84ca/Include/SOSDEFS.H)
defines W32 as unsigned int and PSTR as a near char pointer. Their USE32 widths
and the original symbol boundaries establish a four-byte pointer and eight
four-byte coefficients, exhausting the original 36-byte contribution.

The emitter generates each coefficient as `16 ** place`, for places zero
through seven. The original alphabet, including its terminator, already lies
within registered plain-text source and receives no duplicate credit. Two
incoming LE records encode the group's origin: a direct alphabet-pointer
load and a biased coefficient-table base. With remaining digit count N=1..8,
the indexed dword at base+4*N selects `wMultiplier[N-1]`; the hex-index helper
preserves the index register. This is a live consumer of the declared table.
The outgoing record initializes the alphabet pointer with kind 7, flags zero,
Object 3. No source functions are included in the restoration.

The exact raw Git blobs are `307116467d4c1f36a080ea7297d238f4c4536c28`
and `172c7ea84b909c8c9c03c746ffec7ce24c06c48a`. SHA-256 fingerprints are
`5fdbdcd3adc5a5e091fb2783b761257a5a06266dfb11f91021afd9e3f1bbeb5a` and
`8ccd6a5a8aa7d8fd0b238c44fadf92902f3a90a703c568f1aac82f9539d75f3d`.
The reference notices credit HMI, Inc. (1993–95) and Human Machine Interfaces
(1993, 1994); they are preserved in
[HMI-HEX-NOTICE.txt](HMI-HEX-NOTICE.txt) and the assembly. This arithmetic
reconstruction makes no GPL attribution for those reference files.

## Validation

Each named source guard requires the complete typed ranges, original extents
and bindings. Runtime alignment is separately classified and must minimally
reach its proved boundary. Both stored pointer descriptors require all six
fields, including the physical Object 3 page adjustment. Independent body and
origin hashes guard every placement. Tests assemble all 30 instances, check
semantic defaults and biased indexing, reject changed fields, missing
classification and relocation pages, and generate all 78 bytes in isolation.
Instruction and C coverage are unchanged.

| Open Watcom source | Git blob SHA-1 |
| --- | --- |
| [stk386.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/stk386.asm) | `112455dd1a648f1c7b8e717df3142a3192510bcd` |
| [bits.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/string/c/bits.c) | `0a14807576d544423f3e04167ba8738528697b60` |
| [scnf.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/streamio/c/scnf.c) | `91ab60d62070f2be5d67b3c5fbe1e254eaa150e3` |
| [setbits.h](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/h/setbits.h) | `678cf60d3fb1bc1e7f0bcf0b4e75d8a5432a90a4` |
| [_8087386.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/_8087386.asm) | `5fc0c76cafeb3d052ba02deb59c16d47f8462620` |
| [strtok.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/string/c/strtok.c) | `a4a7b23ba1b2bccb327ddf2cc35dbf8856351cb3` |
| [nexttok.h](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/string/h/nexttok.h) | `12b934c7d55006f319312bc987a907d584fe4ff4` |
| [rand.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/math/c/rand.c) | `af8ce9f145fb1f60f38e84d70aec2daf0b9fb978` |
| [randnext.h](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/math/h/randnext.h) | `aeb1763605a80e02820b8e81f28c08f5abf49cab` |
| [umaskval.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/handleio/c/umaskval.c) | `efce68752abf8e295eeccf5da0ae042ccbce8192` |
| [enterdb.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/c/enterdb.c) | `3d576b1609bc227785c10d276fb31bb5aac3879c` |
| [enterdb.h](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/watcom/h/enterdb.h) | `c4293ea628e31f592b7a9fe9fbca6888e16f3ac5` |
| [abort.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/process/c/abort.c) | `004c4102fa9c44c2f671c01b77cfda70369706d4` |
