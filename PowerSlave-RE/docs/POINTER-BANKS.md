# Configuration and sequence pointer data

`config_defaults.s` and `sequence_names.s` restore 680 and 312 bytes per
release. Every operand binds a named Object 3 ASCIIZ field. All 248 slots
have explicit kind 7, flags 0, Object 3 relocations. No instructions,
padding or BSS storage are included.

| Configuration bank | Records | Fields per record | Bytes |
| --- | ---: | --- | ---: |
| `_gamefunctions` | 39 | Function | 156 |
| `_keydefaults` | 39 | Function, primary key, secondary key | 468 |
| `_mousedefaults` | 3 | Function | 12 |
| `_mouseclickeddefaults` | 3 | Function | 12 |
| `_joystickdefaults` | 4 | Function | 16 |
| `_joystickclickeddefaults` | 4 | Function | 16 |

The [configuration consumers](../src/config.s) establish the function
bound `0x27`, 12-byte key records, and mouse/joystick bounds of 3 and 4.
The six consecutive debug globals end at `_setupfilename`. Retail rows
agree; September replaces three mouse-related functions with `Weapon_8`,
`Weapon_9` and `Weapon_10`, bound to keys `8`, `9` and `0`.
`CONFIG_SEPTEMBER` selects only the named initializer rows.

Each release has 84 physical string targets. Forty-two slots share the
empty string; Pause and Escape key names share their function targets.
The [configuration catalog](../tools/inputs/config-defaults.json) preserves
names, text, offsets and aliases. US and September fixups lie on page 7;
EU has eight on page 6 and 162 on page 7. No pointer crosses a page boundary.

The [sequence consumer](../src/sequence.s) walks 78 dword entries and
passes each to `ReadSequence_`. All releases share the ordered stems and
have 78 distinct physical targets. The [sequence catalog](../tools/inputs/sequence-names.json)
names every slot and its offsets. All sequence fixups lie on page 6.
The [typed bank model](../tools/pointer_bank_data.py) validates declaration
shapes, bindings, hashes and all operands. Normal relocation verification
checks page ownership and compares every descriptor with the originals.
Missing data classification is an error for these named sources.

`pointer_bank_text.s` emits 20 contiguous groups per release: 47 config
fields (182 bytes) and 29 sequence fields (158 bytes) in retail, or 50
config fields (208 bytes) and the same sequence fields in September.
Groups contain only complete adjacent ASCIIZ fields with one debug owner.
Each selected field starts after a NUL or at its contribution boundary,
has an incoming bank slot, and is wholly outside previous Object 3 spans
and the angle table. Already restored targets retain their existing source.
No partial overlap, unreferenced byte or unexplained padding is admitted.

The [text catalog](../tools/inputs/pointer-bank-text.json) preserves exact
spelling, aliases, owners, incoming slots and field/group pins. Twenty-two
assembler selectors share identical groups across releases. The
[text model](../tools/pointer_bank_text.py) checks contents against the bank
catalogs and requires each exact incoming role, site, page, kind, flags and
target object. It verifies all pins and rejects new relocation operands.
Isolated tests need only production Python and catalogs, without originals,
upstream trees or ignored work files.

The batch adds 1,332 bytes per retail release and 1,358 in September, all
classified as data. The full executable builder still uses references for
unresolved content. This does not complete independent assembly or begin C.
