# Build-RE

Five DOS game reconstructions share one Git history on `main`. Each project owns its source, toolchain, tests, release evidence and licenses. Select a game below for its build guide and detailed measurements.

## Restoration progress

The bars show the share of instruction bytes restored to C. WMAKE / WLINK measures independent historical linking and overlaps the source categories. Exact executable matching is checked separately.

<!-- progress:start -->

| Project | Release | Restored C | Share | WMAKE / WLINK |
| --- | --- | --- | ---: | ---: |
| [Deer](Deer-RE/README.md) | Redneck Deer Huntin’ 1.06 | `█████████████████████▏░░` | 87.964% | 67.105% |
| [EPB](EPB-RE/README.md) | Extreme Paintbrawl 1.0 | `███████████▉░░░░░░░░░░░░` | 49.679% | 2.723% |
| [EPB](EPB-RE/README.md) | Extreme Paintbrawl update | `███████████▋░░░░░░░░░░░░` | 48.379% | 2.772% |
| [Fate](Fate-RE/README.md) | Fate demo · 1996-10-18 | `█████████████████████▉░░` | 91.261% | 99.993% |
| [Lot7P](Lot7P-RE/README.md) | Seven Paladins 1.00 | `███████▋░░░░░░░░░░░░░░░░` | 31.725% | 20.466% |
| [Lot7P](Lot7P-RE/README.md) | Seven Paladins · 1994-11-04 | `███████▋░░░░░░░░░░░░░░░░` | 31.753% | 20.497% |
| [PowerSlave](PowerSlave-RE/README.md) | PowerSlave US | `█████████▏░░░░░░░░░░░░░░` | 37.769% | 31.260% |
| [PowerSlave](PowerSlave-RE/README.md) | Exhumed EU | `█████████▍░░░░░░░░░░░░░░` | 38.952% | 31.193% |
| [PowerSlave](PowerSlave-RE/README.md) | PowerSlave · 1996-09-24 | `█████████░░░░░░░░░░░░░░░` | 37.619% | 31.352% |

<!-- progress:end -->

The goal is readable C with justified assembly and a historical build that generates native relocations without Python or precompiled code. Running the games requires the original assets.

## Build and test on Windows

Use 64-bit Python 3.12. From the repository root, run one command per game. Each command launches that game's checks in its own directory. A failed step stops the run.

```powershell
python verify.py Deer
python verify.py EPB
python verify.py Fate
python verify.py Lot7P
python verify.py PowerSlave
```

- **Lot7P** uses local Watcom 10.5, 9.01, 9.5b and DOSBox Staging 0.83.1 kits. See [local setup](Lot7P-RE/README.md#build). The assembly build can run without these kits.
- **PowerSlave** builds three complete images from source. Add `--archive <reference-directory>` for independent comparison.
- Commands in project documentation run from the corresponding game directory. Keep generated output and private inputs there. Use separate checkouts for concurrent work on the same game.

## Work on one game

```powershell
git clone --sparse https://github.com/fgsfds/Build-RE.git Build-EPB
cd Build-EPB
git sparse-checkout set EPB-RE
python verify.py EPB
```

Each imported history is preserved under `<project>/main` and `<project>/assembly`, for example `Fate-RE/assembly`. These snapshots use the original directory layout. Use `git log origin/Fate-RE/main -- tools` to examine earlier tooling changes. Keep the private reference archive and matching-decomp outside this repository.

Follow the [shared instructions](AGENTS.md) and the selected project's restoration workflow. After updating its measured tables, run `python progress.py` and `python progress.py --check`. The index reuses the project bars and percentages without rounding or averaging releases.
