# Grouped SDK record retention

`sdk_record_retention.py` generates 39 nonzero bytes per release: 28 inside
zone.c CONST and eleven inside the Miles ailss.c CONST contribution. It uses
the independently established [record-retention rule](KEYBOARD-RECORD-RETENTION.md)
with semantic fields already restored from complete consumers. It reads no
original executable, SDK library, ignored evidence packet or tail-value table.
These bytes receive generated-data credit only.

## Source inputs and layouts

The pinned [MACT archive](KEYBOARD-CONST-ALIGNMENT.md) supplies zone.c member
SHA-256 `a959a4bff8c87c5140034d461188cdb7fef6c914ffd7499baee125c48dcf29b8`.
Its seven records cover `[0,187)`, `[187,374)`, `[374,561)`, `[561,737)`,
`[740,927)`, `[927,1105)` and `[1105,1207)` relative to CONST. Twenty complete
plain-text and diagnostic fields supply 1,176 semantic bytes. The first record
fully overwrites the initially unknown payload buffer. All 28 explicitly stored
gap bytes become determined from earlier literal writes, and match the archive
and all three pinned originals. The three omitted internal bytes and one
terminal byte were independently restored as alignment and are not counted again.

The [Miles archive](ARCHIVED-CONST-ALIGNMENT.md) has Git blob
`ad953cd077044bc831044139189555f2a945397d` and SHA-256
`095bd76a3336d3d378f0636dd8cb8e9f7588a97f83d0db981be94525e8eb226d`.
Its ailss.c member SHA-256 is
`629dc8b268d567678c529f7f03349a62b158999bc8db774dcc4e76558b0cb07c`.
Records cover `[0,173)`, `[173,360)` and `[360,363)`. Existing plain-text,
protocol and fixed/ASCIIZ fields supply 345 semantic bytes. Eleven gap bytes
become determined; all eleven match the archive and originals. The remaining
seven explicit positions stay unknown and unregistered. Terminal alignment is
separate. The different archived XMIDI extent, 583 versus 524 target bytes,
was rejected rather than adjusted to fit.

## Generation and scope

The model starts a 187-byte payload buffer entirely unknown. For each record it
writes only established semantic fields. Any unmodelled position outside an
eligible minimal DWORD gap erases knowledge. An output byte is eligible only
between complete established fields and only if its value comes from an earlier
record's semantic write. There is no configurable initial state or fitted tail
data. Record origins come from typed contribution layouts; record extents are
independently archived metadata, not output-byte lists.

The archived schedules are bounded generation rules. Original target OMF files
are unavailable; matching layouts, semantic writes and every generated output
support the transferred rule without asserting whole-object or exact compiler
identity. Unknown positions receive no credit, including zero-valued ones.

There are nineteen disjoint groups per release, each independently pinned to
its original SHA-256 and free of incoming LE targets or intersecting outgoing
operands. Strict validation checks source, release, selector, origin, bindings,
extent, classification, body and absence of relocations. The immutable generated
groups are cached per release; no source or oracle bytes are cached from binaries.

Tests assemble all 57 spans through the registered build hook, compare original
manifest pins, reject altered layouts and fixups, and generate in isolation with
only eight Python modules and three semantic catalogs. The grouping shares one
all-release acceptance run. Independent complete-file matching remains incomplete.
