# Lava action records

The nine `ActionSeq` entries published in
[PCExhumed lavadude.cpp](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/lavadude.cpp#L52-L62)
match the complete DOS table in all three archived releases. The source Git blob
is `8976d13947c9d2ad6649e1d45298fae0a36d4bad`; its SHA-256 is
`f70523eff3020f0f00bb1af8e67055211a302dcd6fdd70ce7fc687d26c85dad9`.
The published `actionSeq` declaration consists of two signed shorts. Its pinned
sequence.h blob is `8b69f4a5467bbae9f596f8945279f826a735fdce`.
The original copyright and GPL version 2 notice are retained in
[LAVA-ACTION-NOTICE.txt](LAVA-ACTION-NOTICE.txt) and
[the license](../licenses/GPL-2.0.txt).

DOS shifts the action index left by two, reads the sequence word at offset zero,
and sign-extends the word at offset two into the flags argument of `PlotSequence_`.
A separate operand reads the fourth entry directly. The ninth action is also
present in the original state transitions. Each 36-byte table ends exactly at
the Watcom lavadude.c initialized-data contribution boundary. The preceding
`LavaSprite` and `LavaCount` fields remain outside this restoration.

| Release | Object 3 origin | Bytes | Incoming LE operands | Stored fixups |
| --- | ---: | ---: | ---: | ---: |
| US retail | 42280 | 36 | 3 | 0 |
| EU retail | 42080 | 36 | 3 | 0 |
| September modified | 42792 | 36 | 3 | 0 |

The independent original span SHA-256 is
`d8c20b379d9f0cbf178c59a29550757a30f337d2cf2b297995139853b93bb168`.
The SHA-256 of the three origins packed as little-endian unsigned dwords is
`a088ef35a8d42071e702158f8d69ab0b91a2b6c4cdbcc2fc4182733c7f5ffa04`.

The GNU source emits named two-word records. Its Python model packs those
published fields with no original, input catalog or source-file dependency.
The `lava_action_fields` guard requires one complete typed span, the exact origin
and bindings, and no stored fixups. Tests cover all three assembled spans,
sequence/flag semantics, rejected tails and changed classifications, and an
isolated model with no original files. This adds data coverage only.
