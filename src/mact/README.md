# MACT386 source contributions

The [extended Watcom build](../../docs/CONVENTIONAL.md) uses the
[WMAKE recipe](../conventional/mact.mak) and [WLINK inputs](../conventional/mact.rsp)
to replace eleven members of `MACT386.LIB`. Only `control.c` still comes
from the pinned archive.

## Joystick

[joystick.asm](joystick.asm) reconstructs the game port polling routine
from the pinned Deer library. As in [Fate's WMAKE recipe](https://github.com/fgsfds/Fate-RE/blob/656abfdbc7f8d4ea95ef4e5d22fe1bfd0b867908/experiments/conventional/makefile),
use the DOS assembler from Watcom 10.5. Keep the empty `_TEXT`, the 17
uninitialized bytes of `_DATA` and the private `TEXT` segment with no
class. The last segment becomes LE object 2 at `0x90000` in Deer. Compare
all three segments, the six public symbols and all five fixups including
the group frames. The 93 instruction bytes count as assembly source.

## C source origin and notices

Adapted for Deer-RE on 26 December 2026 from
[abedegno/duke3d-1.3d at 69037cb7](https://github.com/abedegno/duke3d-1.3d/tree/69037cb710a2017f55da983754fc72e225789cc0/src/mact).
These are reconstructions. The accepted matches establish the emitted code
and data for Deer. Source spelling and historical build commands can differ.

The files retain their original copyright and [GPL-2.0-or-later](../../GPL-2.0.TXT)
notices. Sources credited upstream include Apogee Software's Rise of the
Triad release (Copyright 1994–1995 Apogee Software, Ltd.) and the Duke
Nukem 3D extras (Copyright 1996, 2003 3D Realms Entertainment).
The [upstream evidence](https://github.com/abedegno/duke3d-1.3d/tree/69037cb710a2017f55da983754fc72e225789cc0/evidence)
records the source history by component.

| File | Role | Upstream material |
| --- | --- | --- |
| `util_lib.c` | Numeric parsing, endian conversion, sorting and error reporting | MACT utility reconstruction and ROTT routines |
| `file_lib.c` | File tracking, buffered reads and writes, DOS paths | MACT file reconstruction and ROTT RT_UTIL.C |
| `keyboard.c` | Keyboard state and queue management | Apogee keyboard interfaces and reconstruction |
| `scriplib.c`, `tokenlib.c` | Setup file parsing and tokenization | Duke extras headers and MACT reconstructions |
| `mathutil.c` | Distance and fixed-point angle calculations | ROTT math, WATCOM.H and RT_SQRT.H |
| `vidmsdos.c` | Indexed video operations and keyboard interrupt handling | Duke extras interfaces and ROTT ISR.C protocol |
| `task_man.c` | Timer interrupt, task queue and scheduling | James R. Dose's scheduler in `taskman_late/`, header from `time/include/` |
| `debug.c` | Diagnostic masks, levels and output handlers | MACT `debug/` reconstruction and Duke extras headers |
| `zone.c`, `_zone.h` | Zone allocation, block lists and DPMI memory information | `zone/zone_counterpart.c` and `zone/include/_zone.h` |

Deer uses one source directory with the shared declarations from upstream
`scriplib/`, `tokenlib/_tokenli.h`, `include/` and the complete licensed
`vidmsdos/KEYBOARD.H` and `vidmsdos/VID.H`. Filenames and whitespace are
normalized. No recovered executable or compiled library member is supplied here.

## Matching evidence

Use Watcom C32 10.0 GA for the first seven modules with `/omaxnet /zp4 /5r`.
The 10.0b compiler used for audio changed byte comparisons and register
allocation in six of the seven modules.

TASK_MAN, DEBUG and ZONE use Watcom 10.5 with the same flags and 10.0 GA headers.
The timer uses the MACT allocation callbacks. Its 15 interrupt flag operations
occupy 37 inline bytes. The optional stack switch helpers have no expansions.
Both diagnostic entry points evaluate the mode into a local Boolean before
testing the level or mask. This preserves the original instruction sequence.

In `Z_Malloc`, Watcom keeps the owner in EBP and saves the zone index on
the stack. Constrain the remaining size to EDI only in the split branch.
The register declaration has no instruction body. All 2,367 code bytes,
including the allocator, match the archive member without corrections.
The original reallocation logic copies the stored block size including
the header. This restoration preserves that behavior.

The [verifier](../../tools/mact_layout.py)
compares loaded sections, public and static labels, external symbols and
ordered symbolic fixups, then checks both link layouts.

The only accepted descriptor difference is the alignment of the zero-length
fifth `_BSS` in FILE_LIB and MATHUTIL. The archive has paragraph alignment
and this compiler emits doubleword alignment. Both must be empty and have
no labels, definitions or relocation references. The producer never edits
either object.

The [inline measurements](../../tools/data/mact10.json) use separate calibration
and two marker builds. The ClearExtendedKeyPrefix expansion has a four-byte
operand referring to the static ExtendedKeyFlag. Verification requires that
symbol, operand offset, reference kind and addend in addition to the bytes.
