# XMIDI retention with unknown tag slots

`xmidi_record_retention.py` derives eleven nonzero bytes per release from
earlier complete literal writes. It does not establish or emit any tag
terminator, suffix or initial buffer content. These are generated data bytes,
with no instruction or alignment credit.

## Bounded partial semantic stream

Existing plain-text, Miles protocol and remaining-literal declarations identify
21 fields in the 524-byte XMIDI contribution. Fifteen complete terminated
literals provide 455 producer bytes. Six four-byte fixed tag prefixes have
eight-byte slots in the existing layout, grouped at the beginning and before
the final diagnostics.

The generator discards all 48 tag-slot positions, including the 24 prefix bytes
that are already independently restored elsewhere. It never supplies a NUL or
other value for any of them. Possible skipped alignment and initialized suffix
bytes both become unknown. The slot contents therefore cannot produce a
retained output. Tests replace every tag prefix with arbitrary zero, high-byte
and printable patterns and require identical simulation results.

## Scheduling and capacity proof

The [existing compiler rule](SCRIPT-RECORD-RETENTION.md) establishes 187 payload
positions, a 16-byte pre-emission reservation, exact 29/40-byte literal chunks,
bytewise capacity checks and retained buffer contents after flush. In the
pinned compiler, all eight raw direct calls to the capacity checker have
immediate requests of 1, 2, 8, 12 or 16. Six lie in the original entry-reachable
graph; two additional contiguous streams were decoded from validated preceding
instruction boundaries and checked directly against the pinned CF image.
This direct-call census does not resolve arbitrary indirect control flow.

For each unmodelled slot, the generator requires that its end plus the maximum
normal request still fits in the current record. Thus its unknown initialized
extent and normal primitive widths cannot force a capacity flush. Knowledge is
erased for the whole slot; the next known literal extends the used range beyond
it before a flush. Unsafe slots fail validation rather than selecting a fitted
record boundary.

The computed records cover `[0,181)`, `[181,368)` and `[368,523)` relative to
CONST. The independently pinned Ascendancy Miles library has 583 CONST bytes,
so whole-layout transfer remains rejected. However, its established semantic
fields match at identical offsets through byte321, and its first actual record
is exactly `[0,181)`. This independently corroborates the complete first-record
schedule. The differing MSS3.6B peer supplies no complete matching prefix record
and is not used as producer evidence for this rule.

## Output and limits

All eleven predictions have earlier-literal provenance and match all three
pinned originals. They occupy six groups per release. Nine other literal-gap
positions, 24 unproved tag-suffix positions and the final contribution byte
remain excluded. The previously restored tag prefixes receive no new credit.

This is a bounded normal-CONST generation rule. It assumes no intervening
unrelated buffer writes; original target OMFs and exact compiler identity have
not been recovered. The independent archived prefix, normal capacity bounds,
conservative erasure and every predicted target byte support the transfer.
No unknown seed, tag-content choice, shifted archive search or target-derived
tail table participates in generation.

Every group has an original SHA-256 pin, no intersecting LE operand and no
incoming LE target. Guards check exact source, object, variant, part, origin,
bindings, size, data classification, body, no fixups and valid physical-page
translation. Production generation needs only five Python modules and two
semantic catalogs, without executables, SDKs, historical source or ignored
research packets. Independent whole-executable reconstruction remains incomplete.

The [file companion](FILE-RECORD-RETENTION.md) applies the same engine to a
bounded four-byte delimiter slot, discarding it entirely. Each slot class has
its exact prefix and allocation widths checked; both must fit the maximum normal
request. No producer values are supplied for either class of unknown allocation.
