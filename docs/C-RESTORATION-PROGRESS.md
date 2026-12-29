# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

202 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 643,225 | 632,339 |
| Restored C instructions | 83,399 (12.966%) | 83,552 (13.213%) |
| Standalone ASM | 337,214 (52.426%) | 326,173 (51.582%) |
| Audited inline ASM | 1,716 (0.267%) | 1,718 (0.272%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 338,930 (52.692%) | 327,891 (51.854%) |
| ASM to reconstruct | 316,745 (49.243%) | 305,706 (48.345%) |
| ASM to keep | 22,185 (3.449%) | 22,185 (3.508%) |
| Of which Watcom runtime ASM | 16,179 (2.515%) | 16,179 (2.559%) |
| Of which retained inline ASM | 260 (0.040%) | 260 (0.041%) |
| Precompiled CODE | 220,896 (34.342%) | 220,896 (34.933%) |
| WMAKE / WLINK instructions (overlapping) | 9,043 (1.406%) | 9,043 (1.430%) |
| ASM as a share of source-owned instructions | 80.253% | 79.693% |
| Excluded table and padding bytes in audited sections | 9,501 | 9,344 |
| Active placements | 197 | 198 |
| Replaced historical sections | 154 | 155 |
| Placements with audited inline ASM | 61 | 62 |
| Compiled CODE definitions | 818 | 819 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 83,041 | 83,041 |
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
verified assembly from the [rasterizer](BUILD-SOURCE-REFERENCES.md#writable-rasterizer)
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
