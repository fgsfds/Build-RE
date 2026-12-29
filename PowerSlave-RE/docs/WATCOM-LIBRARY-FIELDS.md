# Historical Watcom library fields

Nine typed spans restore 80 data bytes per release. Matching Watcom 10.0 GA
OMF contributions establish every stored extent, symbol and outgoing fixup.
The published source family establishes the field meanings. Source notices,
per-file contributor credits and the modification date are retained in the
assembly and [WATCOM-LIBRARY-FIELDS-NOTICE.txt](WATCOM-LIBRARY-FIELDS-NOTICE.txt),
under the [Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).

| Group | Fields | Bytes |
| --- | --- | ---: |
| environ | Null environment-vector and per-variable-flag pointers | 8 |
| argcv386 | Zero argument-count dword and null argument-vector pointer | 8 |
| cstrt386 `_NULL` | Three explicit sentinel bytes of one, followed by zero | 4 |
| cstrt386 `_DATA` | Null GDA pointer, information-selector word `0x20`, zero-base-selector word zero | 8 |
| nmalloc | Two null mini-heap pointers and a zero cached-largest-size dword | 12 |
| heapen | Heap-growth-enabled dword one | 4 |
| amblksiz | Historical initial allocation-size dword sixteen | 4 |
| exit | Three named shutdown callback pointers | 12 |
| dosret | Twenty signed DOS-to-errno translation entries | 20 |

The archived GDA pointer and the original dword accesses corroborate a field
omitted from the newer startup source. The stored allocation size is **16**,
not the newer source's 4096. Original initialization later writes 32768;
that runtime update does not change the stored initializer restored here.
No padding, extra bytes before a table, or BSS receive credit.

Exit callbacks preserve the separate `_null_exit_rtn_` and
`__null_int23_exit_` names even though both resolve to the same one-byte RET
per original release. The three descriptors are kind 7, flags 16, Object 1,
at offsets zero, four and eight, with the original target and page.
Their targets are 400363 / 400635 / 395776 for US / EU / September.

The GA `H/errno.h` SHA-256 is
`380a36f1051a81f74ff974efdd1f4a0d67504c451315024b7f761c86b434cf65`.
It establishes historical `EXDEV = 8`. DOS table row 13 is -1 and row 15 is
EXDEV; newer source uses ERANGE and ENODEV respectively. The model preserves
the historical meanings and values, including the signed fallback -1 at row 19.
The original indexed dword operand points three bytes before `_xlat`; SAR 24
extracts and sign-extends the intended table byte. Those preceding bytes are
not included. Each release has 60 direct offset-target incoming records, one
separate Object 3 selector-only reference, and this one biased operand. A
selector-only reference encodes no target offset and does not identify the
sentinel's address. The sentinel instead has explicit source and OMF proof.

Historical archive and CLIB3R fingerprints are recorded in
[Watcom alignment evidence](WATCOM-DATA-ALIGNMENT.md). Independent aggregate
80-byte pins are:

| Release | SHA-256 |
| --- | --- |
| US | `b8e54180aff182e4026d173438dea551f0aeb65edfbf142e1f43ad2aec83a762` |
| EU | `976954faa71f5c1ab6d8684cee33a2eb76c044f6fd133e45e585e7a91357d720` |
| September | `92b8a6c888bf82ea9405e82deb5950cce3510b96a5e3292ea6911fe9c5a480dd` |

The model packs named, typed fields and symbolic errno rows without reading
an original, library, catalog or source file. Its guard validates complete
span classification, placement, bindings, values and every relocation field,
including physical page rebasing. Tests assemble all 27 instances, verify DOS
defaults, reject extensions and changed descriptors, and exercise isolated
generation. This adds data coverage and no instruction or C credit.

The following primary sources are pinned to Open Watcom commit
`ea9d6d3f47b163555dc12174dd367316c18a168b`.

| Source | Git blob SHA-1 |
| --- | --- |
| [environ.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/environ/c/environ.c) | `013a424f1dd77f319fa0a50636a5c886d6b7927b` |
| [argcv.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/c/argcv.c) | `c30dafdabbf584b1e0d6e2ad7184a66e83c63f84` |
| [cstrt386.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/cstrt386.asm) | `0557fda39402dd5bdcccbacc1b03074c220c616a` |
| [nmalloc.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/heap/c/nmalloc.c) | `5c5349de92415b8df830c6c0d537f450ceddee95` |
| [heapen.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/heap/c/heapen.c) | `bc95d69196172130eb5574ec7128cd74fb7d0560` |
| [amblksiz.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/heap/c/amblksiz.c) | `edeed9b7fb62914a1fbea51f365652e4e79446ce` |
| [exit.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/c/exit.c) | `d2c05d46d32e4d0a0908b8f6f38e7d89cc9f81ef` |
| [dosret.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/_dos/c/dosret.c) | `2b3f0bdfa035c65209356de14e79cfdd2cc18f10` |
