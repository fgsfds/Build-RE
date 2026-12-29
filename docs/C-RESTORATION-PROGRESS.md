# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

224 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,584 | 631,695 |
| Restored C instructions | 103,413 (16.093%) | 103,547 (16.392%) |
| Standalone ASM | 327,277 (50.931%) | 316,268 (50.067%) |
| Audited inline ASM | 1,982 (0.308%) | 1,968 (0.312%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 329,259 (51.240%) | 318,236 (50.378%) |
| ASM to reconstruct | 304,480 (47.384%) | 293,473 (46.458%) |
| ASM to keep | 24,779 (3.856%) | 24,763 (3.920%) |
| Of which Watcom runtime ASM | 16,179 (2.518%) | 16,179 (2.561%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 575 (0.089%) | 559 (0.088%) |
| Precompiled CODE | 209,912 (32.667%) | 209,912 (33.230%) |
| WMAKE / WLINK instructions (overlapping) | 17,476 (2.720%) | 17,476 (2.767%) |
| ASM as a share of source-owned instructions | 76.099% | 75.450% |
| Excluded table and padding bytes in audited sections | 10,121 | 9,967 |
| Active placements | 218 | 219 |
| Replaced historical sections | 164 | 165 |
| Placements with audited inline ASM | 68 | 69 |
| Compiled CODE definitions | 950 | 951 |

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
