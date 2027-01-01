# EPB-RE

Reconstruction of both DOS `GAME.EXE` releases of **Extreme Paintbrawl**.

AI performed the entire restoration. The original game, engine and libraries
are the work of their credited authors.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `EPB-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | Retail 1.0 | Update |
| --- | ---: | ---: |
| Restored C | **47.320%** `███████████▍░░░░░░░░░░░░` | **45.958%** `███████████░░░░░░░░░░░░░` |
| ASM to reconstruct | **15.620%** `███▊░░░░░░░░░░░░░░░░░░░░` | **16.341%** `███▉░░░░░░░░░░░░░░░░░░░░` |
| ASM to keep | **4.364%** `█░░░░░░░░░░░░░░░░░░░░░░░` | **4.426%** `█░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **2.722%** `▋░░░░░░░░░░░░░░░░░░░░░░░` | **2.770%** `▋░░░░░░░░░░░░░░░░░░░░░░░` |
| Precompiled libraries | **32.696%** `███████▉░░░░░░░░░░░░░░░░` | **33.275%** `████████░░░░░░░░░░░░░░░░` |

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
