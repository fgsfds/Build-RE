# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

210 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,931 | 632,045 |
| Restored C instructions | 90,636 (14.097%) | 90,789 (14.364%) |
| Standalone ASM | 339,493 (52.804%) | 328,452 (51.967%) |
| Audited inline ASM | 1,818 (0.283%) | 1,820 (0.288%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 341,311 (53.087%) | 330,272 (52.255%) |
| ASM to reconstruct | 316,696 (49.258%) | 305,657 (48.360%) |
| ASM to keep | 24,615 (3.829%) | 24,615 (3.895%) |
| Of which Watcom runtime ASM | 16,179 (2.516%) | 16,179 (2.560%) |
| Of which standalone AudioLib ASM | 2,279 (0.354%) | 2,279 (0.361%) |
| Of which retained inline ASM | 411 (0.064%) | 411 (0.065%) |
| Precompiled CODE | 210,984 (32.816%) | 210,984 (33.381%) |
| WMAKE / WLINK instructions (overlapping) | 16,621 (2.585%) | 16,621 (2.630%) |
| ASM as a share of source-owned instructions | 79.017% | 78.438% |
| Excluded table and padding bytes in audited sections | 9,795 | 9,638 |
| Active placements | 205 | 206 |
| Replaced historical sections | 162 | 163 |
| Placements with audited inline ASM | 65 | 66 |
| Compiled CODE definitions | 887 | 888 |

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
