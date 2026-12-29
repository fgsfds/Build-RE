# Object arrays and stored counters

The published PCExhumed
[object.cpp](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/object.cpp)
and [object.h](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/object.h)
establish the two signed-short object arrays, status constants and named counter
defaults. Their exact raw Git blobs are `9fc9c403999f0a28c08c1c39eea618d1875d9e35`
and `46443959484557f09758a43b84a865155dfc65a1`. The original copyright and GPL
version 2 notice are retained in the assembly and
[OBJECT-INITIAL-NOTICE.txt](OBJECT-INITIAL-NOTICE.txt); see
[GPL](../licenses/GPL-2.0.txt).

Retail has four `ObjectSeq` shorts (46, -1, 72, -1) and four `ObjectStatnum`
shorts (141, 152, 98, 97). September has only the first three of each. The
independent adjacent `ObjectStatnum` and `nBobs` symbols bound the original
six-byte arrays. Original word-indexed accesses select a sequence and pass
the corresponding status to `changespritestat`. The retail fourth entries
are not imposed on September.

`ElevCount` and `WallFaceCount` are words initialized to -1, while `nBobs`
initializes to zero. Retail additionally stores the zero `nDronePitch` and
`nSmokeSparks` words. Those fields are absent from the stored September data
and its object code. The originals perform further runtime initialization of
allocation counters; this restoration preserves the stored initializers.

The original `SlideCount` is a zero dword: InitSlides stores all four bytes,
and BuildSlide reads, decrements and writes the full dword. A separate word
read does not shorten that storage. The newer published short declaration is
explicitly not applied to DOS. Accesses into neighboring storage are outside
the restored field.

| Release | Object 3 origin | Stored bytes | Incoming records | Stored fixups |
| --- | ---: | ---: | ---: | ---: |
| US | 26672 | 30 | 40 | 0 |
| EU | 26472 | 30 | 40 | 0 |
| September | 27220 | 22 | 28 | 0 |

These declarations are contiguous, within the original owner, and previously
uncovered. Incoming counter references from other modules are retained in the
audit. The following six / six / two unproved bytes and the string gaps remain
excluded. BSS receives no stored-byte credit.

The retail original SHA-256 is
`48efaa057fce77893fdaebe8074c503821df0ba42ef4dd0e68369f4b2e594adb`;
September is `eddde20ca1d33b2f27ed205e475f7552ccd55f8e0faa8122277cb915253a1547`.
The packed little-endian three-origin fingerprint is
`f53d4b30469e5a96d131a585fb5aef91816968c979490c5342f4c65e50620051`.

The pure model emits named fields with release-specific array counts and DOS
widths. Its guard requires exact placement, bindings, one complete typed range
and no fixups. Tests verify all three GNU spans, release shapes, rejected tails
and classifications, and generation without originals, catalogs or source files.
This adds data coverage only.
