# Source-defined LE loader metadata

`tools/inputs/le-layout.json` contains typed fields for the three-object DOS
Linear Executable layout: module name, entry offset, object extents and flags,
and ordered per-page relocation records. It contains no raw header, instruction
bytes, executable slices or payload. Each offset record names its source offset,
target object and target offset. Selector-only records have no target offset.

`tools/le_metadata.py` derives object page bases, page counts, last-page length,
relocation widths and table lengths. `tools/le.py` calculates the header/table
positions, import terminator and 512-byte alignment. Metadata-only verification
serializes the declared target values directly; it never writes them into a
synthetic game payload. The 10,832-byte MZ stub is a separate input, excluded
from these LE fingerprints.

| Release | LE interval bytes | SHA-256 |
| --- | ---: | --- |
| US retail | 175,024 | `a740366ceec8276a1de08defce5320c6eba79c32041d8b53aa749d64df85c349` |
| EU retail | 176,048 | `c2d18eefdb599e578fedad6717ce2f5ee16d0c1a16b851ea73c3be17181dd216` |
| September 24 | 172,464 | `eafc9d1b55c422f182de880480e1ab24b165521277ab52f23a0705de08a74c01` |

These pins came from the independently fingerprinted reference executables.
The source check reproduces all three without those files. An isolated test
copies only the two Python modules and catalog, disables the reference parser,
and reproduces the same pins.

The catalog preserves original per-page order, including nonmonotonic source
offsets on 115 / 116 / 114 of the 124 / 125 / 123 pages. It retains all 20,378 /
20,479 / 20,049 records. The 8 / 16 / 12 operands crossing page boundaries each
have both records, including the negative source offset on the second page.
Duplicate, missing or conflicting replicas fail validation. Each release has
one selector-only relocation whose initial two-byte payload value is zero, and
one final offset operand with three stored bytes and an implicit high zero.
The payload's physical size never grows to accommodate that last operand.

The full builder obtains its layout and record order from this catalog. It
compares the generated loader directly with the reference, then extracts the
still-unrestored payload using the source-derived boundaries. After symbolic
source replacement, it checks every operand against the catalog and emits
relocation targets by reading the unchanged assembled operands. It never
patches an operand to satisfy the catalog. The full-file hash and byte comparison
remain the final acceptance gates.

This removes original-loader parsing as a build dependency. The game payload
still starts from reference bytes, and the bundled MZ stub is still raw binary.
The assembly-first milestone remains incomplete. LE metadata earns no game
instruction-restoration credit.
