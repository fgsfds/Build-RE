# Archived constant contribution boundaries

Five independently bounded CONST contributions add eight alignment bytes per
release. `src/archived_const_alignment.s` emits only `(-CODE_ORG) & 3` zero bytes.
`tools/watcom_data_alignment.py` permits exactly the fifteen proved origins and
requires one complete `zero_alignment` range, boundary four, exact bindings,
valid physical-page rebasing, no relocations and the generated fill value.
No original object, executable or ignored research file is a build input.

## Original contribution declarations

The [archived AIL library](https://github.com/FoxAhead/IDA-Projects/blob/210ba1a91b7ad4b3fb32219a349fd1cd85dc4c2f/Ascendancy/AIL.LIB)
has size 134,144, Git blob `ad953cd077044bc831044139189555f2a945397d` and SHA-256
`095bd76a3336d3d378f0636dd8cb8e9f7588a97f83d0db981be94525e8eb226d`.
Its OMF records declare these CONST extents:

| Contribution | Declared bytes | Following contribution | Minimal fill |
| --- | ---: | --- | ---: |
| ailxdig.c | 42 | ailsfile.c | 2 |
| ailsfile.c | 162 | ailss.c | 2 |
| ailss.c | 363 | ailxmidi.c | 1 |
| ail.c | 238 | dllload.c | 2 |

Both contributions in each pair declare DWORD alignment, PUBLIC combination
and USE32. The separate [DLLLOAD.OBJ](https://github.com/FoxAhead/IDA-Projects/blob/210ba1a91b7ad4b3fb32219a349fd1cd85dc4c2f/Ascendancy/Miles%20AIL%20and%20VFX/vfx119/VFX_115/DLLLOAD.OBJ)
establishes the last pair's following alignment. It has size 8,654, Git blob
`083b42b5476ba45326e4edb5b35d49931cea39bc` and SHA-256
`ab72273b43add812468800cb80192a4f15889aa882b4b92ef76c67a719eb544b`.
Its three-byte CONST body matches every target. Its code and DATA extents differ;
no whole-module identity or additional field is claimed from that object.

The complete archived CONST bodies for ailxdig.c, ailsfile.c and ail.c match
all three target contributions below their declared ends. The ailss.c body has
seven internal literal-tail differences; those remain excluded. Its already
registered final 23-byte literal ends at the original declared boundary and
matches the archive. Neither internal differences nor following bytes are
copied into production source.

The separately pinned MACT386 library supplies `zone.c` (1,207 CONST bytes),
followed by DWORD-aligned PUBLIC USE32 `wad.c`. Archive, extraction and library
fingerprints are recorded in [keyboard contribution evidence](KEYBOARD-CONST-ALIGNMENT.md).
The zone member SHA-256 is
`a959a4bff8c87c5140034d461188cdb7fef6c914ffd7499baee125c48dcf29b8`;
the wad member SHA-256 is
`88daee29c80cc8afb96dfaa1613ca2b93199370a1d8e0ffeb8b6ee7244f90e04`.
All already registered zone constant bytes match at their original offsets.
The final 31-byte diagnostic ends at the declared contribution end. One byte
of minimal DWORD fill follows it. The [grouped retention generator](SDK-RECORD-RETENTION.md) separately
establishes 28 interior zone bytes and eleven ailss.c bytes. The seven
differing ailss.c positions remain unregistered.

## Original placement and fill

The preceding registered literal's terminator, declared OMF extent and actual
following contribution boundary agree for each pair in every pinned executable.
The [linker alignment and zero-fill rule](WATCOM-DATA-ALIGNMENT.md) therefore
generates these gaps. None intersects an outgoing LE operand or incoming target.

| Contribution end | US retail | EU retail | September 24 | Bytes |
| --- | --- | --- | --- | ---: |
| ailxdig.c | 5b22..5b24 | 5936..5938 | 5d4e..5d50 | 2 |
| ailsfile.c | 5bc6..5bc8 | 59da..59dc | 5df2..5df4 | 2 |
| ailss.c | 5d33..5d34 | 5b47..5b48 | 5f5f..5f60 | 1 |
| ail.c | 602e..6030 | 5e42..5e44 | 625a..625c | 2 |
| zone.c | 40e7..40e8 | 3efb..3efc | 4313..4314 | 1 |

Offsets are hexadecimal Object 3 addresses and intervals are half-open. The
original one-byte fill SHA-256 is
`6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d`;
the two-byte fill SHA-256 is
`96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7`.

Source tests assemble all fifteen gaps and check original pins, complete
classification and relocation absence. They reject interior placements,
extended fill, altered values, bindings, boundaries and page contexts. An
isolated model check requires no original library or ignored packet. These
eight bytes earn alignment credit and no instruction credit. The complete
reference-assisted builder remains dependent on the unrestored intervals.

Four additional [runtime contribution boundaries](RUNTIME-CONST-ALIGNMENT.md)
add eight alignment bytes per release. The shared validator and regression
suite cover all nine accepted boundaries, 16 bytes per release, while retaining
the original declarations and exclusions described above.
