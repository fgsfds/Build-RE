# Building the complete engine and cache

The original 1997 release of Watcom C32 11.0 reproduces the two full
C objects used by Deer 1.06, including shared code across functions.
Use this profile to measure restoration progress. The
[bundled build](EXACT-BUILD.md) still works with this checkout alone.

## Reproduce the build

Use a local Watcom 11.0 installation. The compiler identifies itself as
`Watcom C32 Optimizing Compiler Version 11.0`. Later 11.0c tools change
shared returns and some register assignments. The
[11.0c profile](ENGINE11.md) can reproduce a subset with separate C units.

The [driver](../tools/engine110.py) verifies the DOS compiler, extender and
13 required headers as a set before running anything. The compiler and
headers are local inputs. Do not commit them. For reference the
[historical 11.0 distribution](https://archive.org/details/Watcom_C_11.0)
contains these files under `BINW` and `H`.

| File | SHA-256 |
| --- | --- |
| BINW/WCC386.EXE | `ffb9d956b1e0832a0c1c8e0f980915797562e6e33e32b744cf1f50a48e9bdf68` |
| BINW/W32RUN.EXE | `7fadea2e43a3b9ac9a7bfad479670f4cdd0203a3a8533b3f79f1ff2828898ade` |

On Windows, prepare the independent original and DOSBox Staging as in the
[workflow](RESTORATION-WORKFLOW.md#plan-a-batch). Substitute the local kit
path and use the matching-decomp script selected there.

```powershell
$wc = 'C:/Watcom110'
python tools/restore.py batch --finish --watcom110 $wc --build work/full --rekit $rekit
python tools/restore.py doctor --build work/full
(Get-Content work/full/coverage.json -Raw | ConvertFrom-Json).watcom110
```

Only the two C compilations run under 11.0. Watcom 10.5 still compiles
the game and other registered C units. All DOSBox launches are
windowless and serialized. Each process exits before the next starts.
The build stops after checking the image and loader records.

## What comes from source

[ENGINE.C](../src/build/engine.c), [CACHE1D.C](../src/build/cache1d.c)
and the three project headers come from the
[pinned Rides Again checkout](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera).
The files retain the original credits and [Build license](../BUILDLIC.TXT).
Changes cover provenance, whitespace and ASCII substitutions in DOS
comment diagrams. The compiler uses the original makefile's
`/5r /s /orb` with the DOS target selected explicitly.

| Module | CODE | Compiler | Inline ASM | Expansions | OMF fixups |
| --- | ---: | ---: | ---: | ---: | ---: |
| ENGINE | 127,326 | 115,393 | 11,933 | 1,043 | 6,521 |
| CACHE1D | 5,754 | 5,498 | 256 | 10 | 366 |
| **Total** | **133,080** | **120,891** | **12,189** | **1,053** | **6,887** |

The compiler sees only the staged sources and headers. On the verifier
side the linker checks the checksum and order of all 1,808 ENGINE and
134 CACHE1D OMF records. It disregards source directories, DOS filename
case and dependency timestamps, keeping the filenames themselves.
Everything else must match, including CODE, constants, initialized data,
BSS declarations, publics, external names and complete relocation records.
The resulting objects supply both code and data to the linker.

The full build skips the individual 10.5 replacement spans in those two
objects. It still checks their bounds and relocation identities. The
[rasterizer](EXACT-BUILD.md#build-rasterizer) keeps its C replacements
in both builds. The full WMAKE profile supplies the remaining ranges
from WASM. The standalone engine profile uses NASM.

## Reproduce the inline measurement

After changing the engine sources, regenerate the measurements with the
same installation and run the full build above. To audit without changing
the ledger, omit `--write`.

```powershell
python tools/engine110.py $wc --write
```

1. Compile both normal sources and verify the complete objects. In a
   diagnostic unit the compiler also emits each of the 199 distinct
   assembly helpers between delimiters to measure its instruction width.
2. Recompile both sources twice, replacing each helper with a distinct
   same-width marker in each pass. Measure actual expansions after
   optimization. Unused helpers contribute zero bytes. Merged expansions
   count once. Ordinary compiler intrinsics remain compiler output.
3. Require unchanged public offsets, section length, every ordinary
   instruction and every non-inline reference. An operand must lie
   wholly inside one expansion or outside all of them.
4. Record source and compiler fingerprints, widths, helper counts and
   a digest of the ordered marker sites in the
   [measurement ledger](../tools/data/build110.json). Diagnostic objects
   cannot supply release bytes.

Routine full builds recompile the normal sources and compare the resulting
objects. CI uses the bundled compiler for its own executable and
checks the Markdown table against the source fingerprints, pinned module identities
and measured counts. Repeating the marker experiment requires the 11.0 kit.
