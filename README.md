# PowerSlave-RE

Byte-identical reconstruction of the DOS versions of PowerSlave and Exhumed.
All three executables build from tracked assembly and metadata. Playing the
games requires the original game data.

## Restoration

**100% binary match.** All 2,456,316 bytes match across the three releases.
[`main`](https://github.com/fgsfds/PowerSlave-RE/tree/main) contains the C
reconstruction. [`assembly`](https://github.com/fgsfds/PowerSlave-RE/tree/assembly)
preserves the original assembly baseline.

<!-- code-attribution:start -->

| Measure | PowerSlave US | Exhumed EU | PowerSlave Sep 24 |
| --- | ---: | ---: | ---: |
| Restored C | **25.600%** `██████▏░░░░░░░░░░░░░░░░░` | **26.893%** `██████▌░░░░░░░░░░░░░░░░░` | **25.720%** `██████▏░░░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **70.923%** `█████████████████░░░░░░░` | **69.652%** `████████████████▊░░░░░░░` | **70.761%** `█████████████████░░░░░░░` |
| ASM to keep | **3.478%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.455%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.518%** `▉░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **20.061%** `████▉░░░░░░░░░░░░░░░░░░░` | **20.095%** `████▉░░░░░░░░░░░░░░░░░░░` | **20.354%** `████▉░░░░░░░░░░░░░░░░░░░` |
| Precompiled code | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

Each column uses the instruction bytes in that executable. The September 24
column covers the modified 1996 build. Restored C matches Watcom output.
The exact builds still use assembly for those ranges. WMAKE / WLINK measures
native linking separately and overlaps the source categories. The
[final historical build](docs/RESTORATION-WORKFLOW.md#historical-linking)
must use as much readable C as possible, keep justified assembly and
reproduce all three files without Python or precompiled code.

See [instruction counts by release](docs/C-RESTORATION-PROGRESS.md#measured-coverage)
and the [restoration workflow](docs/RESTORATION-WORKFLOW.md).

## Build

Use Python 3.10 or newer. Windows builds use the bundled NASM and GNU tools.
See [tool setup](docs/EXACT-BUILD.md) for other platforms.

```sh
python -B tools/build_source_only.py --out out/source-only
```

The [source-only builder](docs/INDEPENDENT-BUILD.md) needs no original
executables. It checks size, CRC32 and SHA-256 for all three releases before
writing any executable under its release directory.

| Release | Output under `out/source-only/` | CRC32 |
| --- | --- | --- |
| PowerSlave US retail | `powerslave-us-retail/PS.EXE` | `BEBF9963` |
| Exhumed EU retail | `exhumed-eu-retail/EX.EXE` | `08B4E9A2` |
| PowerSlave, September 24, 1996 (archived modified build) | `powerslave-1996-09-24-modified/PS.EXE` | `D5E90245` |

See the [version changelog](CHANGELOG.md), [executable layout](docs/RECONSTRUCTION.md)
and [optional comparison with original files](docs/EXACT-BUILD.md#build-and-compare-the-full-executables).

## Credits and licenses

See [BUILDLIC.TXT](BUILDLIC.TXT), [GPL-2.0.TXT](GPL-2.0.TXT) and the
[Open Watcom license](licenses/SYBASE-OPEN-WATCOM.txt). For the bundled tools, see the
[NASM license](tools/inputs/nasm/LICENSE), [checksums](tools/inputs.sha256),
[legacy NASM build notes](docs/LEGACY-NASM.md) and [GNU toolchain provenance](docs/GNU-TOOLCHAIN.md).
