# Watcom v3 demand data

The three executables match `tools/build_powerslave.py` TARGETS by size, CRC32,
and SHA-256 before parsing. Each reports executable debug version 3.0 and
object debug version 1.3. The master header gives the size of the trailer and
the section header follows the language and selector tables.

The module's demand descriptor holds a section-relative link table offset
and a count of contiguous block links. Demand classes are locals, types,
then lines. The section starts with an 18-byte header. The following
37 little-endian u32 links point to the starts of 36 blocks and the byte
just after the final block. Adjacent links bound each block. The first
link value, `0x00a6`, is the first block's offset. The final link value,
`0xbce8`, is the first module record's offset. Link entries 0–6 belong
to locals, 7–13 to types, 14–35 to lines, and 36 is the end sentinel.
Every block has a unique module/class owner and exactly one link.
[Debugger Developers Guide](https://open-watcom.github.io/open-watcom-v2-wikidocs/wddoc.html)
[Version and structure definitions](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/watcom/h/wdbginfo.h)

All offsets below are relative to the root section. Boundaries use
half-open intervals.

| Region | Offset interval | Bytes | Contents |
| --- | --- | ---: | --- |
| Link table | `[0x0012,0x00a6)` | 148 | 36 block links and 1 end sentinel |
| Local symbols | `[0x00a6,0x21e4)` | 8,510 | 7 IPX modules, 461 records |
| Types | `[0x21e4,0x45ae)` | 9,162 | 7 IPX modules, 1,023 records |
| Line numbers | `[0x45ae,0xbce8)` | 30,522 | 22 modules, 141 segments, 4,946 records |
| Total | `[0x0012,0xbce8)` | 48,342 | Zero padding or unparsed bytes |

`inventory.log` lists all module owners, block offsets, and record counts.
Local and type definitions carry a total-length byte and a tag byte.
The schema uses typed integer fields, OMF indices, trailing names,
and structured location expressions. In a multi-operation location
expression, the low seven bits of the prefix count the prefix itself
and the encoded operations. Near routine records carry block and
stack-frame fields, a return location, and register parameter locations.
Line segments carry an address-class range offset and a count, followed
by source line numbers and code offsets relative to the owning range.
The proof checks the owner and range bounds for every entry and sees
no special source-file cues.
[Local symbol consumer](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/c/watlcl.c)
[Location expression consumer](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/c/watloc.c)

`proof.py` round-trips the field model through JSON, re-encodes the
records, derives all lengths, and builds the link table from cumulative
block sizes. It checks strict interval coverage, exact demand bytes,
and exact full debug trailers using the existing encoder for other
classes. The schema covers the forms observed in these three images.

Only local addresses vary between versions. A shared model can express
all variations using the selector and the two `profile.c` variables
`wMultiplier` and `szHexNumbers`.

| Fields changed from US retail | Count | EU delta | September delta |
| --- | ---: | ---: | ---: |
| Code base offset, selector 1 | 6 | +272 | −5,216 |
| Module variable offset, selector 3 | 76 | −44 | −38,820 |
| The two named `profile.c` variable offsets, selector 3 | 2 | −440 | +492 |

The production serializer is `tools/watcom_demand.py`; its input catalog is
`tools/inputs/debug-demand.json`. Both need only Python's standard library.
There are no historical-image imports or fallback blobs in this generation path.
The pinned expected size and SHA-256 for each release are constants in the
serializer. `tools/verify_source.py` checks them independently of assembly.
The full executable builder uses generated demand bytes and compares them with
the verified reference before writing the debug trailer. All other trailer
fields remain reference-assisted at this stage.

Schemas reject unknown fields, out-of-range integer/index fields, unsupported
records and source-file cue forms. They cover the forms observed in these three
executables. No claim is made that they encode every Watcom debug revision.

Format field names and opcode values were checked against the Open Watcom
Debugger Developers Guide and `bld/watcom/h/wdbginfo.h`, `bld/dip/watcom/c/watlcl.c`
and `watloc.c`. The latter source links below are pinned for reproducibility:

- [Debug format definitions](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/watcom/h/wdbginfo.h)
- [Local symbol consumer](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/c/watlcl.c)
- [Location expression consumer](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/c/watloc.c)
