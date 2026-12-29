# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

205 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 642,948 | 632,062 |
| Restored C instructions | 89,029 (13.847%) | 89,182 (14.110%) |
| Standalone ASM | 339,493 (52.803%) | 328,452 (51.965%) |
| Audited inline ASM | 1,771 (0.275%) | 1,773 (0.281%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 341,264 (53.078%) | 330,225 (52.246%) |
| ASM to reconstruct | 316,649 (49.250%) | 305,610 (48.351%) |
| ASM to keep | 24,615 (3.828%) | 24,615 (3.894%) |
| Of which Watcom runtime ASM | 16,179 (2.516%) | 16,179 (2.560%) |
| Of which standalone AudioLib ASM | 2,279 (0.354%) | 2,279 (0.361%) |
| Of which retained inline ASM | 411 (0.064%) | 411 (0.065%) |
| Precompiled CODE | 212,655 (33.075%) | 212,655 (33.645%) |
| WMAKE / WLINK instructions (overlapping) | 9,043 (1.406%) | 9,043 (1.431%) |
| ASM as a share of source-owned instructions | 79.310% | 78.736% |
| Excluded table and padding bytes in audited sections | 9,778 | 9,621 |
| Active placements | 200 | 201 |
| Replaced historical sections | 157 | 158 |
| Placements with audited inline ASM | 64 | 65 |
| Compiled CODE definitions | 859 | 860 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 74,800 | 74,800 |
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
