# Floating-runtime contribution alignment

Three two-byte gaps per release are minimal linker fill between DWORD-aligned
public `_DATA` pieces. Historical OMF records establish the initialized extents:
`emu387` 122 bytes, `hook387` 2, `8087cw` 2, followed by `save8087` 8.
Each segment is USE32, class DATA, combination PUBLIC (2), alignment DWORD (5).
This evidence distinguishes linker fill from unproved structure members.

The Watcom 10.0 GA ZIP has SHA-256
`8e5869e78cda5c42b1fd5aa0675abe52ed03217b4f835bfe4a9dc133d26158aa`.
Its `LIB386/DOS/clib3r.lib` fingerprint is
`6f250d0e791ba05c6857d57de1ac5e65b6a5db7cb390a7e8f48035e5a4bd4363`, and
`LIB386/DOS/emu387.lib` is
`5b150d1cdca625eb27747b7ac182e36f5a66571e4441ccc19caccc6fbf773b5c`.
See the [published media ledger](https://github.com/second-impressions/watcom-compilers/blob/main/scripts/SHA256SUMS).
These archives are evidence only; the production source needs neither library.
They do not establish a compiler pin for future C conversion.

The historical emulator reproduces all 12,838 original code bytes in all three
releases after resolving 292 relative and 400 absolute fixups to the original
named targets. Its DATA extent and values match the independently restored
122-byte save area. The archived hook code matches US and September exactly;
EU differs first at offset `0x12`. EU's two named byte flags, their initial values
and separate BSS workspace still match. The following control-word member and
save/restore pointer member match all three releases and establish the next
DWORD boundaries. No exact EU hook-code match is claimed.

The published linker
[decodes OMF alignment](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/objomf.c#L369-L433),
[aligns the next segment piece](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/objcalc.c#L159-L188),
and measures the preceding debug contribution through the
[next piece's start](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/dbgall.c#L274-L319).
The output writer
[fills intervening space](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/loadfile.c#L1135-L1161),
using a [default zero fill](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/cmdline.c#L145-L155).
These sources are under the [Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).
The original boundaries and fill values independently corroborate that mechanism.

| Release | After emu387 | After hook387 | After 8087cw |
| --- | --- | --- | --- |
| US retail | `d05a..d05c` | `d05e..d060` | `d062..d064` |
| EU retail | `ceaa..ceac` | `ceae..ceb0` | `ceb2..ceb4` |
| September | `d246..d248` | `d24a..d24c` | `d24e..d250` |

Ranges are half-open Object 3 offsets. Each has original SHA-256
`96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7`.
None intersects a debug symbol, LE operand or LE target. The symbolic source
emits `(-CODE_ORG) & 3` zero-fill bytes. A dedicated source guard restricts it
to these proved boundaries and requires one complete `zero_alignment` range
with boundary four, exact bindings and no relocations. Tests assemble all nine
spans and reject altered extents, placements, bindings and classifications.
This adds six alignment bytes per release and no instruction credit.
