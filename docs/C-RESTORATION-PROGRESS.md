# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

172 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 646,502 | 635,624 |
| Restored C instructions | 48,410 (7.488%) | 48,407 (7.616%) |
| Standalone ASM | 325,031 (50.275%) | 314,154 (49.425%) |
| Audited inline ASM | 1,537 (0.238%) | 1,539 (0.242%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 326,568 (50.513%) | 315,693 (49.667%) |
| ASM to reconstruct | 318,125 (49.207%) | 307,250 (48.338%) |
| ASM to keep | 8,443 (1.306%) | 8,443 (1.328%) |
| Of which Watcom runtime ASM | 2,437 (0.377%) | 2,437 (0.383%) |
| Of which retained inline ASM | 260 (0.040%) | 260 (0.041%) |
| Precompiled CODE | 271,524 (41.999%) | 271,524 (42.718%) |
| WMAKE / WLINK instructions (overlapping) | 4,476 (0.692%) | 4,476 (0.704%) |
| ASM as a share of source-owned instructions | 87.090% | 86.705% |
| Excluded table and padding bytes in audited sections | 6,224 | 6,059 |
| Active placements | 168 | 169 |
| Replaced historical sections | 134 | 135 |
| Placements with audited inline ASM | 52 | 53 |
| Compiled CODE definitions | 456 | 457 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 99,251 | 99,251 |
| `Redneck-Rampage-RE/BUILD.LIB` | 119,771 | 119,771 |
| `Redneck-Rampage-RE/mact/MACT386.LIB` | 32,180 | 32,180 |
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
