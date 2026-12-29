# Floating-runtime declarations

Reconstructed 2026-11-24 from the pinned Open Watcom source family and
the three original DOS consumers, symbols and LE records. The source
adds 186 / 190 / 186 initialized data bytes for US, EU and September.
The full source notice, modification date and fingerprints are retained
in [FLOAT-RUNTIME-NOTICE.txt](FLOAT-RUNTIME-NOTICE.txt) and the assembly,
with the [Sybase Open Watcom license](../licenses/SYBASE-OPEN-WATCOM.txt).

## Save area and scalar state

`watcom_float_runtime_data.s` emits the stored `my87` state as named
fields: a 28-byte protected-mode x87 environment, eight ten-byte x87
registers, a ten-byte floating temporary, and a null continuation dword.
All stored fields start at zero. This is 122 bytes. The following two
bytes are separately proved [linker alignment](WATCOM-DATA-ALIGNMENT.md).

The original save/restore operations establish the environment and
register extents. The DOS continuation is at relative offset 118.
The newer published layout inserts a `stktop` field there; the original
code establishes the DOS layout used here. The implementation does not
apply that newer member layout to these executables.
[Published emulator structure](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/fpuemu/386/inc/386fpemu.inc)

Other groups emit the two zero-initialized hook bytes, the `0x127f`
control word, and `_MaxPrec = 17` as a signed dword. The control word
combines affine infinity mode, nearest rounding, 53-bit precision,
exception masks and the fixed bit. EU additionally emits the published
zero dword shared by `__chipbug` and `___chipbug`; byte accesses do not
shorten its declared storage. The two-byte hook/control-word tails are
separately proved linker alignment. The 128-byte `_FPArea` BSS is excluded.

## Binary64 values and callbacks

`__HugeValue` and the four scale constants encode positive infinity,
negative infinity, and the two signed largest finite binary64 values.
The generator derives these from the 11-bit exponent, 52-bit fraction
and sign bit. The assembly uses the same bit-field formulas rather
than an uninterpreted word table.
[Original scale declarations](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/mathlib/old/scale.c)

The EFG print/scan pointers both target `_no_support_loaded_` initially.
The Save8087/Rest8087 pointers initially target `_do_nothing_`.
Named release bindings supply the actual routine offsets. Every release
retains four exact kind-7, flags-16, Object 1 LE records. Descriptor pages
remain object-relative in the manifest and translate with the physical
object context. September's existing incoming hook operand retains its
two page records; no incoming code descriptor is removed.

## Verification

`float_runtime_data.py` generates all typed fields without originals,
assembly sources or research catalogs. Independent complete-inventory
byte and origin hashes cover every release, including EU's extra group.
The verifier requires exact source bindings, whole-span data attribution,
and all six fields of the outgoing descriptors, including translated pages.

Tests assemble all 25 placements to their original hashes, validate
the save-area extent and binary64 meanings, exercise physical page
translation, and reject missing or altered pointer descriptors and
expanded tails. Isolated generation needs only the Python model and
its shared helper. All additions are data; full rebuilds still use
the unrestored reference payload.
