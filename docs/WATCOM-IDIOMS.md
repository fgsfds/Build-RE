# Watcom matching techniques

Use PowerSlave's pinned Watcom compiler (see [progress](C-RESTORATION-PROGRESS.md))
and defined C for the proven input domain. A matching expression does not
establish a matching routine. Target-specific failed probes belong in
[attempts](C-RESTORATION-ATTEMPTS.md).

## Register contracts and lifetimes

- Use genuine full-register carriers and narrow inside C when `[ax]`/`[di]`
  formals cause stack passing or `RET 4`. Byte/word inputs and outputs must
  model preserved upper bits.
- Check actual callee clobbers and result widths. Register-only `#pragma aux`
  declarations are ABI metadata. Empty identities constrain a use: bind the
  final store/comparison when needed. Conservative clobbers can constrain
  scheduling; false clobbers or results are invalid.
- Scope locals narrowly before introducing identities or spills.

## Width, arithmetic and DATA views

- Initialized little-endian unions provide defined dword/word/byte projections
  and signed low-word reloads. Keep full-width wrap unsigned before signed
  interpretation, clamps, or stores; widening a local may change allocation.
- Explicit promotion controls operand selection: `(short)(val & 0xff)` can
  recover a word load, `AH` clear, and signed promotion. Ordinary signed `/ 32`
  can recover the bias/`SAR` idiom.
- Character views of whole backing objects permit byte offsets. Typed external
  names may share DATA storage, but aliases, strides, and bounds need proof from
  LE virtual extent. Preserve signed raw OMF addends (e.g. `0xfffffffe` = `-2`).
- Preserve volatile/interrupt read order and forward overlapping copies. Full
  `ECX` shifts with excessive counts are undefined C even when x86 bytes match.

## Keeping public BSS variables in order

Try tentative definitions in the default `_BSS` first. WCC386 10.0 GA
uses size classes and the order of first declarations, including externs
in headers. See the [LameDuke calibration](HISTORICAL-PORT-REVIEW.md#lameduke).
Verify the actual OMF sizes, public offsets and internal references with
the project's compiler flags for every affected release.

- [rgb.c](../src/c/rgb.c) and [scriplib.c](../src/c/scriplib.c)
  already have the required order. The [color check](../tools/check_color_link.py)
  verifies all five 32-bit offsets in the 265,232-byte RGB contribution.
- [keyboard.c](../src/c/keyboard.c) declares the private queue before
  including the header that declares the public key array. The public
  array starts at offset zero. The queue follows it.
- [anims.c](../src/c/anims.c) declares two arrays before the Build
  header and three after it. Keep September's stdio header after all five.
  [lighting.c](../src/c/lighting.c) moves the first declaration of
  `nFlowCount` for September's smaller flash pool.
- [items.c](../src/c/items.c) declares `nMagicCount` before the item
  table so it follows the three regeneration counters in memory.

Where the default layout still differs, [vdata.c](../src/c/vdata.c)
illustrates explicit zero initializers inside `#pragma data_seg("_BSS", "BSS")`.
Restore the default with `#pragma data_seg()`. An empty default section
can precede the real contribution in the map. Verify both extents, every
public and the absence of stored bytes or fixups in the linked BSS.
