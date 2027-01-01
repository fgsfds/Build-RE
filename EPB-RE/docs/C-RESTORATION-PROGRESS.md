# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

290 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,016 | 630,849 |
| Restored C instructions | 303,801 (47.320%) | 289,924 (45.958%) |
| Standalone ASM | 123,082 (19.171%) | 125,884 (19.955%) |
| Audited inline ASM | 5,221 (0.813%) | 5,129 (0.813%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 128,303 (19.984%) | 131,013 (20.768%) |
| ASM to reconstruct | 100,285 (15.620%) | 103,089 (16.341%) |
| ASM to keep | 28,018 (4.364%) | 27,924 (4.426%) |
| Of which Watcom runtime ASM | 16,179 (2.520%) | 16,179 (2.565%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 3,814 (0.594%) | 3,720 (0.590%) |
| Precompiled CODE | 209,912 (32.696%) | 209,912 (33.275%) |
| WMAKE / WLINK instructions (overlapping) | 17,476 (2.722%) | 17,476 (2.770%) |
| ASM as a share of source-owned instructions | 29.693% | 31.124% |
| Excluded table and padding bytes in audited sections | 10,689 | 10,813 |
| Active placements | 263 | 264 |
| Replaced historical sections | 164 | 165 |
| Placements with audited inline ASM | 96 | 96 |
| Compiled CODE definitions | 1178 | 1180 |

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
