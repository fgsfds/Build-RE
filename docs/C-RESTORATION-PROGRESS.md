# Current restoration state

The restoration goal is paused. These figures describe the verified production
builds on `main`. The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

150 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 646,703 | 635,825 |
| Restored C instructions | 38,994 (6.030%) | 38,991 (6.132%) |
| Standalone ASM | 322,594 (49.883%) | 311,717 (49.026%) |
| Audited inline ASM | 1,256 (0.194%) | 1,258 (0.198%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 323,850 (50.077%) | 312,975 (49.223%) |
| ASM to reconstruct | 317,844 (49.148%) | 306,969 (48.279%) |
| ASM to keep | 6,006 (0.929%) | 6,006 (0.945%) |
| Of which retained inline ASM | 260 (0.040%) | 260 (0.041%) |
| Precompiled CODE | 283,859 (43.893%) | 283,859 (44.644%) |
| ASM as a share of source-owned instructions | 89.253% | 88.922% |
| Excluded table and padding bytes in audited sections | 6,023 | 5,858 |
| Active placements | 146 | 147 |
| Replaced historical sections | 112 | 113 |
| Placements with audited inline ASM | 44 | 45 |
| Compiled CODE definitions | 392 | 393 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 99,251 | 99,251 |
| `Redneck-Rampage-RE/BUILD.LIB` | 119,771 | 119,771 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 33,351 | 33,351 |
| `watcom-startup.obj` | 743 | 743 |
| `watcom105-full/lib386/DOS/CLIB3R.LIB` | 14,770 | 14,770 |
| `watcom105-full/lib386/DOS/EMU387.LIB` | 12,838 | 12,838 |
| `watcom105-full/lib386/MATH387R.LIB` | 3,017 | 3,017 |
| `watcom110c/lib386/math387r.lib` | 118 | 118 |

<!-- code-attribution:end -->

Measured CODE combines source-owned instructions and opaque historical CODE.
Known tables, padding, zero fill, DATA and the DOS/4G stub are outside this
denominator. Opaque sections count in full until the build uses a complete
[registered C replacement](../tools/data/restoration-units.json) or
[verified assembly module](BUILD-SOURCE-REFERENCES.md#writable-rasterizer).
The [OMF inventory](../tools/inputs/omf/layout.json) identifies individual
members by source and hash. The separate Watcom startup object includes the
null-code span.

Total ASM has two breakdowns. Standalone, inline and unaudited mixed sections
describe how instructions were produced. The keep and reconstruct rows say
which bytes still need review or conversion. See the
[attribution rules](RESTORATION-WORKFLOW.md#authored-instruction-accounting)
and [refresh commands](RESTORATION-WORKFLOW.md#working-loop).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): unresolved mismatches and evidenced next probes.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): source references and qualification evidence; unregistered research earns no C credit.

[Timing history](C-RESTORATION-HISTORY.json) retains the measurements and pauses used for remaining-time estimates.
