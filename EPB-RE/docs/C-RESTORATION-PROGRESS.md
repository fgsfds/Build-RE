# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

304 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 641,697 | 630,533 |
| Restored C instructions | 318,651 (49.658%) | 304,907 (48.357%) |
| Standalone ASM | 107,870 (16.810%) | 110,542 (17.532%) |
| Audited inline ASM | 5,264 (0.820%) | 5,172 (0.820%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 113,134 (17.630%) | 115,714 (18.352%) |
| ASM to reconstruct | 85,089 (13.260%) | 87,763 (13.919%) |
| ASM to keep | 28,045 (4.370%) | 27,951 (4.433%) |
| Of which Watcom runtime ASM | 16,179 (2.521%) | 16,179 (2.566%) |
| Of which standalone AudioLib ASM | 2,279 (0.355%) | 2,279 (0.361%) |
| Of which retained inline ASM | 3,841 (0.599%) | 3,747 (0.594%) |
| Precompiled CODE | 209,912 (32.712%) | 209,912 (33.291%) |
| WMAKE / WLINK instructions (overlapping) | 17,476 (2.723%) | 17,476 (2.772%) |
| ASM as a share of source-owned instructions | 26.201% | 27.510% |
| Excluded table and padding bytes in audited sections | 11,008 | 11,129 |
| Active placements | 273 | 275 |
| Replaced historical sections | 164 | 165 |
| Placements with audited inline ASM | 100 | 100 |
| Compiled CODE definitions | 1218 | 1221 |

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
