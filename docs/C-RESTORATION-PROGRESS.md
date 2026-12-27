# Current restoration state

The restoration goal is paused. These figures describe the verified production
builds on `main`. The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

149 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 647,204 | 636,326 |
| Restored C instructions | 33,732 (5.212%) | 33,729 (5.301%) |
| Standalone ASM | 317,058 (48.989%) | 306,181 (48.117%) |
| Audited inline ASM | 1,000 (0.155%) | 1,002 (0.157%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 318,058 (49.143%) | 307,183 (48.274%) |
| ASM to reconstruct | 317,848 (49.111%) | 306,973 (48.241%) |
| ASM to keep | 210 (0.032%) | 210 (0.033%) |
| Precompiled CODE | 295,414 (45.645%) | 295,414 (46.425%) |
| ASM as a share of source-owned instructions | 90.411% | 90.106% |
| Excluded table and padding bytes in audited sections | 5,522 | 5,357 |
| Active placements | 145 | 146 |
| Replaced historical sections | 111 | 112 |
| Placements with audited inline ASM | 43 | 44 |
| Compiled CODE definitions | 375 | 376 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 99,251 | 99,251 |
| `Redneck-Rampage-RE/BUILD.LIB` | 131,326 | 131,326 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 33,351 | 33,351 |
| `watcom-startup.obj` | 743 | 743 |
| `watcom105-full/lib386/DOS/CLIB3R.LIB` | 14,770 | 14,770 |
| `watcom105-full/lib386/DOS/EMU387.LIB` | 12,838 | 12,838 |
| `watcom105-full/lib386/MATH387R.LIB` | 3,017 | 3,017 |
| `watcom110c/lib386/math387r.lib` | 118 | 118 |

<!-- code-attribution:end -->

Measured CODE combines source-owned instructions and opaque historical CODE.
Known tables, padding, zero fill, DATA and the DOS/4G stub are outside this
denominator. Opaque sections count in full until a complete
[registered replacement](../tools/data/restoration-units.json) is active.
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
