# Zone literal-record alignment

The archived `zone.c` CONST contribution omits three bytes between two complete
diagnostic fields. `zone_record_alignment.s` generates their minimal DWORD
alignment from CODE_ORG and needs no historical library or executable input.
These bytes receive alignment credit only.

The [published archive provenance](KEYBOARD-CONST-ALIGNMENT.md) pins
MACT386.LIB SHA-256
`2439913cdab4d20f67c622ddde8843c8f958863467d2c9d8abae9d7ee02574ab`.
The zone member SHA-256 is
`a959a4bff8c87c5140034d461188cdb7fef6c914ffd7499baee125c48dcf29b8`.
It declares 1,207 CONST bytes. Its seven LEDATA ranges are `[0,187)`,
`[187,374)`, `[374,561)`, `[561,737)`, `[740,927)`, `[927,1105)` and
`[1105,1207)`. Only `[737,740)` is omitted internally.

All explicitly stored CONST positions agree with all three target releases.
Registered source fields agree at the same relative offsets, including the
complete 21-byte `ZONE %d not active.` diagnostic before the omission and the
complete nine-byte `ZONE %d` diagnostic after it. Each includes its original
line ending and terminating NUL. Each target's debug contribution spans
1,208 bytes, matching the archive plus the separately restored terminal byte.
The new internal gap is distinct from that terminal contribution alignment.

The omitted storage follows the allocation/record-write mechanism documented
with [keyboard record alignment](KEYBOARD-RECORD-ALIGNMENT.md): the checked
normal in-memory linker paths clear declared storage before overlaying the
explicit records. This establishes a bounded zero-fill mechanism, without
claiming a particular historical compiler version or universal linker behavior.

| Release | Object 3 origin | Gap | Size |
| --- | ---: | ---: | ---: |
| US retail | 15,408 | 16,145 | 3 |
| EU retail | 14,916 | 15,653 | 3 |
| September 24 | 15,964 | 16,701 | 3 |

Offsets are decimal. The three-byte zero pin is
`709e80c88487a2411e1ee4dfb9f22a861492d20c4765150c0c794abd70f8147c`.
All original gaps are zero, minimally align the following field to DWORD,
and have no incoming LE target or intersecting outgoing operand. The validator
accepts only this record end at the established zone contribution origin for
each release, with exact bindings, classification, extent and no fixups.
Tests reject changed bytes, neighboring placements and invalid physical-page
context. The isolated model reads no original executable or ignored packet.

This evidence establishes the CONST gap. It does not establish whole-object
identity or explain unrelated data residues. Full independent binary matching
remains incomplete.
