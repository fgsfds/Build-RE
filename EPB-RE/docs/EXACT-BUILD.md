# Exact build and verification

Use Windows and Python 3.12 to reproduce the CI build. The build uses the
Python standard library, bundled NASM 3.02 and the pinned Watcom compiler
under windowless DOSBox Staging. The C build requires the Windows runner.

Run this command from the repository root:

```sh
python tools/build_epb.py
```

The verifier checks both the size and SHA-256 of each build against
the [pinned values](../tools/inputs/versions.json) measured from the originals.
It writes the verified executables to `out/retail-1.0/GAME.EXE` and
`out/update/GAME.EXE`. The build requires no original executable.

To select a different NASM executable, run
`python tools/build_epb.py --nasm /path/to/nasm`.

The script checks the bundled [tool hashes](../tools/inputs.sha256) before use.
The OMF linker checks each object member against its pinned SHA-256 before
linking it. See the [reconstruction notes](reconstruction.md#build-inputs)
for the input layouts and provenance.

For [C restoration](RESTORATION-WORKFLOW.md) acceptance, run
`python tools/restore.py validate`. This invokes the same production build
and records source, tool and output identities under `work/restoration-build/`.
For tooling changes, reproduce [CI](../.github/workflows/build.yml) with
the following commands.

```powershell
python tools/restore.py validate --full
python tools/restoration_coverage.py --check
```

The full suite includes optional shared-engine research tests when
`pycparser` is installed. Building the executables requires no third-party
Python packages.
