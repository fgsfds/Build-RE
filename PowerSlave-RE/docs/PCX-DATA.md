# Screenshot header and DAC palette

`pcx_capture_data.s` restores a 128-byte PCX header followed by 48 bytes
of six-bit RGB palette data. All 176 bytes match the
[published Build DOS-driver declarations](https://github.com/grepwood/duke3d/blob/master/source/buildengine/dos_drvr.c),
Git blob `963b54f5b39442884242c5e664da9d2f7ca7e76f`, and all three
original executable spans. The dated source uses named fields and RGB
equations, without a raw header dump.

| Header offset | Named fields |
| --- | --- |
| 0 | Manufacturer 10, version 5, RLE encoding 1, eight bits per plane |
| 4 | Word bounds: 0, 0, 319, 199 |
| 12 | Word resolution fields: 320, 200 |
| 16 | Sixteen grayscale RGB triples, levels 0–120 in steps of 8 |
| 64 | Reserved byte 0, plane count 1, word row stride 320 |
| 68 | Three zero words for palette info and optional screen dimensions |
| 74 | Fifty-four reserved PCX filler bytes |

The final sixteen RGB triples use bit weights 42 for active color bits
and 21 for brightness. Entry six reduces green to 21 for brown. This
equation is a matching representation of the published palette. The
[capture consumer](../src/engine.s) updates geometry and writes exactly
128 header bytes. Its alternate palette path reads all 48 DAC components
and shifts each left by two. There are 24/24/25 incoming LE records and
zero outgoing operands per release. Reserved format fields receive data
credit, not instruction or alignment credit.

| Release | Header starts | Palette starts |
| --- | ---: | ---: |
| US retail | `0xaf62` | `0xafe2` |
| EU retail | `0xadb2` | `0xae32` |
| September 24 | `0xb15a` | `0xb1da` |

The shared SHA-256 is
`0cb1733a1e5bb52b091c61bcc0a510c0e675756f3a4cf35c6d21c045ca3e7f34`.
The independent [model](../tools/pcx_capture_data.py) needs only Python's
standard library. Tests pin all three assembled spans, inspect format
fields and palette semantics, reject new relocations or missing data
classification, and verify the unchanged license Git blob.

The complete Build copyright notice is preserved in
[PCX-DATA-NOTICE.txt](PCX-DATA-NOTICE.txt), and the full original license
is [BUILDLIC.TXT](../licenses/BUILDLIC.TXT), blob
`939a6f443528a0997a363cef99016533f8fe23c8`. Git retains its original
bytes and whitespace. Full builds still verify complete executable
fingerprints and equality; unresolved content prevents independent assembly.
