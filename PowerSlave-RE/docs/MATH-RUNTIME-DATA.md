# Math-runtime text, constants and pointers

The source adds 16 / 399 / 16 bytes for US / EU / September: typed data plus
two proved alignment bytes in EU. Original source notices, per-file credits and
the reconstruction date are retained in the assembly and
[MATH-RUNTIME-NOTICE.txt](MATH-RUNTIME-NOTICE.txt), under the
[Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).

| Fields | US / September bytes | EU bytes |
| --- | ---: | ---: |
| Complete ASCIIZ `inf` and `nan` tokens | 8 | 8 |
| Binary64 floor correction -1.0 | 8 | 8 |
| Binary64 FDIV tolerance 1e-8 and DOS lower comparison bound -1.0 | 0 | 16 |
| 23 function-name strings and their 23 pointers | 0 | 200 |
| Six diagnostic strings and seven error-pointer slots | 0 | 161 |
| Default math-error callback pointer | 0 | 4 |
| Minimal DWORD contribution alignment | 0 | 2 |

`nan_inf` contains text, not an inferred floating-point bit pattern. The
numeric fields use IEEE binary64 encoders. Published floor/chipbug declarations
and the original qword operands establish their widths and values. The
`leadzero` lower bound is derived from the original DOS qword comparison with
-1.0 and its paired upper comparison using FLD1; no exact published leadzero
member match is claimed.

The archived Watcom 10.0 GA math2err contribution reproduces its 108-byte
function-name pool, 92-byte pointer bank and complete 229-byte code contribution
after linking. Published function definitions establish the ordered 23 names.
The diagnostic strings total 133 new bytes. The existing five-byte ` in `
ASCIIZ separator retains its separate registration and receives no second credit.
`_Msgs` has seven dword slots: one null followed by six named string pointers.
The callback has its own named Object 1 target.

EU retains exactly 30 outgoing records: 23 function-name pointers, six diagnostic
pointers and one callback. Every source site, kind, flag, object, offset and page
is validated, including physical Object 3 page rebasing. The complete LE catalog
keeps original record order. The archived `_matherr` code swaps two independent
MOVs relative to EU; archived nan_inf code also differs for EU. Their stored
data and original LE evidence match, without claiming byte-identical code or
establishing a compiler pin for C conversion.

The archived `_matherr` CONST extent is 138 bytes including the existing
separator. The following historical istable CONST2 piece has DWORD alignment
and matches its complete 257 declared bytes. The intervening two original zeros
are thus minimal linker fill, not extra string or structure storage. This uses
the [proved Watcom placement mechanism](WATCOM-DATA-ALIGNMENT.md).

The pure model encodes named text, numeric values and pointer slots without
an original, library, catalog or source dependency. A source-specific guard
requires exactly one whole typed or alignment range for each selector. This
also protects the alignment-only selector from missing-classification escapes.
Tests assemble all 14 placements and check types, pointer descriptors, rejected
changes, page translation and independent generation. No instruction credit is added.

| Release | Independent aggregate SHA-256 in selector order |
| --- | --- |
| US / September | `c4495ed2432c78a5acbf29b2774e35666e21556b7a39bc36899dc60febb0c09c` |
| EU | `4c24cc24a710eaa95ff94b7ce19ee71a3d2aaa79ad6616bf444690c8d10cd87f` |

Historical media and library fingerprints are recorded in
[runtime alignment](WATCOM-DATA-ALIGNMENT.md) and
[DOS runtime state](DOS-RUNTIME-STATE-DATA.md). Primary source files below are
pinned to Open Watcom commit `ea9d6d3f47b163555dc12174dd367316c18a168b`.

| Source | Git blob SHA-1 |
| --- | --- |
| [nan_inf.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/mathlib/old/nan_inf.c) | `f7d8cd762b1999172660c7dd30af1cdc03db7f23` |
| [floor.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/mathlib/c/floor.c) | `cd45b62a8bb5a3dc4fe8b412791ee90108adf311` |
| [chipbug.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/intel/c/chipbug.c) | `6866308efb9c9fd8e2fdaa6f30630af287b793c9` |
| [_matherr.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/mathlib/c/_matherr.c) | `c56c1a554c6b223696771c498d036f4b22a7a4fd` |
| [_mathfun.h](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/watcom/h/_mathfun.h) | `e2665bcaf90027bc82bcdf2d703407bee09b4db7` |
