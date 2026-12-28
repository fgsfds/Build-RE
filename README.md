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
| C | **87.264%** | `█████████████████████░░░` |
| ASM to reconstruct | **0.580%** | `▏░░░░░░░░░░░░░░░░░░░░░░░` |
| ASM to keep | **8.246%** | `██░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **64.118%** | `███████████████▍░░░░░░░░` |
| Precompiled code | **3.910%** | `█░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

[Measurement details](docs/C-RESTORATION-PROGRESS.md#measured-coverage) include
the assembly plan, build profiles and library breakdown.

## Project goals

Recover as much readable C as possible and keep justified assembly.
The current Python linker places objects and generates the LE loader.
Replace each remaining precompiled member with verified source. The
[final WMAKE/WLINK build](docs/RESTORATION-WORKFLOW.md#historical-linking)
must generate native relocations without Python or precompiled code.
Use the original only for independent verification.

## Build and documentation

- [Build and verify](docs/EXACT-BUILD.md)
- [Restoration status](docs/C-RESTORATION-PROGRESS.md) and [compiler attempts](docs/C-REWRITE-ATTEMPTS.md)
- [Executable reconstruction](docs/RDH.md) and [restoration workflow](docs/RESTORATION-WORKFLOW.md)
- [Binary dependencies](docs/EXACT-BUILD.md#binary-dependencies) and [pinned inputs](tools/inputs.sha256)

Running the game requires the original game assets. See [BUILDLIC.TXT](BUILDLIC.TXT),
[GPL-2.0](GPL-2.0.TXT), the [NASM license](tools/inputs/nasm/LICENSE) and
the [DOSBox license](tools/inputs/dosbox/COPYING.txt).
