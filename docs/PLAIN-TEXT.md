# Referenced object-3 text literals

`tools/inputs/plain-text.json` records ordinary ASCII text as named string
fields, grouped only where their storage is contiguous within one Watcom module.
`tools/plain_text_data.py` emits readable NASM string declarations for
`src/plain_text.asm`. Every field ends with an explicit NUL. Quotes and the
tab/CR/LF controls use numeric character declarations; the remaining characters
stay quoted text. There are no executable slices or opaque encoded fields.

| Release | Contiguous blocks | String fields | Source bytes | Stored object-3 bytes after text checkpoint |
| --- | ---: | ---: | ---: | ---: |
| US retail | 140 | 705 | 14,928 | 35,080 / 53,423 (65.665%) |
| EU retail | 141 | 705 | 14,928 | 34,316 / 53,379 (64.287%) |
| September 24 | 146 | 666 | 13,959 | 34,079 / 53,915 (63.209%) |

Every accepted field has an incoming LE object-3 offset reference, fits a debug
module range, starts at a complete string boundary, and matches a literal in the
same module in at least one other pinned release. The inventory additionally
requires a lexical word and at least six non-whitespace characters. These are
conservative admission rules, not a claim that shorter strings are not text.
The selected ranges include game messages, filenames, format strings, audio
diagnostics and C runtime messages. No relocation operand occupies their bytes.

Labels such as `ruins_c_literal_000b` are reconstructed identifiers naming a
module and observed string address. They are not claimed historical C variable
names. Repeated text is retained at each observed storage location. Blocks have
no invented padding; intervening strings, arrays, alignment and unknown bytes
remain outside these registrations until separately established.

The catalogs, per-block origins and source-span hashes were checked against all
three original executables after verifying their complete size/CRC32/SHA-256
pins. The concatenated accepted fields, in physical order with gaps omitted,
have these independently checked fingerprints:

| Release | Concatenated bytes | SHA-256 |
| --- | ---: | --- |
| US retail | 14,928 | `c35b5c876f895bc702c36ce40a0ee77d221bdb5fcfa9e49c5a2a3024b5931272` |
| EU retail | 14,928 | `c35b5c876f895bc702c36ce40a0ee77d221bdb5fcfa9e49c5a2a3024b5931272` |
| September 24 | 13,959 | `2cb41f284358ea6067d238ac895be593c00f23b5320bf27f49dd87f035984617` |

Source-only checks assemble and hash every block. The `plain_text_literals`
data kind validates catalog contents and object-relative placement and rejects
relocation overlap. Physical mapping retains the original object-relative
origin for these checks, while translating span/record offsets for the full
builder. Tests cover this mapping, damaged fields, unknown catalog keys, source
selection, quoted characters, and generation in an isolated directory containing
only the catalog and serializer. All bytes are data and earn no instruction
credit. The complete executable builder remains reference-assisted.
