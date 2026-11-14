# Executable layout and reconstruction

## Verified coverage

| Rebuilt bytes | US retail | EU retail | September 24 |
| --- | ---: | ---: | ---: |
| Game and engine source | 5,119 | 5,119 | 5,119 |
| Code linked from Watcom 10.0a | 22,377 | 4,299 | 22,439 |
| LE object page padding | 3,269 | 3,107 | 4,309 |
| Shared Fate DOS stub | 10,832 | 10,832 | 10,832 |
| LE loader re-encoded using reference layout and relocation order | 175,024 | 176,048 | 172,464 |
| Watcom debug trailer re-encoded from reference fields, including 48,342 bytes of opaque data | 129,127 | 130,426 | 128,334 |

The source spans cover the six DOS game random routines, `GetMyAngle`,
the 2,048-word `AngTable`, and the Build Engine routines `ksqrt`,
`krecip`, and `initksqrt`. The DOS random routines update three state
words. The local PCExhumed source uses a one-word generator, so the
DOS implementation follows the historical executable's behavior. Its
angle table matches all three DOS images exactly.
[PCExhumed source](https://github.com/NBlood/NBlood/tree/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src)

The originals use three LE objects with 4 KiB pages. The serializer
regenerates the header, object and page tables, and name area. It writes
20,378, 20,479, and 20,049 fixup records respectively. The target offsets
come from the stored operands. Each image also has one selector-only fixup
whose record has no offset. Watcom's debug trailer supplies the module
names and original addresses for the verified spans and library bindings.
[Watcom debug format](https://github.com/open-watcom/open-watcom-v2/blob/master/bld/watcom/h/wdbginfo.h)

Fate-RE supplied the shared stub and the basis for `initksqrt`. EPB-RE
supplied the OMF decoders and the three-object LE packing pattern. Deer-RE
supplied the OMF archive traversal and library-linking approach. Lot7P-RE
supplied the reference-assisted verification model.
[Fate-RE](https://github.com/fgsfds/Fate-RE) ·
[EPB-RE](https://github.com/fgsfds/EPB-RE) ·
[Deer-RE](https://github.com/fgsfds/Deer-RE) ·
[Lot7P-RE](https://github.com/fgsfds/Lot7P-RE)

Gameplay was not verified. The DOSBox `-HELP` smoke test stalled on
the original US retail executable with the minimal test files.
