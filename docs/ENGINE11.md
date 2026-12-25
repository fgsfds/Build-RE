# Building additional engine routines with Watcom 11.0c

Use [Watcom 11.0](BUILD110.md) for complete modules when available.
This page describes the separate, partial 11.0c build.

The [bundled build](EXACT-BUILD.md) and GitHub Actions use Watcom 10.5.
With a local 11.0c installation the same linker can take seven more units
from [engine source](../src/enginera). The same compiler directly builds
35 registered [C routines](../src) that need guarded substitutions under
10.5. ENGINE.OBJ and CACHE1D.OBJ still supply the remaining code and
initialized data and serve as comparison inputs.

Ken Silverman's [build notes](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera/SREADME.TXT)
identify the 11.0 compiler family. The [engine makefile](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera/MAKEFILE)
uses `/5r /s /orb`. Watcom documents the new branch prediction option
in its [11.0 release notes](https://openwatcom.org/ftp/archive/11.0c/docs/creadme.pdf#page=73).
The bundled compiler rejects `/ob`. The 11.0c compiler reproduces the
units below. Other routines in the same source release differ, particularly
at shared epilogues.

## Reproduction

On Windows, point `$wc11` at an existing Watcom 11.0c installation. The
driver validates both `binnt/wcc386.exe` and `binnt/wccd386.dll` against
the [compiler hashes](../tools/engine11.py). No compiler files are copied
into this repository. Stage the independent original and the windowless
runner as described in the [workflow](RESTORATION-WORKFLOW.md#plan-a-batch).

```powershell
$wc11 = 'C:/watcom11'
python tools/restore.py batch --finish --watcom11 $wc11 --build work/engine11
python tools/restore.py doctor --build work/engine11
(Get-Content work/engine11/coverage.json -Raw | ConvertFrom-Json).watcom11
```

The ordinary C units still compile in serialized DOSBox Staging sessions.
The extra units use the Win32-hosted DOS cross-compiler. Each builds in
isolation with only project declarations. The assembler, DOS libraries,
loader checks and final SHA-256 stay the same.

## Additional source ownership

These measurements are incremental to the [bundled coverage](../README.md#restoration).
They include only bytes that would otherwise come from the pinned engine.

| Unit | Added bytes | Compiler | Inline ASM | OMF fixups |
| --- | ---: | ---: | ---: | ---: |
| [VBE transfer](../src/enginera/vbe_transfer.c) | 257 | 215 | 42 | 22 |
| [Palette set and read](../src/enginera/vbe_palette.c) | 731 | 707 | 24 | 21 |
| [VGA modes and clear](../src/enginera/video_modes.c) | 470 | 338 | 132 | 14 |
| [Quadrilateral clipping](../src/enginera/clippoly4.c) | 739 | 723 | 16 | 30 |
| [Textured map](../src/enginera/drawmapview.c) | 5,577 | 4,765 | 812 | 296 |
| [Stereo interrupt](../src/enginera/stereo_interrupt.c) | 162 | 154 | 8 | 11 |
| [Stereo installation](../src/enginera/stereo_install.c) | 284 | 284 | 0 | 14 |
| **Total** | **8,220** | **7,186** | **1,034** | **408** |

## Previously guarded routines

These [registered routines](../tools/engine11.py) already have C sources.
The 11.0c build links their full outputs without substitutions. Seven
use separate implementations in [src/enginera](../src/enginera) to keep
the original cache loops, lookup tables and inline primitives readable.
The rest share sources with the bundled build.

| Module | Routines | Bytes | Compiler | Inline ASM | OMF fixups | Guards removed | Compiler gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ENGINE | 25 | 7,080 | 6,540 | 540 | 406 | 4,515 | 4,359 |
| CACHE1D | 10 | 3,008 | 2,939 | 69 | 165 | 1,779 | 1,773 |
| **Total** | **35** | **10,088** | **9,479** | **609** | **571** | **6,294** | **6,132** |

Of the 609 inline bytes, the bundled build already counts 447. The
additional 162 bytes include two copies of the 61-byte buffer transfer
in `setviewtotile`, 34 bytes of fixed-point math in the lookup table
loaders and six bytes of string operations in the compression routines.

Both tables together add 13,318 compiler bytes, or 2.591 percentage
points on the 513,920-byte denominator. The local report records per-unit
counts under `watcom11.units` and `watcom11.registered`. The README
shows the complete 11.0 profile and the bundled baseline separately.

## What is checked

- The original object determines the expected public order, bounds and
  symbolic OMF references. Compare instructions, operand widths, frame,
  target and addend before linking. Named messages and filenames must
  bind to unique CONST entries at their original module offsets.
  Resolve local names for C library functions and the previous wall field
  independently through the registered symbol bindings.
- The palette pair spans 732 bytes. Its shared return at `0x336a0` also
  serves as `loadvoxel_`, already provided by a one-byte C replacement.
  The verifier requires this exact overlap. The palette success block at
  `0x336a1` stays reachable.
- For sources containing inline assembly, two diagnostic compilations
  mark the bodies at their measured widths.
  Their public offsets, ordinary instructions and outside references must
  stay unchanged. The driver rejects split operands and unexpected counts.
  Only the unmarked compiler output is linked.
- The linker takes the selected bytes and fixups from the new objects,
  then compares the entire 127,326-byte engine and its 6,059 LE sites
  against the pinned module. For registered intervals it checks both
  compilers, then takes the unpatched 11.0c result. Any mismatch or unused
  replacement fails the build. The full gate checks the independent
  original, including all ordered loader records.

Sources are adapted from the [pinned Rides Again checkout](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera).
See [BUILDLIC.TXT](../BUILDLIC.TXT) for the original license.
