# EPB-RE

Reconstruction of both DOS `GAME.EXE` releases of **Extreme Paintbrawl**.

AI performed the entire restoration. The original game, engine and libraries
are the work of their credited authors.

## Restoration

**100% binary match for both releases.** The rebuilt executables match the
originals byte for byte, including the order and contents of the LE relocation
records. Source recovery continues on `main`. The
[assembly branch](https://github.com/fgsfds/EPB-RE/tree/assembly) preserves
the build before C restoration.

| Release | File bytes | LE relocations | CRC32 |
| --- | ---: | ---: | --- |
| Retail 1.0 | 1,008,031 | 28,620 | `D6CC00A8` |
| Update (1.01 / 1.1 / 1.91) | 993,855 | 28,383 | `4228EC31` |

<!-- code-attribution:start -->

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Restored C | **15.347%** `███▋░░░░░░░░░░░░░░░░░░░░` | **15.632%** `███▊░░░░░░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **47.977%** `███████████▌░░░░░░░░░░░░` | **47.062%** `███████████▎░░░░░░░░░░░░` |
| ASM to keep | **3.852%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.916%** `█░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **2.586%** `▋░░░░░░░░░░░░░░░░░░░░░░░` | **2.630%** `▋░░░░░░░░░░░░░░░░░░░░░░░` |
| Precompiled libraries | **32.824%** `███████▉░░░░░░░░░░░░░░░░` | **33.390%** `████████░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

Each column uses that release's measured CODE bytes. **Restored C** counts
compiler-generated instructions. Assembly includes standalone and inline
instructions. **ASM to keep** covers the [hardware routines](src/hardware.asm),
the [Build rasterizer](src/build/raster.asm), [Watcom assembly](docs/reconstruction.md#watcom-runtime-sources),
the [AudioLib mixers](src/audio/SOURCE.md#assembly) and audited original
inline helpers in the cache, network and audio modules. Unreplaced
library and startup code counts only as **Precompiled libraries**.

**WMAKE / WLINK** counts instructions in [independently linked modules](docs/reconstruction.md#native-core-link).
It overlaps the source categories. The complete [game build](docs/reconstruction.md#build-inputs)
still uses Python for layout and LE relocations.

The goal for both releases is maximum readable C, justified assembly and
[historical WMAKE/WLINK builds](docs/reconstruction.md#conventional-build-migration)
without Python or precompiled code. The [library inventory](docs/C-RESTORATION-PROGRESS.md)
tracks the remaining binary inputs.

## Build and verify

On Windows with Python 3.12, run this from the repository root.

```powershell
python tools/build_epb.py
```

The build writes `out/retail-1.0/GAME.EXE` and `out/update/GAME.EXE` and
checks both against the [pinned sizes and SHA-256 hashes](tools/inputs/versions.json).
Building requires no original executable or game assets. Playing requires
the original assets.

## Project guides

- [Version changelog](CHANGELOG.md)
- [Exact build and verification](docs/EXACT-BUILD.md)
- [Exact C restoration workflow](docs/RESTORATION-WORKFLOW.md)
- [Shared source references](docs/BUILD-SOURCE-REFERENCES.md)
- [Stopped probes and research leads](docs/C-RESTORATION-ATTEMPTS.md)
- [Agent instructions](AGENTS.md)
- [Executable layout and reconstruction](docs/reconstruction.md)
- [Bundled tool checksums](tools/inputs.sha256)

## Licenses

See [BUILDLIC.TXT](BUILDLIC.TXT), [GPL-2.0.TXT](GPL-2.0.TXT),
[NASM 3.02](tools/inputs/nasm/LICENSE) and
[DOSBox Staging](tools/inputs/dosbox-staging/LICENSE.txt).
