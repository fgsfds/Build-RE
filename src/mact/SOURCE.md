# MACT386 source and layout

[Deer-RE at 7ac62296](https://github.com/fgsfds/Deer-RE/tree/7ac622963753e856c93d38034a12d5ec0905941d/src/mact)
provided the controller, zone allocator, debug output and headers. Its
[source notes](https://github.com/fgsfds/Deer-RE/blob/7ac622963753e856c93d38034a12d5ec0905941d/src/mact/README.md)
trace the MACT reconstructions to
[abedegno/duke3d-1.3d](https://github.com/abedegno/duke3d-1.3d/tree/69037cb710a2017f55da983754fc72e225789cc0/src/mact),
the 3D Realms interfaces and Apogee's Rise of the Triad sources.
The original notices and [GPL terms](../audio/COPYING) apply.

## Adapting the library

EPB uses Watcom 10.5, local CRT declarations and the shared
[register types](../runtime/dosregs.h). The loader compares whole CODE
sections and ordered relocations with the pinned MACT objects. The
storage checks compare literal data, BSS extents and symbol offsets.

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
