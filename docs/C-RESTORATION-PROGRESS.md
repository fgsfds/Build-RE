# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

203 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 643,000 | 632,114 |
| Restored C instructions | 88,401 (13.748%) | 88,554 (14.009%) |
| Standalone ASM | 339,219 (52.756%) | 328,178 (51.918%) |
| Audited inline ASM | 1,761 (0.274%) | 1,763 (0.279%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 340,980 (53.030%) | 329,941 (52.196%) |
| ASM to reconstruct | 316,639 (49.244%) | 305,600 (48.346%) |
| ASM to keep | 24,341 (3.786%) | 24,341 (3.851%) |
| Of which Watcom runtime ASM | 16,179 (2.516%) | 16,179 (2.560%) |
| Of which standalone AudioLib ASM | 2,005 (0.312%) | 2,005 (0.317%) |
| Of which retained inline ASM | 411 (0.064%) | 411 (0.065%) |
| Precompiled CODE | 213,619 (33.222%) | 213,619 (33.794%) |
| WMAKE / WLINK instructions (overlapping) | 9,043 (1.406%) | 9,043 (1.431%) |
| ASM as a share of source-owned instructions | 79.412% | 78.840% |
| Excluded table and padding bytes in audited sections | 9,726 | 9,569 |
| Active placements | 198 | 199 |
| Replaced historical sections | 155 | 156 |
| Placements with audited inline ASM | 62 | 63 |
| Compiled CODE definitions | 851 | 852 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 75,764 | 75,764 |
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
