# Source-backed XMIDI tag data

Fourteen additional data bytes per release come from six C literal terminators
and eight bytes retained from earlier semantic writes. Seven are nonzero.
No padding after a tag is assumed to be zero. Nineteen initial or retained
unknown positions and the final contribution byte remain excluded.

The independently preserved Miles SDK supplies explicit C literal arguments
for FORM, CAT (with its trailing space), XMID, TIMB, RBRN and EVNT. Each C
literal has a language-defined trailing NUL. The four-character comparisons
in the target alone establish only four bytes; the independent declarations
provide the additional terminator evidence.

Both sources are from sigmaco/milesss-v6.5c commit
`af7c8fdfee9a268c00483134cb641d471a402210`:

| Source | Git blob | SHA-256 |
| --- | --- | --- |
| [dos/MSSXMIDI.C](https://github.com/sigmaco/milesss-v6.5c/blob/af7c8fdfee9a268c00483134cb641d471a402210/dos/MSSXMIDI.C) | `c787b71b55e4cc717564888b028a5ef6caf04f8f` | `f6b72c15ace8093eb71c6fed3ad3d9c39b0bc845ea8437554eee17e58e588965` |
| [shared/miscutil.cpp](https://github.com/sigmaco/milesss-v6.5c/blob/af7c8fdfee9a268c00483134cb641d471a402210/shared/miscutil.cpp) | `542c7400b48cc3551c01cf0d6596837199806e63` | `7328c0a732b67c4b1f8bf413ed7248ebb0dd9109f3900140e4671721ea16ce75` |

Full source files round-trip to those Git blob hashes. The DOS source preserves
its original 1994 through 1997 revision history. These are later original SDK
sources, not a claim of complete target-library or compiler identity.

The first three declarations belong to XMI_find_sequence. Both source and
target test FORM/CAT at the image cursor, read the big-endian length at +4,
test XMID at +8, special-case sequence zero in a single FORM, and traverse
CAT children from +12 using eight plus the big-endian length.

The last three declarations belong to AIL_API_init_sequence. Both clear the
TIMB/RBRN/EVNT pointer fields, traverse child chunks from +12, assign the
corresponding pointer on a tag match, and reject a missing EVNT chunk. All
24 original caller contexts, eight per release, were checked directly against
the pinned originals. The later helpers differ: case-insensitive or memory
comparison replaces target strncmp. Only the literal declarations transfer;
no helper implementation or whole SDK identity is asserted.

The generator completes the six existing named tags with their C terminators,
then uses the established 29/40-byte chunks, 16-byte reservation and 187-byte
record payload. The resulting records remain [0,181), [181,368), [368,523).
All eleven bytes from the earlier partial model remain unchanged. Eight
additional retained positions now have prior-write provenance, including one
zero originating in an explicit tag terminator. The other six new zeros are
the tag terminators themselves, not default fill.

Generation reads only existing semantic catalogs and Python modules. It reads
no SDK, compiler, library, executable, source archive or ignored report. Each
of eight groups per release has an original SHA-256 pin, exact placement and
classification, and no incoming LE target or intersecting outgoing operand.
Tests reject changed contexts and generate all fourteen bytes in isolation.
Whole independent executable reconstruction remains incomplete.
