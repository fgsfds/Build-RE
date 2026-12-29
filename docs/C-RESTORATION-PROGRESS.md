# Current restoration state

These figures describe the verified production builds on `main`.
The [README](../README.md#restoration) shows progress bars.

<!-- code-attribution:start -->

187 registered C units across both releases.

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Measured CODE bytes | 645,407 | 634,521 |
| Restored C instructions | 62,176 (9.634%) | 62,329 (9.823%) |
| Standalone ASM | 323,843 (50.177%) | 312,802 (49.297%) |
| Audited inline ASM | 1,599 (0.248%) | 1,601 (0.252%) |
| Unaudited mixed sections charged to ASM | 0 (0.000%) | 0 (0.000%) |
| Total ASM | 325,442 (50.424%) | 314,403 (49.550%) |
| ASM to reconstruct | 316,999 (49.116%) | 305,960 (48.219%) |
| ASM to keep | 8,443 (1.308%) | 8,443 (1.331%) |
| Of which Watcom runtime ASM | 2,437 (0.378%) | 2,437 (0.384%) |
| Of which retained inline ASM | 260 (0.040%) | 260 (0.041%) |
| Precompiled CODE | 257,789 (39.942%) | 257,789 (40.627%) |
| WMAKE / WLINK instructions (overlapping) | 6,716 (1.041%) | 6,716 (1.058%) |
| ASM as a share of source-owned instructions | 83.959% | 83.455% |
| Excluded table and padding bytes in audited sections | 7,319 | 7,162 |
| Active placements | 182 | 183 |
| Replaced historical sections | 145 | 146 |
| Placements with audited inline ASM | 57 | 58 |
| Compiled CODE definitions | 605 | 606 |

| Precompiled input | Retail CODE bytes | Update CODE bytes |
| --- | ---: | ---: |
| `Redneck-Rampage-RE/AUDIO_WF.LIB` | 85,516 | 85,516 |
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
