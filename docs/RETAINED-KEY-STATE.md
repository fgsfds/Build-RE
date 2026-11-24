# Retained key HUD state

`src/retained_key_state.s` declares twelve zero-initialized words: `_key0pages`,
`_key0state`, `_key0frame`, followed by the corresponding fields for keys 1–3.
The contiguous block is 24 bytes at object-3 offsets 0xae34 / 0xac84 / 0xb02c
for US retail, EU retail and September respectively. No following status fields
or alignment bytes are included.

The beta and January originals retain live `InitStatus_` / `MoveStatus_`
implementations. Each key has one direct two-byte page access, two state
accesses and three frame accesses. All 24 accesses per edition have original
LE pointer relocations to the named fields. Frame increment, word load and
reset establish the counter width; these are independent scalar words rather
than a byte buffer. Both original blocks contain twelve initial zero values.

| Original | Size | CRC32 | SHA-256 |
| --- | ---: | --- | --- |
| Beta 0.90 | 774614 | 934A9E23 | bf0bdf29cf45c7c7f03342470c29c6a0a878e30edecacda8723cbc372b9d18da |
| January 5, 1996 | 839528 | 97FDB8F3 | 44c76f522456b7eae988b2efe5d502af0bdc4f21c5bf467969c344d6a3c09851 |

Both complete originals also match their archive Git blob hashes. The audit
checks the actual decoded instructions, operand widths, field targets and LE
descriptors. It checks each complete later original against its pinned hash,
confirms all twelve debug names and their two-byte spacing in `status.c`, and
checks the exact 24-byte retained block. The later blocks have no current
incoming targets or outgoing relocation operands. This restores retained data;
it does not add HUD behavior or claim those fields remain live in later code.

`tools/retained_key_state_data.py` independently constructs the twelve named
word values and pins their complete body. Its verifier enforces release,
source, origin, bindings, extent, classification and absence of fixups. It
reads no original executable or research packet. Tests assemble each release,
reject changed values and expanded tails, and run the model in isolation.

These 24 bytes per release earn data credit. Independent candidates already
defaulted missing storage to zero, so this declaration restoration does not
reduce their differing-byte counts. Unproved neighboring fields remain excluded.
