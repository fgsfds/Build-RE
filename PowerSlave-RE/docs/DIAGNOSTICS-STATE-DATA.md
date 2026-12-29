# Complete diagnostic operands and runtime state

Reconstructed 2026-11-24 from the three pinned DOS executables, their
symbolic consumers, Watcom ownership and original LE relocation records.
These additions are typed data declarations. No instruction bytes or
unidentified binary arrays are emitted.

## Complete text fields

`formatted_diagnostics.s` emits 44 complete ASCIIZ fields totaling 1,653
bytes per release: fourteen zone fields (568 bytes), fourteen WAD fields
(535), and sixteen script fields (550). Every field has an original
kind-7, flags-0 code operand targeting its first character in Object 3.
The referenced routine establishes string or format-string semantics;
the first NUL establishes the complete stored extent inside its owner.

The fields have the same identities and text in all three releases,
with release-specific origins. The catalog records semantic labels,
owners, consumers, exact text, origins and original size/hash pins.
Distinct physical copies of repeated messages retain separate fields.
There are 29 line feeds per release; case, spaces, apostrophes and format
specifiers are preserved in quoted assembly strings with text escapes.

| Consumer | Fields | Meaning |
| --- | ---: | --- |
| `Error_` | 33 | Fatal diagnostics and formats |
| `SoftwareError_` | 6 | Zone dump formats and diagnostics |
| `printf_` | 1 | WAD initialization message |
| `sscanf_` | 2 | Hexadecimal and decimal input formats |
| `_stricmp_` | 1 | WAD filename extension |
| Inline ASCIIZ append loop | 1 | Script separator space |

Only complete, previously uncovered fields qualify. All selected fields
are separated by physical gaps; none of those gaps is assigned to a
string. Existing text and partially covered operands remain untouched.
The four-byte `IWAD` comparison operand stays excluded because its
bounded `strncmp_` use does not prove an ASCIIZ extent.
[Zone consumers](../src/zone.s) · [WAD consumers](../src/wad.s) ·
[Script consumers](../src/scriplib.s)

The SHA-256 of all 44 original fields concatenated in selector order is
`fe752ab864f3af0f14f415b9bc2d9a823c895db158994b1e0945493bb5f6b87b`.
An independent archive-only review established this shared pin and the
three separate packed-origin hashes. The pure model checks these
aggregate pins as well as every field's original size/hash.

## Runtime fields

`zone_script_state.s` emits an eight-element null near-pointer array
`_MemoryZone` (32 bytes). Zone get/set routines reject indices outside
0–7 and use four-byte indexed operands. The free-zone loop scans the
same eight entries. An address operand at `_MemoryZone+32` targets
the next contribution's error state and does not enlarge the array.

The second group emits three named dwords: `_ScriptGrabbed` flag,
null `_currentsection` pointer, and `_scriptsaveactive` flag. Their
tests, assignments and pointer dereferences establish their roles and
widths; the stored initializers are zero. The four-byte gap between
the zone array and script state remains excluded.

| Release | Zone pointer array | Script state |
| --- | ---: | ---: |
| US | 0xb038 | 0xb05c |
| EU | 0xae88 | 0xaeac |
| September | 0xb230 | 0xb254 |

## Verification and limits

`tools/diagnostics_state_data.py` reconstructs the named text and typed
state without original binaries or research artifacts. It requires the
complete 44-field text inventory, exact consumer ordering and placement
pins, and a full-span data classification for each source instance.
No new field contains an outgoing relocation.

Tests assemble all 138 instances to their original hashes, verify their
relocation inventories, reject altered values and enlarged extents,
and run the models in isolation. The contribution is 1,697 data bytes
per release, with no instruction, alignment or BSS credit. The complete
builder still uses reference bytes for the remaining unrestored spans.
