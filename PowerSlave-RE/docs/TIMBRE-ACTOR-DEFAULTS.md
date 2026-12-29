# XMIDI timbre template and actor defaults

Reconstructed 2026-11-24. These declarations add 38 initialized data bytes
per release: a twelve-byte XMIDI template and 26 bytes of actor scalars.
No instruction, padding or BSS credit is assigned.

## Structured timbre chunk

`xmidi_timbre_template.s` emits named fields: the four-character `TIMB`
tag, a big-endian 32-bit payload length, a little-endian 16-bit entry
count, and one pair of unsigned patch/bank bytes. The count is one,
so the payload length is `2 + 1*2 = 4`. Both stored entry bytes are 255.
The installer replaces those bytes with its caller's patch and bank.

The DOS parser recognizes the tag, reads the chunk length and count,
and walks two-byte timbre entries. Initialization and installation use
the same driver request `0x503` and scratch destination. Installation
writes template offsets 10 and 11, then copies exactly twelve bytes.
The separate parser comparison literal remains in its existing source span.
All three originals contain the identical structured template and three
incoming LE records, with no stored fixups.

John Miles's original MIDIFORM declarations corroborate the two-byte
entries, native 16-bit count, and separately byte-swapped IFF length.
The original source copyright and fingerprint are preserved in
[XMIDI-TIMBRE-NOTICE.txt](XMIDI-TIMBRE-NOTICE.txt).
The AIL2 package mirror reproduces the author's May 2000 unrestricted-use
grant for that package. This assembly expresses the format fields and
the independently verified DOS initializers.
[MIDIFORM.C](https://github.com/mattseabrook/XMI2MID/blob/main/Reference/AIL2/MIDIFORM.C) ·
[Package notice](https://github.com/Tronix286/AIL2) · [DOS consumers](../src/ailxmidi.s)

## Actor scalar declarations

`actor_scalar_defaults.s` emits ten published defaults with DOS-proved
widths. Nine fields are signed words; Queen's `_nQHead` is a signed
dword. The fields are Anubis's drum counter, Queen's count and history
cursor, and the Rex, Set, Roach, Spider, Scorpion, Fish and Mummy counters.
The stored defaults are zero except Roach, Scorpion and Mummy, which use -1.
Mummy's published `nMummies` name is corroborated by the corresponding
reset, limit check and post-increment paths in the DOS code.

`actor_scalar_dos_defaults.s` separately emits signed-word -1 for
`_AnubisCount` and `_LionCount`. The published declarations use zero.
The DOS originals, word decrements/stores, signed negative branches and
two-byte symbol bounds prove these original declarations and values.
The implementation preserves the version-specific initializers.

The scalar packet has 43 incoming LE records per release and no stored
fixups. Five unresolved sprite-related fields, BSS and unnamed tails
remain excluded. The original PCExhumed GPLv2-only notice and source
fingerprints are preserved in [ACTOR-SCALAR-NOTICE.txt](ACTOR-SCALAR-NOTICE.txt),
with the license in [GPL-2.0.txt](../licenses/GPL-2.0.txt).

## Independent checks

`xmidi_actor_data.py` packs named fields without original binaries,
source files or catalogs. It enforces independent original-byte and
packed-origin hashes for the template and both scalar banks. Tests
assemble all 39 placements, check mixed endianness and signed defaults,
reject enlarged tails/changed bindings/fixups/classifications, and run
the models in isolation. Complete rebuilding remains reference-assisted.
