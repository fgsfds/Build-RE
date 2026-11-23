# Exact build and verification

Use Python 3.10 or later. On Windows the scripts verify and use the bundled
NASM 3.02 and GNU Binutils 2.45. On other platforms, install NASM and GNU
Binutils 2.45 or later. Pass `--nasm /path/to/nasm` to select NASM and set
`POWERSLAVE_GNU_BIN` to a directory containing GNU `as`, `ld`, `objcopy`, and
`nm` to select those tools. Without an override, non-Windows builds find GNU
tools on PATH. See [GNU toolchain provenance](GNU-TOOLCHAIN.md).

## Verify the reconstructed source

From the repository root, run:

```sh
python -B tools/verify_source.py
```

This assembles 31,611 bytes for US retail, 31,638 for EU retail, and 30,496 for
the September target, and checks the resulting spans
against their [pinned sizes and SHA-256 hashes](../tools/inputs/source-spans.json).
The [GitHub Actions workflow](../.github/workflows/build.yml) runs the
same command on pushes. This check needs only this repository.

The angle table is calculated during assembly from
[`tools/angle_table.py`](../tools/angle_table.py); there is no checked-in
table dump. To inspect the generated NASM source independently, run
`python -B tools/angle_table.py`. Its values remain covered by the pinned
source hashes, so changes in floating-point math cannot silently alter
an accepted reconstruction.

Additional complete modules are registered in `extra_sources` in the source
manifest. The source check validates their sizes, hashes and relocation
operands without historical executables. Full rebuilds additionally compare
their pinned LE relocation descriptors against the verified reference.
New descriptors store `[relative_operand_site, kind, flags, target_object,
target_offset, record_page]`. Cross-page operands retain both page records;
older five-field descriptors remain accepted for existing callers.
Run `python -B -m unittest discover -s tools/tests` for relocation rejection
checks and `python -B tools/restoration_coverage.py` for instruction coverage.


## Build and compare the full executables

Supply the `binaries/powerslave-exhumed` folder from the
[private DOS archive](https://github.com/fgsfds/dos-build-exe-archive/tree/3e80a423c6048ced9f042f59ec1fd99a2ac90809/binaries/powerslave-exhumed).
Run both commands from a writable directory:

```sh
python -B tools/build_powerslave.py /path/to/archive/binaries/powerslave-exhumed
python -B tools/compare_versions.py /path/to/archive/binaries/powerslave-exhumed
```

The builder verifies each original and rebuilt executable against the
[pinned fingerprints](../tools/build_powerslave.py), compares the files
directly, and writes verified results under `out/`, in the original
release directories. The comparison command prints the LE and Watcom
debug measurements and the pairwise game symbol changes used in the changelog.

To relink the verified Watcom code sections, add
`--clib /path/to/watcom/LIB386/DOS/CLIB3R.LIB` to the build command.
Use the DOS Watcom C/C++ 10.0a library with SHA-256
`8241274ed4fd62f81b1524025cf0207245690241a340ba7388624145518a3eca`.
The optional library path reproduces the additional matches listed in
the reconstruction notes. The standard path reads those spans from
the reference executables.

The manually dispatched `full_rebuild` workflow input runs the full
comparison on GitHub Actions. It requires the repository secret
`DOS_ARCHIVE_READ_TOKEN` with read access to the private archive.
The ordinary push workflow runs the source check independently.

## Executable fingerprints

| Release | Bytes | CRC32 | SHA-256 |
| --- | ---: | --- | --- |
| PowerSlave US retail | 818,966 | `BEBF9963` | `208a361e339369cc04a57e8c1a0358a688e797231a2be06fba7fb94d526ef718` |
| Exhumed EU retail | 825,341 | `08B4E9A2` | `83ed7fb7a440e5364409516c9ff1798e29e00aa438a9de0348e1277c73e6691a` |
| September 24, 1996, archived modified | 812,009 | `D5E90245` | `1d4cd21ac8b37f6208584ff01d455cf75295268d962f2e1872c1a00ebbee7ac2` |
