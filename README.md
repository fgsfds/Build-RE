# Deer-RE

Reconstruction of Redneck Deer Huntin’ 1.06 for DOS.

AI assisted with the restoration. The original game and engine are the work of their credited authors.

## Restoration

**100% binary match.** The rebuilt DOS executable matches all 833,363 bytes
of the original, including 25,058 LE relocation records at 25,035 distinct
sites. Restoration continues on `main`. The original reconstruction is
on [`assembly`](https://github.com/fgsfds/Deer-RE/tree/assembly).

<!-- code-attribution:start -->

| Measure | Share of CODE | Progress |
| --- | ---: | --- |
| C | **79.624%** | `███████████████████▏░░░░` |
| ASM to reconstruct | **1.635%** | `▍░░░░░░░░░░░░░░░░░░░░░░░` |
| ASM to keep | **7.318%** | `█▊░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **55.506%** | `█████████████▍░░░░░░░░░░` |
| Precompiled code | **11.424%** | `██▊░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

[Measurement details](docs/C-RESTORATION-PROGRESS.md#measured-coverage) include
the assembly plan, build profiles and library breakdown.

## Project goals

Recover readable C while preserving original hand-written assembly. Replace
precompiled code only when the source and its bindings can be verified.
Develop a [conventional Watcom build](docs/RESTORATION-WORKFLOW.md#historical-linking)
alongside the exact build. The current Python linker places the objects and
generates the LE loader. The original executable is used only for verification.

## Build and documentation

- [Build and verify](docs/EXACT-BUILD.md)
- [Restoration status](docs/C-RESTORATION-PROGRESS.md) and [compiler attempts](docs/C-REWRITE-ATTEMPTS.md)
- [Executable reconstruction](docs/RDH.md) and [restoration workflow](docs/RESTORATION-WORKFLOW.md)
- [Binary dependencies](docs/EXACT-BUILD.md#binary-dependencies) and [pinned inputs](tools/inputs.sha256)

Running the game requires the original game assets. See [BUILDLIC.TXT](BUILDLIC.TXT),
[GPL-2.0](GPL-2.0.TXT), the [NASM license](tools/inputs/nasm/LICENSE) and
the [DOSBox license](tools/inputs/dosbox/COPYING.txt).
