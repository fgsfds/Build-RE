# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

297 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 641,892 | 630,728 |
| Restored C instructions | 311,097 (48.466%) | 297,313 (47.138%) |
| Standalone ASM | 115,635 (18.015%) | 118,347 (18.764%) |
| Audited inline ASM | 5,248 (0.818%) | 5,156 (0.817%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 120,883 (18.832%) | 123,503 (19.581%) |
| ASM to reconstruct | 92,838 (14.463%) | 95,552 (15.149%) |
| ASM to keep | 28,045 (4.369%) | 27,951 (4.432%) |
| Of which Watcom runtime ASM | 16,179 (2.521%) | 16,179 (2.565%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 3,841 (0.598%) | 3,747 (0.594%) |
| Precompiled CODE | 209,912 (32.702%) | 209,912 (33.281%) |
| WMAKE / WLINK instructions (overlapping) | 17,476 (2.723%) | 17,476 (2.771%) |
| ASM as a share of source-owned instructions | 27.983% | 29.348% |
| Excluded table and padding bytes in audited sections | 10,813 | 10,934 |
| Active placements | 267 | 268 |
| Replaced historical sections | 164 | 165 |
| Placements with audited inline ASM | 98 | 98 |
| Compiled CODE definitions | 1192 | 1194 |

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
