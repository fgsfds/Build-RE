# Actor records and matched debug declarations

Reconstructed 2026-11-24. This batch adds 517 / 517 / 508 initialized
data bytes for US, EU and September, with no instruction, padding or
BSS credit. Unknown tails and already-covered counterparts remain excluded.

## Actor action records

The published `actionSeq` declaration contains two signed `short` fields.
The DOS consumers read words at offsets 0 and 2 with a four-byte indexed
stride. They add the first member to the actor's sequence base and use
the sign-extended second member for plotting flags. Published row counts
and initializers match every original executable exactly.

| Owner | Tables | Rows | Bytes |
| --- | --- | ---: | ---: |
| Anubis | `_ActionSeq` | 15 | 60 |
| Queen | `_ActionSeq`, `_HeadSeq`, `_EggSeq` | 11 + 9 + 5 | 100 |
| Lion | `_ActionSeq` | 12 | 48 |
| Rex | `_ActionSeq` | 8 | 32 |
| Set | `_ActionSeq` | 12 | 48 |
| Roach | `_ActionSeq` | 7 | 28 |
| Wasp | `_ActionSeq` | 7 | 28 |
| Spider | `_ActionSeq` | 7 | 28 |
| Rat | `_ActionSeq` | 5 | 20 |
| Scorpion | `_ActionSeq` | 10 | 40 |
| Fish | `_ActionSeq` | 10 | 40 |
| Mummy | `_ActionSeq` | 8 | 32 |

`actor_action_tables.s` emits the five arrays as 52 explicit signed-word
pairs. `actor_action_tables_next.s` adds the remaining 74 pairs, giving
504 bytes per release across fourteen tables. The sources preserve
the Anubis `-1` sequence sentinel, row order and
module-local duplicate symbol names. Queen's arrays are adjacent at
relative offsets 0, 44 and 80. Two following bytes remain excluded for
each of Lion, Rex, Set and Mummy. Each table has three incoming LE records,
with one additional first-member load for Fish: 43 records per release.
The groups have no stored fixups.

The declarations derive from PCExhumed at NBlood commit
`497385d64b97f4fd13b6efb3929df0f2ab3adc87`. Source/header fingerprints,
the original copyright and full GPLv2-only notice are preserved in
[ACTOR-ACTION-NOTICE.txt](ACTOR-ACTION-NOTICE.txt) and
[ACTOR-ACTION-NEXT-NOTICE.txt](ACTOR-ACTION-NEXT-NOTICE.txt), with the license in
[GPL-2.0.txt](../licenses/GPL-2.0.txt).
[Type declaration](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/sequence.h) ·
[Anubis](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/anubis.cpp) ·
[Queen](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/queen.cpp) ·
[Lion](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/lion.cpp)

`actor_action_data.py` packs named sequence-offset and plotting-flag fields.
It enforces the declared signed widths, counts, strides, provenance, original
span hashes and independent concatenation/origin hashes. The 208-byte
original concatenation in Anubis/Queen/Lion order has SHA-256
`2ac2599fb84f5c8cef61db5716e0985247229fcf7825d6aec8cf87d3ded03368`.
The other nine actors use the same decoder with separately pinned counts,
source blobs, original bytes and origins. Their 296-byte original
concatenation has SHA-256
`5f815101b2a0992136a88d403460661a67109d6975fd92fc41f5f5eb338bdf59`.

## Cross-version debug text

`crossversion_debug_text.s` emits five retail ASCIIZ fields totaling
13 bytes per release and two September fields totaling four bytes.
The fields are hex-dump newlines and `%02x`, and the register dump's
set/clear bit strings and newline. September's other three counterparts
already have source coverage and are used only as corroborating evidence.

In all three editions, `DumpHexData_` masks a byte to 0xff and passes it
with `%02x`, with matching newline calls and stack cleanup. Each
`DumpRegisters_` tests the high bit, selects `1` or `0` through the verified
JE/JMP branch join, and prints a newline after eight iterations. Original
E8 displacements reach each edition's `DebugOut_` definition.

September's live formatter forwards that first stack parameter and its
variable arguments to `vfprintf_` and `vsprintf_`. The corresponding
retail routines immediately return. Matched caller behavior, argument
roles, exact text and owned NUL extents corroborate the retail initializer
declarations. The retail RET by itself provides no string-use evidence.
This scoped corroboration does not admit unrelated RET-only operands.
[Network dump](../src/net.s) · [Serial dump](../src/serial.s) ·
[Live formatter](../src/ruins_early.s) · [Retail definition](../src/ruins.s)

The pure model keeps the three already-covered September counterparts
outside its new-field set. Independent review checked all 15 comparison
extents, incoming LE inventories, call targets and serial branch paths;
only the twelve uncovered spans receive new coverage.

## Verification

Tests assemble all 48 new instances to their original span hashes, verify
zero outgoing fixups, reject wider rows/tails and missing classifications,
and prevent duplicate coverage of the September counterparts. Both models
run in isolation without original binaries, assembly sources or ignored
research files. Full executable rebuilding remains reference-assisted.
