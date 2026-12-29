# Gun slot storage and control diagnostics

This batch restores 631 Object 3 bytes in 30 disjoint intervals per release:
534 bytes of initialized gun-record storage and 97 bytes of control diagnostics.
The source contains assembly declarations, quoted text and calculated storage
sizes. It reads no original binary or saved payload.

## Gun record allocation

Original bullet indexing shifts by five; weapon indexing shifts by six.
The independently named WeaponInfo base follows 17 BulletInfo slots, and the
first separately accessed post-weapon scalar follows 11 WeaponInfo slots.
The published PCExhumed initializers corroborate the 17 and 11 record counts.
These counts, strides and neighboring symbols establish complete slot bounds.

| Table | Slots | Stride | Existing typed prefix | Initialized remainder |
| --- | ---: | ---: | ---: | ---: |
| BulletInfo | 17 | 32 | 20 | 12 per slot, 204 total |
| WeaponInfo | 11 | 64 | 34 | 30 per slot, 330 total |

[`gun_record_storage.s`](../src/gun_record_storage.s) calculates each remainder
as slot size minus typed-prefix size. The original stored remainder is zero
for every row in every release. The two complete tables occupy 1,248 bytes.
Their original prefixes retain their existing independent registrations.
The historical C declarations and the reason for storing these zeros remain
unknown; this assembly layout does not identify C members or structure padding.

| Release | Gun contribution start | BulletInfo | WeaponInfo | Following scalar |
| --- | ---: | ---: | ---: | ---: |
| US retail | 0x69fc | 0x6a0a | 0x6c2a | 0x6eea |
| EU retail | 0x6934 | 0x6942 | 0x6b62 | 0x6e22 |
| September | 0x6c14 | 0x6c22 | 0x6e42 | 0x7102 |

All 53 / 54 / 53 original incoming gun descriptors lie outside the new
intervals. The extra EU descriptor is a page-straddling replica of the same
operand. No outgoing or straddling operand intersects a remainder.
The ordered 534-byte original remainder hash is
`2bcf0e18c874992fd978b009291ab10b79587db9ed5a9f9c70f69d6742369067`.

## Control diagnostic consumers

[`control_diagnostics.s`](../src/control_diagnostics.s) declares two complete
ASCII strings, including their NUL terminators:

| Field | Bytes | US origin | EU origin | September origin |
| --- | ---: | ---: | ---: | ---: |
| MapButton out-of-range format | 65 | 0x4bac | 0x49c0 | 0x4dd8 |
| Startup mouse-present message | 32 | 0x4bf0 | 0x4a04 | 0x4e1c |

CONTROL_MapButton_ pushes the maximum 16, requested index and format address,
then removes 12 bytes. Error_ reads the first stack argument at ESP+0x30 and
passes it and the variable arguments to vprintf_. The mouse-present branch
pushes its sole format argument for printf_ and removes four bytes. printf_
reads the format at ESP+0x10 and forwards it to the shared NUL-scanning formatter.
Each field has one original incoming LE operand and no outgoing fixups.

The separately archived MACT386 control.c member corroborates these literals
and their Error_/printf_ call paths. Its different code and CONST extents do
not establish whole-member identity. The ordered 97-byte original body hash is
`2d75b93386ad0f0b3ac0c0c8bf2768c525030b7f28b677592aa5f049c697de0b`.
Six neighboring CONST bytes and three joystick-adjacent DATA bytes remain
excluded. The biased CRC table displacement does not establish a joystick field.

## Validation and remaining dependencies

[`slot_control_data.py`](../tools/slot_control_data.py) derives all slot origins,
extents and zero initializers from fixed allocation rules, and emits complete
control text. Independent original body and placement pins validate the model.
The classification guards reject wrong selectors, releases, bindings, extents,
neighbor inclusion and relocation operands. Physical source-page remapping
preserves the Object 3 origins. Tests assemble all 90 spans and also exercise
generation in isolation without originals, catalogs or assembly sources.

This adds data coverage only. Instruction coverage is unchanged, and complete
executable builds remain reference-assisted until every remaining dependency
has been restored.
