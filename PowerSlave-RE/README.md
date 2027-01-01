# PowerSlave-RE

Byte-identical reconstruction of the DOS versions of PowerSlave and Exhumed.
All three executables build from tracked assembly and metadata. Playing the
games requires the original game data.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `PowerSlave-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | PowerSlave US | Exhumed EU | PowerSlave Sep 24 |
| --- | ---: | ---: | ---: |
| Restored C | **37.163%** `████████▉░░░░░░░░░░░░░░░` | **38.352%** `█████████▎░░░░░░░░░░░░░░` | **37.334%** `█████████░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **59.325%** `██████████████▎░░░░░░░░░` | **58.159%** `██████████████░░░░░░░░░░` | **59.113%** `██████████████▏░░░░░░░░░` |
| ASM to keep | **3.512%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.489%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.553%** `▉░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **30.789%** `███████▍░░░░░░░░░░░░░░░░` | **30.726%** `███████▍░░░░░░░░░░░░░░░░` | **31.203%** `███████▌░░░░░░░░░░░░░░░░` |
| Precompiled code | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

## Build

Use Python 3.10 or newer. Windows builds use the bundled NASM and GNU tools.
See [tool setup](docs/EXACT-BUILD.md) for other platforms.

```sh
python -B tools/build_source_only.py --out work/source-only
```

The [source-only builder](docs/INDEPENDENT-BUILD.md) needs no original
executables. It checks size, CRC32 and SHA-256 for all three releases before
writing any executable under its release directory.

| Release | Output under `work/source-only/` | CRC32 |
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
