# MACT386 source contributions

The [extended Watcom build](../../docs/CONVENTIONAL.md) uses the
[WMAKE recipe](../conventional/mact.mak) and [WLINK inputs](../conventional/mact.rsp)
to build all twelve members used by Deer. Their 22,292 bytes include
21,844 compiler bytes, 239 inline assembly bytes, 93 joystick assembly
bytes and 116 bytes of data. The progress bars count 22,176 bytes of code.
The full WLINK stage runs without `MACT386.LIB`. The verifier compares each
object with the pinned archive before the exact link. The smaller builds
still use the archive.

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
| `control.c`, `control.h`, `mouse.h` | Keyboard, mouse, joystick and external input | Deer MACT386 object and 3D Realms public interfaces in `control_complete/C-counterpart/include/` |
| `zone.c`, `_zone.h` | Zone allocation, block lists and DPMI memory information | `zone/zone_counterpart.c` and `zone/include/_zone.h` |

Deer uses one source directory with the shared declarations from upstream
`scriplib/`, `tokenlib/_tokenli.h`, `include/` and the complete licensed
`vidmsdos/KEYBOARD.H` and `vidmsdos/VID.H`. Filenames and whitespace are
normalized. No recovered executable or compiled library member is supplied here.

## Utility callbacks and arithmetic

[HeapSort](util_lib.c) starts its element indices at one. Following
[EPB's MACT reconstruction](https://github.com/fgsfds/EPB-RE/blob/26c9856ef9f39db6f6c912fe7d1d5a92934353ef/src/game/mactutil.c),
store the base minus one element width as a 32-bit address. Convert back
to a pointer only after adding the position of a valid element. Supply a
positive width and both [callbacks](util_lib.h). Each receives two element
pointers in EAX and EDX. The comparator returns a signed result in EAX.
Load the base once per callback and reload it between comparison and swap.
The routine shares static state across calls. Keep the callback typedefs
local to this translation unit. Putting them in the shared header moves
`_CONTROL_AxesMap` from offset 120 to 280 in the controller's BSS, even
though the code and its 470 symbolic fixups still match.

The hex accumulator and the top byte in the long byte swap use unsigned
shifts. The original object has 961 bytes in `_TEXT` and 61 fixups.
The first four bytes initialize the local separators in `CheckParm`.
Their absolute load is at operand offset `0x7e`. The first public starts
at offset four, leaving 957 instruction bytes.

## Controller

[control.c](control.c) reconstructs Deer's 49 routines using the symbols,
data offsets, calls and control flow in the pinned MACT386 member.
The [upstream controller research](https://github.com/abedegno/duke3d-1.3d/tree/69037cb710a2017f55da983754fc72e225789cc0/src/mact/control_complete/C-counterpart)
provided a comparison for the compiler context and input algorithms.
Its notes credit Jonathon Fowler's JFMact and Rise of the Triad's RT_IN.C.
The public [control](control.h) and [mouse](mouse.h) headers retain the
3D Realms notices.

Preserve the order of the internal prototypes and state declarations.
Watcom 10.5 changes the offsets of the static axis, button and key arrays
when that order changes. The ECX constraint on button release has an
empty body and no memory effects. This allows the compiler to keep the
double-click deadline computation outside the loop.

The object matches all 6,329 bytes of `_TEXT`, five section descriptors,
90 public and static labels and 470 symbolic fixups. The three expansions
of `FixedMulShift` account for 15 bytes, including the copy inlined in
device polling. WLINK verifies 373 LE sites for this member.

The [switch checks](../../tools/mact_layout.py) account for 28 pointers
in five tables before the joystick button, axis, user input and startup
routines. Startup has two adjacent tables with different jump operands.
Verify the 112 table bytes and their relocations in the full section.
Only the remaining 6,217 bytes contribute to code coverage.

## Matching evidence

Use Watcom C32 10.0 GA for the first seven modules with `/omaxnet /zp4 /5r`.
The 10.0b compiler used for audio changed byte comparisons and register
allocation in six of the seven modules.

TASK_MAN, DEBUG, ZONE and CONTROL use Watcom 10.5 with the same flags and
10.0 GA headers.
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
