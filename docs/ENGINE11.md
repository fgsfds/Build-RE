# Building additional engine routines with Watcom 11.0c

The [bundled build](EXACT-BUILD.md) and GitHub Actions use Watcom 10.5.
With a local 11.0c installation the same linker can take seven more units
from [engine source](../src/enginera). The original ENGINE.OBJ remains a
comparison input and supplies its other code and initialized data.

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

The gain in compiler-generated coverage is 1.398 percentage points on the
513,920-byte denominator. See `watcom11` in the local coverage report for
whole-program totals. The default chart remains reproducible on a checkout
with only the bundled tools.

## What is checked

- The original object determines the expected public order, bounds and
  symbolic OMF references. Compare instructions, operand widths, frame,
  target and addend before linking. Two named error strings bind to unique
  original CONST entries at offsets 0 and 340.
- The palette pair spans 732 bytes. Its shared return at `0x336a0` also
  serves as `loadvoxel_`, already provided by a one-byte C replacement.
  The verifier requires this exact overlap. The palette success block at
  `0x336a1` stays reachable.
- Two diagnostic compilations mark inline bodies at their measured widths.
  Their public offsets, ordinary instructions and outside references must
  stay unchanged. The driver rejects split operands and unexpected counts.
  Only the unmarked compiler output is linked.
- The linker takes the selected bytes and fixups from the new objects,
  then compares the entire 127,326-byte engine and its 6,059 LE sites
  against the pinned module. The full gate checks the independent original,
  including all ordered loader records.

Sources are adapted from the [pinned Rides Again checkout](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera).
See [BUILDLIC.TXT](../BUILDLIC.TXT) for the original license.
