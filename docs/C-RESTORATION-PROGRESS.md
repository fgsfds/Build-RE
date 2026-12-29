# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

220 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,681 | 631,792 |
| Restored C instructions | 101,340 (15.768%) | 101,474 (16.061%) |
| Standalone ASM | 329,449 (51.262%) | 318,440 (50.403%) |
| Audited inline ASM | 1,980 (0.308%) | 1,966 (0.311%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 331,429 (51.570%) | 320,406 (50.714%) |
| ASM to reconstruct | 306,652 (47.714%) | 295,645 (46.795%) |
| ASM to keep | 24,777 (3.855%) | 24,761 (3.919%) |
| Of which Watcom runtime ASM | 16,179 (2.517%) | 16,179 (2.561%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 573 (0.089%) | 557 (0.088%) |
| Precompiled CODE | 209,912 (32.662%) | 209,912 (33.225%) |
| WMAKE / WLINK instructions (overlapping) | 17,476 (2.719%) | 17,476 (2.766%) |
| ASM as a share of source-owned instructions | 76.583% | 75.947% |
| Excluded table and padding bytes in audited sections | 10,024 | 9,870 |
| Active placements | 214 | 215 |
| Replaced historical sections | 164 | 165 |
| Placements with audited inline ASM | 67 | 68 |
| Compiled CODE definitions | 942 | 943 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 73,129 | 73,129 |
| `Redneck-Rampage-RE/BUILD.LIB` | 119,771 | 119,771 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 12,184 | 12,184 |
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
