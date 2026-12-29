# Item initializers and remaining sound names

`item_data.s` restores 256 bytes per release from the pinned
[PCExhumed item declarations](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/items.cpp#L36-L106).
The original Git blob is `ea1f1fec7caa516e1e6f65ea7c64fef324bd0db7`.
The [typed catalog](../tools/inputs/item-data.json) records provenance,
field names, explicit DOS widths and per-field and whole-contribution pins.

The animation array has 60 four-byte records for sprite statuses 906–965.
Each contains a signed 16-bit sequence and signed 16-bit repeat parameter.
[BuildItemAnim](../src/items.s) subtracts 906, scales by four and loads
both words. A negative sequence selects a nonanimated sprite; the second
field's low byte then sets both sprite repeats. The magic array contains
eight signed words. The six normal inventory entries are Heart, Scarab,
Torch, Hand, Eye and Mask; the remaining two retain their published indices.
The cost values are 500, 1000, 100, 500, 400, 200, 700 and 0. The full
published declaration proves all eight entries, including the final two.

| Release | Animation starts | Magic starts | Contribution ends |
| --- | ---: | ---: | ---: |
| US retail | `0xa420` | `0xa510` | `0xa520` |
| EU retail | `0xa358` | `0xa448` | `0xa458` |
| September 24 | `0xa620` | `0xa710` | `0xa720` |

All three 256-byte spans share SHA-256
`16994ada2cad97049f644841705f73b742e040586179ab4ee110dedf2e6b6111`.
Seven incoming LE records per release address the animation base, repeat
member or magic base. Neither array has outgoing relocations or padding.
The [model](../tools/item_data.py) requires exact indices, signed widths,
stride, provenance, two data ranges and original hashes. Tests reject
changed values, widened fields, fabricated rows, missing classification
and inserted relocations. GNU assembly uses a two-word record macro and
named cost words. The source preserves SPDX, copyright and modification
date; the full original notice is [ITEM-DATA-NOTICE.txt](ITEM-DATA-NOTICE.txt)
and the license is [GPL-2.0.txt](../licenses/GPL-2.0.txt).

`sound_file_text.s` separately restores the remaining `_SoundFiles` names:
eight fields in four groups (45 bytes) in each retail release, and nine
fields in five groups (54 bytes) in September. Five shared selectors emit
only complete adjacent ASCIIZ strings. Every field has `sound.c` ownership,
a proved start boundary and an incoming named pointer slot. Every selected
byte is outside prior source spans and the angle table. Existing aliases
and previously restored text remain in their original source registrations.

The [sound-text catalog](../tools/inputs/sound-file-text.json) preserves
spelling, offsets, field/group hashes and exact incoming slot/page records.
The [model](../tools/sound_file_text.py) compares them to the restored sound
pointer bank. Catalog provenance uses repository LF text on both Windows
and other platforms; this does not change generated data bytes. The US
cross-page `wijaf1` records and shared `amb_ston` target are already covered
and add no duplicate text credit.

The batch adds 301 bytes per retail release and 310 in September, all
classified as data. Isolated model tests require only production Python and
catalogs, without originals or upstream checkouts. Full builds verify all
three complete executable fingerprints and byte identity. Other unresolved
data and six DOS bytes still prevent an independent assembly build; C has
not begun and will use a separate branch after that milestone.
