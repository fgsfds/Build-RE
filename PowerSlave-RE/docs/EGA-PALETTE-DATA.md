# EGA palette and weight-table state

Apogee's published [ROTT rt_util.c](https://github.com/dos-games/vanilla-rott/blob/9906a9da85a19ec1486fce72fe1a6bc9483b4804/rott/rt_util.c)
declares the matching 48-byte `egargb` palette. Its exact raw Git blob is
`d9359313e9d4b802dda2a1bb3beeb0c81fb7f97a`; SHA-256 is
`4a550d8e3a1ecd034bc9294e42fc0b6403f1c10c09ddbbd91c2dcdd669b4569b`.
The Apogee copyright, GPL version 2-or-later notice and modification date are
retained in the assembly and [EGA-PALETTE-NOTICE.txt](EGA-PALETTE-NOTICE.txt).
See [GPL](../licenses/GPL-2.0.txt).

DOS `RGB_FindEGAColors` reads sixteen RGB byte triples with stride three,
zero-extends each component and shifts it right by two for the six-bit lookup.
The initialized array ends at the rgb.c contribution boundary in every release.
The immediately preceding `WeightTable` is a four-byte zero flag: the consumer
compares it as a dword, and the table builder writes one after initialization.
The two independently named fields are contiguous and complete.

The generator uses four-bit RGBI color indices and six-bit DAC primary and
intensity levels 42 and 21, with the usual brown green-component exception.
Nonzero components expand to the upper endpoint `(dac << 2) | 3`; zero stays
zero. This yields **87 and 171**, preserving the actual initializer rather than
substituting 85 and 170. It is an inferred rule reproducing all published triples,
not a claim to have recovered the historical generator. Production needs no
original executable or published source file to generate these named fields.

| Release | Flag origin | Palette origin | Total bytes | Incoming LE operands |
| --- | ---: | ---: | ---: | ---: |
| US | 45160 | 45164 | 52 | 5 |
| EU | 44728 | 44732 | 52 | 5 |
| September | 45664 | 45668 | 52 | 5 |

There are three palette operands and two flag operands per release, with no
stored fixups. The independent original 52-byte SHA-256 is
`acf28c01038d2010df8b7d91332a3eb92fa729f05c169990bf564234e1f8f415`.
The packed little-endian three-origin SHA-256 is
`eec3e78954958233b3f422f83f5eea7e1a06a062cea5b5d52871a62bc433be62`.

The `ega_palette_fields` guard requires exactly one whole typed range, the
original origin and bindings, and no fixups. Tests check all three GNU spans,
DAC levels and representative colors, rejected field/tail/classification changes,
and generation with only the model and standard validation helper present.
These 52 bytes receive data coverage only.

## Color lookup storage

The [C object](../src/c/rgb.c) contributes the same 52 initialized bytes.
All six public functions match. Its 827 CODE bytes include six alignment
bytes. WLINK adds another five zero bytes in the original 832-byte range.
The [typed view](../src/c/rgb.h) covers the 64 cubed color lookup, 16 EGA
indices and three 256-entry weight arrays in blue, green, red order.
The search uses signed component differences. A difference of -1 on red
reads the last green weight. On blue it reads the last four EGA indices.
The color components supplied by the table builder lie in the 0 to 255
range. The shared unsigned word array keeps the DOS reads within storage
and preserves the 32-bit sum before its signed comparison.

The [native test](../experiments/conventional/coltest.c) checks those reads
with synthetic palette entries before and after populating the EGA indices.
It exercises the table builder for weights and the color search without
calling the VGA input routines. See the [Watcom build](../experiments/conventional/README.md#what-matches)
for the measured assembler limit and storage layout.
