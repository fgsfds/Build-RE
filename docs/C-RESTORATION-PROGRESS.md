# Current restoration state

The restoration goal is paused. These figures describe the verified production
builds on `main`. The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

146 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 647,241 | 636,363 |
| Restored C instructions | 26,210 (4.049%) | 26,207 (4.118%) |
| Standalone ASM | 317,058 (48.986%) | 306,181 (48.114%) |
| Audited inline ASM | 911 (0.141%) | 913 (0.143%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 317,969 (49.127%) | 307,094 (48.258%) |
| ASM to reconstruct | 317,759 (49.094%) | 306,884 (48.225%) |
| ASM to keep | 210 (0.032%) | 210 (0.033%) |
| Precompiled CODE | 303,062 (46.824%) | 303,062 (47.624%) |
| ASM as a share of source-owned instructions | 92.385% | 92.137% |
| Excluded table and padding bytes in audited sections | 5,485 | 5,320 |
| Active placements | 142 | 143 |
| Replaced historical sections | 108 | 109 |
| Placements with audited inline ASM | 40 | 41 |
| Compiled CODE definitions | 337 | 338 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 104,579 | 104,579 |
| `Redneck-Rampage-RE/BUILD.LIB` | 133,646 | 133,646 |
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
