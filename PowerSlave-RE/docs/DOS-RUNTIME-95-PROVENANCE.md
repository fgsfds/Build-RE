# Historical runtime evidence for the last six DOS-stub bytes

The complete 10,832-byte DOS stub now assembles from symbolic source, typed
fields, generated MZ metadata and minimal alignment. Its independent SHA-256
is `b852ae395b9ad04503fc907ad03fa28ea6a17bf5f6c2be045bf96f7177592699`.
This completes the shared stub; the three game executables remain incomplete.

## Media and scope

The [published Watcom media ledger](https://github.com/second-impressions/watcom-compilers/blob/main/scripts/SHA256SUMS)
identifies `archives/watcom-9.5/discmaster/Sybase - Watcom C++ 9.5b.zip`:
32,283,906 bytes, SHA-256
`7844d74f6f6f3ce95c7a0c92f7393c5d8fa200ecf26e5069ba7e93051e21672f`.
The existing local archive was checked in full. Entries `16/02/CLIBS.DOS` and
`16/02/CLIBL.DOS` were unpacked with WPACK, without running a C compiler.

| Unpacked library | SHA-256 |
| --- | --- |
| `clibs.lib` | `39047a0482ac777e20a1254e7a648111a7e468732ac1e86e76c62007a6ee5477` |
| `clibl.lib` | `bca442add747bb8c4d0355b50450b2735dd5fc620511489370fc86281f9076b7` |

The archive launchers differ from the target. This evidence establishes
individual runtime contributions, not whole-launcher or compiler identity.
No archived object or extracted instruction/data bank is a build input.

## Complete code and fixup comparison

Every non-relocation byte matches at a unique location. Applying every CODE
fixup, including 16-bit wrapping of relative offsets, then matches each complete
contribution. DS bindings agree with the existing readable startup/runtime;
no instruction operand is patched in production.

| Member | Load start | CODE bytes | CODE fixups | Object SHA-256 |
| --- | --- | ---: | ---: | --- |
| `initrtns` | `0934` | 135 | 11 | `8f204a9b8c80c2567f74bfc2cf67ae04d68c39238b6b6500d40ea8eb0ce7c212` |
| `initargv` | `09bd` | 362 | 16 | `5715bdfc2969810b127af6e06df2e38854c36e33de56cc06e2aadd964a136a2f` |
| `doexec` | `1b20` | 577 | 11 | `75b12dc786f9c96148615039b80737b8426b3ab05de3e020ec3d76cc5655f261` |

`initrtns` resolves `__GETDS` to CS `057c`, XIB/XIE to DS `03aa/03c8`,
and YIB/YIE to `03c8/03ce`. Its internal CODE targets resolve to `0934`.
`initargv` resolves `__argc/__argv` to DS `01ea/01ec`, command/program-name
pointers to `0216/021a`, working argv/argc to BSS `0426/0428`, allocation
to CS `0c61`, and memcpy to `10ce`. All six doexec `_DATA` operands resolve
to DS `036e`; PSP and overlay-file callback resolve to DS `01f6/020e`.

## DOSSEG marker and alignment

The `initrtns` CODE contribution ends at load `09bb`. The retained `dosseg`
member has a WORD-aligned PUBLIC CODE segment of length one, public
`__DOSseg__` at offset zero, and no fixups. `cstart` explicitly declares that
external. Its word alignment places the marker at `09bc`; the next byte-aligned
`initargv` contribution starts at `09bd`. The single preceding fill byte is zero.

The [published segment-ordering source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/seg086.asm)
declares `.dosseg`, a WORD CODE segment, and a near `__DOSseg__` routine with
`ret`. Git blob: `92cec820bbefef26275395605dbb3c9b3fee9449`.
The historical member SHA-256 is
`f0717b7a929862c7faad381092832b3fb857fa1844e4ed2ddd543173686dcc10`.
`src/dos_dosseg.s` therefore emits minimal alignment and an actual RET.
These two bytes comprise one instruction byte and one alignment byte.

## Shared argument-vector allocation

Small- and large-model `argcargv` both have six stored DATA bytes with the
public `__argc` at zero and `__argv` at two. All six initial bytes are zero.
The small-model initializer's complete code and fixups bind these publics to
DS `01ea/01ec`. The final word is therefore inside the shared allocation.

Large-model `initargv` establishes the four-byte argv slot's meaning: operand
`__argv+2` stores BX at CODE `0052`, while `__argv` stores AX at `0056`;
`les bx,[__argv]` at `0064` and `lds ax,[__argv]` at `0093` load far pointers.
Further `__argv+2` accesses appear at operand offsets `0082`, `00af`, `00ba`.
The small-model consumer uses only the offset word. DS `[01ee,01f0)` is restored
as the reserved segment word of this common historical allocation, without
claiming that the small-model program uses a live far argv pointer.

Member SHA-256 pins: small `argcargv`
`4d3bda2c41b0e6f04422595f126a8470df36a82fd7ef30ad7f1345b47cecc58a`;
large `argcargv`
`9de59fbf443967700fa0ff35d9909f895644a8d4795f5b872b4419fb18340c2c`.

## Overlay mode declaration

The exactly matched `doexec` contribution has a ten-byte DATA allocation.
Its public `___p_overlay` is at zero, `___exec_para` at two. Every DATA fixup
agrees on DS `036e`, and the complete ten bytes match the stored allocation.
The [published doexec source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/process/a/doexec.asm)
explicitly declares `___p_overlay dw 2` before the loader reservation count.
Git blob: `ae504a519d68049e9ecf41b048d9b2f0cb06bf36`.
DS `[036e,0370)` is emitted as a named word initialized to 2.

Source-family notices and license are retained in
[DOS-DGROUP-NOTICE.txt](DOS-DGROUP-NOTICE.txt), the new source header, and
[SYBASE-OPEN-WATCOM.txt](../licenses/SYBASE-OPEN-WATCOM.txt). Reconstructed
declarations are modifications dated 2026-11-25. Historical binaries are
analysis inputs only. Whole-stub construction and its pinned hash are checked
without reading the original stub; complete-file game acceptance and input
auditing remain separate requirements.
