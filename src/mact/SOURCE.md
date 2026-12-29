# MACT386 source and layout

[Deer-RE at 7ac62296](https://github.com/fgsfds/Deer-RE/tree/7ac622963753e856c93d38034a12d5ec0905941d/src/mact)
provided the controller, zone allocator, debug output, DOS video and
input code, file routines, token and script parsers and headers. Its
[source notes](https://github.com/fgsfds/Deer-RE/blob/7ac622963753e856c93d38034a12d5ec0905941d/src/mact/README.md)
trace the MACT reconstructions to
[abedegno/duke3d-1.3d](https://github.com/abedegno/duke3d-1.3d/tree/69037cb710a2017f55da983754fc72e225789cc0/src/mact),
the 3D Realms interfaces and Apogee's Rise of the Triad sources.
The original notices and [GPL terms](../audio/COPYING) apply.

[RGB](rgb.c) adapts the color cube and flat weight lookups from
[PowerSlave-RE](https://github.com/fgsfds/PowerSlave-RE/blob/ffed50444ac77cbcbb88ef62664d64a9cb4294ef/src/c/rgb.c).
Its RGBI triples derive from Apogee's Rise of the Triad `rott/rt_util.c`
at revision `9906a9da85a19ec1486fce72fe1a6bc9483b4804`, copyright
1994–1995 Apogee Software, Ltd. (GPL-2.0-or-later).
EPB calls the shared [video](vidmsdos.c) palette reader and multiplies
squared channel differences by 213, 715 and 72 respectively. Each
product is divided by 1000 before summing.

## Adapting the library

EPB uses Watcom 10.5, local CRT declarations and the shared
[register types](../runtime/dosregs.h). The loader compares whole CODE
sections and ordered relocations with the pinned MACT objects. The
storage checks compare literal data, BSS extents and symbol offsets.
Several modules retain NUL suffixes in string literals. These preserve
the measured space between strings in CONST. The text APIs stop at the
first NUL. The original source spelling is unknown.

* Keep the private RGB weights before the public header. The compiler
  then places them after the cube and EGA indices in BSS. Negative
  blue differences can read the end of the cube or the EGA indices.
  Taking absolute values here would change palette selection.
* The [DOS stopwatch](tlibdos.c) inlines the same hundredths-to-milliseconds
  conversion in both entry points. It reports a signed difference even
  when the DOS clock wraps to midnight.
* The controller follows the [LameDuke investigation of declaration order](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/BSS_LAYOUT.md).
  Moving nine prototypes below the globals recovers the axis arrays.
  Including `mouse.h` before `control.h` restores the remaining three
  offsets. This was measured on 10.5 independently of the 9.5b rules.
  [mactmath.h](mactmath.h) keeps only the used assembly body from
  `watcom.h`. Its three signed shift products account for 15 inline bytes.
* The allocator uses the original two sentinel lists and a 24-byte
  block header. The application must supply valid zone indices, sizes
  and owners. The preserved `Z_Realloc` copies a full block size from
  the payload and can observe an updated owner. Neither release has
  a direct call or an LE target into this entry. Avoid using it as
  a general allocator.
* The debug output table holds four callbacks into the same CODE
  section. The original DATA remains in place. Verification checks
  each symbolic callback before accepting the compiled CODE.
  All eight direct calls to `DBG_DbgString` in each release come
  from the zone diagnostics. Their fixed formats produce nonempty
  messages shorter than 400 bytes. The original formatter checks
  length after writing and assumes a nonempty result.
* [DOS video](vidmsdos.c) uses port intrinsics. An ordinary assignment
  clears the extended key flag in the ISR. The two VGA copies and one
  word fill retain CLD and REP string instructions, 34 inline bytes
  in all. The final BIOS buffer update follows restoration of vector 9.
* [File I/O](file_lib.c) uses the historical low-handle name table and
  32,767-byte chunks. Supply nonempty paths, an existing dot for
  SetExtension, writable path capacity and valid DOS handles. The
  environment-path routine tests the terminator, so it can append a
  second backslash.
* The existing [utilities](../game/mactutil.c) keep four delimiter bytes at the front of
  CODE as data. Unsigned arithmetic preserves hexadecimal accumulation
  and byte swapping. The sorter stores a biased flat address as an
  integer and forms pointers only at real elements. Reload the address
  after callbacks to preserve the order of global reads.
* [Tokens](tokenlib.c) and [scripts](scriplib.c) retain the original
  20-slot handles, fixed buffers and line ordering. Use newline-terminated
  records shorter than 127 bytes, valid numbers, closed quotes and named
  sections before entries. The raw reader copies the newline. The writer's
  quoted values, formatted lines and comments must fit 80, 160 and 200
  bytes respectively, including the terminator. The original unchecked
  scans and formatting remain unsuitable for untrusted files.
