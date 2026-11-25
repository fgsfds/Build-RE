# Independent assembly construction

Run the source-only constructor without a reference directory:

```sh
python -B tools/build_source_only.py --out out/source-only
```

It assembles the restored sources and generates MZ fields, LE metadata and
Watcom debug data. It requires the same NASM/GNU tools as source verification.
It does not read the original game executables, the raw `dos-stub.bin`, or
historical object/library payloads. It has no reference-input argument and
does not invoke the reference-assisted rebuild function.

The reconstruction is still incomplete. The command currently exits **2**
after reporting nonmatching whole-file pins and writes no accepted EXEs.
This command's presence does not establish a matching independent build.
The reference-assisted build remains available for separate verification.

To retain diagnostic output explicitly:

```sh
python -B tools/build_source_only.py --out out/source-only \
  --diagnostics work/independent-diagnostics
```

The diagnostic directory receives `PS.EXE.candidate.bin` or
`EX.EXE.candidate.bin` under each release name, and `report.json` records
actual/expected hashes, assembled extents and audited Python input reads.
These `.bin` files are incomplete candidates, not accepted executables.
Exit status 1 indicates a construction or validation error. Exit status 0
requires all three complete size/CRC32/SHA-256 pins to match.

## Construction and acceptance

Image storage starts at zero with extents from the typed layout catalogs.
Assembled spans overlay that storage after independent size/hash checks.
Conflicting overlaps and invalid bounds are errors. Every stored LE operand
must belong to assembled source, and the loader verifies its actual value;
the constructor never repairs an operand from relocation metadata.

The complete MZ stub is generated from named source spans and typed metadata;
its whole hash matches independently without reading the original stub.
Remaining unclassified game-object bytes receive no historical type,
stack-capacity or padding interpretation. Default zero backing earns no
source-restoration credit. It cannot replace a nonzero missing initializer,
and the whole-file hash gate rejects such candidates.

All three complete results must pass before any accepted EXE is created or
changed. A failure preserves existing output files. Diagnostics use separate
filenames even for the releases whose pins happen to match. Explicit runtime
checks remain enabled with Python `-O`.

The CLI installs a Python file-open audit guard before importing local
generators. It rejects game-EXE reads and all raw-stub/reference-archive opens;
write-only game-named outputs are permitted only below the requested output
root. Importing the module alone installs no global hook. Because native
assemblers do not inherit Python audit hooks, a separate scan rejects `incbin`
and `.incbin` in assembly sources and nested source includes. Assemblers use
the pinned toolchain and readable assembly/generator inputs.

Regression checks cover corrupt source extents/hashes, conflicting overlaps,
missing and duplicate targets, independent size/CRC/hash failures, unchanged
existing outputs on partial failure, forbidden file opens, write-only output,
optimized Python, binary inclusion and diagnostics-only CLI failure. Actual
construction of all three targets and a separate original-pinned comparison
remain necessary acceptance evidence when this tooling changes.

The goal remains independent matching assembly for all three targets. Pause
only when their complete-file pins match without original-byte dependencies;
do not start C conversion.
