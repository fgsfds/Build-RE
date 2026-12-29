# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

213 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,804 | 631,918 |
| Restored C instructions | 95,083 (14.792%) | 95,236 (15.071%) |
| Standalone ASM | 334,919 (52.103%) | 323,878 (51.253%) |
| Audited inline ASM | 1,818 (0.283%) | 1,820 (0.288%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 336,737 (52.386%) | 325,698 (51.541%) |
| ASM to reconstruct | 312,122 (48.556%) | 301,083 (47.646%) |
| ASM to keep | 24,615 (3.829%) | 24,615 (3.895%) |
| Of which Watcom runtime ASM | 16,179 (2.517%) | 16,179 (2.560%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 411 (0.064%) | 411 (0.065%) |
| Precompiled CODE | 210,984 (32.822%) | 210,984 (33.388%) |
| WMAKE / WLINK instructions (overlapping) | 16,621 (2.586%) | 16,621 (2.630%) |
| ASM as a share of source-owned instructions | 77.981% | 77.375% |
| Excluded table and padding bytes in audited sections | 9,901 | 9,744 |
| Active placements | 208 | 209 |
| Replaced historical sections | 162 | 163 |
| Placements with audited inline ASM | 65 | 66 |
| Compiled CODE definitions | 914 | 915 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 73,129 | 73,129 |
| `Redneck-Rampage-RE/BUILD.LIB` | 119,771 | 119,771 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 13,256 | 13,256 |
| `watcom-startup.obj` | 743 | 743 |
| `watcom105-full/lib386/DOS/CLIB3R.LIB` | 3,259 | 3,259 |
| `watcom105-full/lib386/MATH387R.LIB` | 708 | 708 |
| `watcom110c/lib386/math387r.lib` | 118 | 118 |

<!-- code-attribution:end -->

Measured CODE combines source-owned instructions and opaque historical CODE.
Known tables, padding, zero fill, DATA and the DOS/4G stub are outside this
denominator. Opaque sections count in full until the build uses a complete
[registered C replacement](../tools/data/restoration-units.json) or
verified assembly from the [rasterizer](BUILD-SOURCE-REFERENCES.md#writable-rasterizer),
the [AudioLib mixers](../src/audio/SOURCE.md#assembly)
or [Watcom runtime](reconstruction.md#watcom-runtime-sources).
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
