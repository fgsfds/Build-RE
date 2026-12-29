# Typed player and weapon initializers

`tools/inputs/player-gun.json` stores named initialized fields with their verified
DOS widths and offsets. `tools/player_gun_data.py` validates the fixed layouts
and independent content pins, then emits readable `dw`/`dd` declarations for
`src/player_gun_data.asm`. It never emits the gaps between accepted records.

The values match PCExhumed at pinned NBlood commit
`497385d64b97f4fd13b6efb3929df0f2ab3adc87`:
[player](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/player.cpp),
[gun](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/gun.cpp),
[bullet](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/bullet.cpp), and
[Ra action pairs](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/ra.cpp).
The catalog records the source Git blobs. The assembly preserves the EDuke32,
sirlemonhead and Nuke.YKT notices, GPL version 2 grant, and dated modification
notice. See [GPL text](../licenses/GPL-2.0.txt). No C++ function is compiled as
a production C replacement.

## Player contribution

All 336 bytes are reconstructed: three 32-bit velocities/angle fields, three
16-bit state fields, 21 action pairs, height and eye-level arrays, six gun lotags,
six gun picture numbers, and the 63-word item-text array. The DOS picture-number
array uses published entries 1 through 6; the rebased indexed accesses in the
original code establish that six-entry layout.

The complete contribution is contiguous and shared by all three releases. It
has SHA-256 `e7e2a4ccf32baa769c0cf592eab6a7ef89b7c05cb6b7191c7f5bc7c2455ab45a`.

## Gun contribution

Seven minimum-ammo words precede 17 bullet records. Each bullet record has a
verified 20-byte prefix containing two signed words, one signed dword, and six
signed words. The physical stride is 32 bytes. Eleven weapon records have
34-byte prefixes of 17 words at physical stride 64. Their named fields include
sequence, state entries, ammo type, ammo use and underwater firing.

The final accepted fields are the consumed zero-initialized dry-fire counter,
double-weapon toggle, and four Ra action pairs. The catalog retains the upstream
decompiler names where semantic names remain incomplete.

The 29 maximal contiguous groups total 750 bytes. Their concatenation, with gaps
omitted, has SHA-256
`33a51acaf71a4f6cc72f2e9b8cdd36ffc020d31ef32b04028d2e5aca7c3be0cd`.
Each group also has a separate pin from its original executable range.
The historical C declarations for the 534 remaining zero bytes are unknown.
A subsequent independent assembly allocation proof restores them as initialized
slot storage in a separate source and classification. See
[slot allocation evidence](GUN-STORAGE-CONTROL-DATA.md).

Across the player and gun ranges, 157 / 158 / 158 incoming LE records match the
registered code operands. No fixup originates in an accepted data span or targets
a slot remainder. The byte widths, offsets, bounds and values match all three
independently fingerprinted originals. The `player_gun_fields` data kind verifies
contents and object-relative placement and rejects relocation overlap. All
1,086 newly accepted bytes per release are data.
