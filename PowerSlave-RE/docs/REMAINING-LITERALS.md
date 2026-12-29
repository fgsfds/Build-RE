# Text operands and fixed-width signatures

Reconstructed 2026-11-24 from the pinned original executables, their
restored instruction operands, Watcom ownership and LE descriptors.
These declarations add 697 initialized data bytes per release and
receive no instruction, padding or BSS credit.

## Complete ASCIIZ fields

`remaining_literals.s` emits 66 complete fields totaling 673 bytes
per release across 27 owners. They include command delimiters and
keywords, file modes, filename formats, parser keys, assertion filenames,
diagnostics and formatting strings. Distinct physical instances retain
separate field identities, even when their text is identical.

Each accepted operand has an original kind-7, flags-0 Object 3 target,
an owned field extent, a first NUL terminator, and an independently
identified string consumer in each release. The audit checked the
actual stack slot or register carrying each argument and the intervening
instructions up to the consumer call. All 416 ASCIIZ operand-to-call paths
were checked against the source (437 including the fixed-width fields).
RET-only debug output routines, wrong
argument registers, ambiguous uses and variant-only candidates were
excluded. One player-name format is independently proved outside the
previously excluded player record tails.

The pure model packs quoted ASCII text and terminators. It preserves
the exact spaces, case, backslashes, format specifiers and text controls.
It neither normalizes path strings nor merges physically distinct copies.
The shared SHA-256 of the 66 original fields in selector order is
`2e762f263e9ddae8d7bb4675a31286c827e5c0fb91a4dbcbd603c3f22796f3b1`.

## Four-character comparison fields

`fixed_text_signatures.s` emits six fields with `.ascii` and no terminator:

| Field | Owner | Stored text | Comparison |
| --- | --- | --- | --- |
| WAD identification | wad.c | `IWAD` | `strncmp_` |
| WAVE format chunk | ailsfile.c | `fmt ` | Case-insensitive |
| WAVE data chunk | ailsfile.c | `data` | Case-insensitive |
| WAVE container type | ailsfile.c | `WAVE` | Case-insensitive |
| XMIDI form group | ailxmidi.c | `FORM` | `strncmp_` |
| XMIDI timbre chunk | ailxmidi.c | `TIMB` | `strncmp_` |

Every comparison receives the field through EDX and a count of four
through EBX. The compared routines check the count before each byte load
and decrement it after a matching nonzero byte. EU's case-insensitive
routine is `_strnicmp_`; the
other two releases use `strnicmp_`. The catalog preserves those exact
spellings per release. There are 21 comparison call sites across the
18 release-specific field placements, including two WAVE uses per release.

The six fields total 24 bytes per release. Their shared concatenated
original SHA-256 is
`98fa95d8113546c1d1c550564ca03e94d9223b6d572ddfd4a19568befa0c49b1`.
The comparison proves exactly four characters; any following byte
remains outside these source spans. The separate twelve-byte TIMB copies
at Object 3 offsets 49012 / 48572 / 49504 remain excluded.
[WAD consumer](../src/wad.s) · [WAVE consumer](../src/ailsfile.s) ·
[XMIDI consumer](../src/ailxmidi.s) · [EU comparison](../src/strnicmp_eu.s)

## Generation and acceptance

`tools/inputs/remaining-literals.json` records the semantic names,
owners, text, consumers and original placement/hash pins.
`tools/remaining_literal_data.py` additionally enforces independent
original-byte and packed-origin hashes for each bank and reviewed
semantic metadata hashes. Models run without original binaries,
assembly sources or ignored research artifacts. Every source instance
must retain a complete data classification and have no outgoing fixups.

Tests assemble all 216 instances against their original hashes, reject
changed text/placement/consumers, enforce the EU symbol spelling, and
reject a terminator or enlarged extent on fixed-width fields. Existing
source spans and intervening gaps remain unchanged. Full executable
rebuilds still use the unrestored reference payload.
