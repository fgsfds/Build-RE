# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

197 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 645,064 | 634,178 |
| Restored C instructions | 74,309 (11.520%) | 74,462 (11.741%) |
| Standalone ASM | 323,472 (50.146%) | 312,431 (49.266%) |
| Audited inline ASM | 1,698 (0.263%) | 1,700 (0.268%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 325,170 (50.409%) | 314,131 (49.534%) |
| ASM to reconstruct | 316,727 (49.100%) | 305,688 (48.202%) |
| ASM to keep | 8,443 (1.309%) | 8,443 (1.331%) |
| Of which Watcom runtime ASM | 2,437 (0.378%) | 2,437 (0.384%) |
| Of which retained inline ASM | 260 (0.040%) | 260 (0.041%) |
| Precompiled CODE | 245,585 (38.071%) | 245,585 (38.725%) |
| WMAKE / WLINK instructions (overlapping) | 7,170 (1.112%) | 7,170 (1.131%) |
| ASM as a share of source-owned instructions | 81.399% | 80.838% |
| Excluded table and padding bytes in audited sections | 7,662 | 7,505 |
| Active placements | 192 | 193 |
| Replaced historical sections | 149 | 150 |
| Placements with audited inline ASM | 59 | 60 |
| Compiled CODE definitions | 721 | 722 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 83,041 | 83,041 |
| `Redneck-Rampage-RE/BUILD.LIB` | 119,771 | 119,771 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 22,451 | 22,451 |
| `watcom-startup.obj` | 743 | 743 |
| `watcom105-full/lib386/DOS/CLIB3R.LIB` | 5,312 | 5,312 |
| `watcom105-full/lib386/DOS/EMU387.LIB` | 12,838 | 12,838 |
| `watcom105-full/lib386/MATH387R.LIB` | 1,311 | 1,311 |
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
