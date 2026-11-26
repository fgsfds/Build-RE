# WAD quoted literal and computed record retention

`wad_record_retention.py` derives 23 bytes per release: the one implicit
terminator of the `IWAD` comparison string and eighteen bytes retained from
earlier semantic writes, and four bytes of computed record-gap alignment. The
terminator is named data, the retained bytes are generated data, and the omitted
record gaps receive alignment credit. None receives instruction credit.

## Independent literal declaration

The historical [ROTT W_WAD.C](https://github.com/videogamepreservation/rott/blob/6ab87f2e96d7b57ce81fe0ccfcae2c2ad48ff7e4/rott/W_WAD.C#L149)
compares the header identifier with the quoted C string `"IWAD"` using a bound
of four. It also supplies the matching invalid-header diagnostic. Its Git blob
is `1f4bbc6268e51235efb6f54798654ae296cf6242`, size 13,190, SHA-256
`63675eece02ea2dddc5ece8bfa3fa439a87ae9a83cd05537a90faf21275d63d1`.
The original game's WAD_ReadHeader path calls strncmp with the same four-byte
prefix and diagnostic, and already restores those four compared bytes.

This related historical source establishes a five-byte C literal, with exactly
one implicit NUL. It does not supply extra zero suffixes, the remaining game
module, or a whole-module identity claim. The proposed terminator agrees with
all three pinned originals. The separately found recent WAD reconstruction,
which says it appends observed padding, was rejected as independent evidence.

## Fixed scheduling and generation

Adding that single implicit terminator completes a stream of twenty semantic
fields and 677 bytes supplied by the existing plain-text, diagnostic and
fixed-comparison models. All fields agree with the three originals. The
[compiler-derived schedule](SCRIPT-RECORD-RETENTION.md) requires complete
terminated fields, minimal DWORD alignment, 29/40-byte chunks, a 16-byte
pre-emission reservation and 187 payload positions.

The computed WAD records cover `[0,173)`, `[173,345)`, `[348,523)` and
`[524,707)` relative to the contribution. The payload begins entirely unknown.
Only existing semantic writes can make a position known. Eighteen later gap
positions retain an earlier record's known value; all eighteen are nonzero
and match every original. No record-boundary list, output-value table or fitted
initial state is provided to the generator.

The computed schedule has two omitted ranges, `[345,348)` and `[523,524)`.
Both follow complete semantic fields and end at the next DWORD boundary. The
record-flush rule outputs the used bytes, excluding these skipped positions.
The independently checked [linker mechanism](KEYBOARD-RECORD-ALIGNMENT.md#zero-fill-mechanism)
allocates cleared initialized contribution storage and overlays only declared
OMF record bytes. These four model-implied omitted positions therefore retain
zero. Their generation uses minimal DWORD fill from CODE_ORG, not observed
values. Both ranges match the originals and pass the same LE exclusions.

Eight explicit positions and the terminal contribution byte remain unknown
and excluded. The terminal position lies beyond the complete semantic stream;
no original target contribution extent is inferred for that byte.

## Scope and checks

The transferred scheduling rule is supported by directly inspected archived
compiler instructions, independently archived keyboard and zone boundaries,
the complete semantic stream and every generated WAD output. Original target
OMFs and the exact game compiler version remain unavailable. This bounded
generation rule does not claim those artifacts have been recovered.

The thirteen groups per release have independent original SHA-256 pins, no
intersecting LE operand and no incoming LE target. Validation checks exact
source, object, variant, selector, origin, size, classification, body and no
fixups, including valid physical-page translation. The terminator, retained
bytes and alignment have separate data kinds; alignment requires boundary four
and added neighbors are rejected.

Production generation uses only six Python modules and three semantic
catalogs. No historical source file, executable, SDK library, ignored report or
raw tail array is a build input. Tests check assembly against original group
pins, altered-context rejection, archived scheduling boundaries and generation
in isolation. Independent whole-file matching remains incomplete.

The [partial XMIDI model](XMIDI-RECORD-RETENTION.md) uses the same normal
capacity rule while discarding entire bounded tag slots. It needs no inferred
tag terminators or initial buffer contents to establish its retained bytes.
