# EPB-RE

Reconstruction of both DOS `GAME.EXE` releases of **Extreme Paintbrawl**.

AI performed the entire restoration. The original game, engine and libraries
are the work of their credited authors.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `EPB-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Restored C | **32.863%** `███████▉░░░░░░░░░░░░░░░░` | **33.684%** `████████▏░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **30.301%** `███████▎░░░░░░░░░░░░░░░░` | **28.844%** `██████▉░░░░░░░░░░░░░░░░░` |
| ASM to keep | **4.138%** `█░░░░░░░░░░░░░░░░░░░░░░░` | **4.207%** `█░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **2.722%** `▋░░░░░░░░░░░░░░░░░░░░░░░` | **2.769%** `▋░░░░░░░░░░░░░░░░░░░░░░░` |
| Precompiled libraries | **32.699%** `███████▉░░░░░░░░░░░░░░░░` | **33.264%** `████████░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

## Build and verify

Run from the project directory on Windows with Python 3.12. The optional research tests use Capstone and pycparser. The root verifier also looks for them in `work/research/`.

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
- [Agent instructions](../AGENTS.md)
- [Executable layout and reconstruction](docs/reconstruction.md)
- [Bundled tool checksums](tools/inputs.sha256)

## Licenses

See [BUILDLIC.TXT](BUILDLIC.TXT), [GPL-2.0.TXT](GPL-2.0.TXT),
[NASM 3.02](tools/inputs/nasm/LICENSE) and
[DOSBox Staging](tools/inputs/dosbox-staging/LICENSE.txt).
