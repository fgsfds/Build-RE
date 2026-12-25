# Building additional engine routines with Watcom 11.0c

The [bundled build](EXACT-BUILD.md) and GitHub Actions use Watcom 10.5.
With a local 11.0c installation the same linker can take seven more units
from [engine source](../src/enginera). The same compiler directly builds
22 registered [C routines](../src) that need guarded substitutions under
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
The 11.0c build links their entire compiler outputs without substitutions.
Each compiler gain below is limited to bytes that needed guards under 10.5.
The existing 323 inline bytes count once.

| Module | Routines | Bytes | Compiler | Inline ASM | OMF fixups | Guards removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ENGINE | 18 | 4,383 | 4,060 | 323 | 171 | 2,990 |
| CACHE1D | 4 | 744 | 744 | 0 | 57 | 268 |
| **Total** | **22** | **5,127** | **4,804** | **323** | **228** | **3,258** |

Both tables together add 10,444 compiler bytes, or 2.032 percentage
points on the 513,920-byte denominator. The local report records per-unit
counts under `watcom11.units` and `watcom11.registered`. The default chart
remains reproducible on a checkout with only the bundled tools.

## What is checked

- The original object determines the expected public order, bounds and
  symbolic OMF references. Compare instructions, operand widths, frame,
  target and addend before linking. Named error strings bind to unique
  CONST entries at ENGINE offsets 0 and 340 and CACHE1D offset 315.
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
