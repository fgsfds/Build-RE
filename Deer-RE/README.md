# Deer-RE

Reconstruction of Redneck Deer Huntin’ 1.06 for DOS.

AI assisted with the restoration. The original game and engine are the work of their credited authors.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `Deer-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | Share of CODE | Progress |
| --- | ---: | --- |
| C | **87.399%** | `█████████████████████░░░` |
| ASM to reconstruct | **0.436%** | `▏░░░░░░░░░░░░░░░░░░░░░░░` |
| ASM to keep | **10.168%** | `██▌░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **65.289%** | `███████████████▋░░░░░░░░` |
| Precompiled code | **1.997%** | `▌░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

## Build and documentation

- [Build and verify](docs/EXACT-BUILD.md)
- [Restoration status](docs/C-RESTORATION-PROGRESS.md) and [compiler attempts](docs/C-REWRITE-ATTEMPTS.md)
- [Executable reconstruction](docs/RDH.md) and [restoration workflow](docs/RESTORATION-WORKFLOW.md)
- [Binary dependencies](docs/EXACT-BUILD.md#binary-dependencies) and [pinned inputs](tools/inputs.sha256)

Running the game requires the original game assets. See [BUILDLIC.TXT](BUILDLIC.TXT),
[GPL-2.0](GPL-2.0.TXT), the [NASM license](tools/inputs/nasm/LICENSE) and
the [DOSBox license](tools/inputs/dosbox/COPYING.txt).
