# Utility segment metadata retention

The byte between the complete `"\n\0"` utility literal and the following
padding byte is a retained null-overlay LNAMES index. This restores one data
byte per release. It receives no instruction credit.

The Watcom backend constructs a SEGDEF in the segment's own data buffer:
one attribute byte, a four-byte size, compact segment-name and class-name
indices, then null-overlay index one. After output it resets the used length
without clearing the buffer. The first normal data record writes a compact
segment index and a four-byte offset over physical bytes zero through four.
The newline literal writes bytes five and six. Physical byte seven therefore
retains the overlay index, at logical CONST offset two.

This sequence is explicit in the original Open Watcom
[i86obj.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/cg/intel/c/i86obj.c):
`DoASegDef`, `OutIdx` and `OutLEDataStart`. The file's Git blob is
`c24f0b78d26b2abbb85b82c74d162ad2c664e41b`. The archived Watcom 10.0 GA
compiler independently implements the same constructor and index writer;
see [the pinned compiler constraints](COMPILER-BUFFER-MODEL.md).
Its checksum reader does not modify the input. Its output path copies the
record to separate output storage, leaving the segment backing intact.

The independently archived MACT utility object has five normal segments.
Its CONST SEGDEF uses compact name index eight, DATA class index three and
null-overlay index one. Its CONST prefix is the newline, NUL, overlay index
one, a different unknown byte, then `Bad hex number: %s`. All three target
utility contributions likewise begin with the complete newline literal and
place the next complete literal at offset four. Their debug contributions
retain the ordinary code, CONST, four-byte DATA and 28-byte BSS layout.

This is a narrow transfer of the ordinary compact segment-constructor layout,
supported by the compiler implementation, independently archived object and
target contribution boundaries. It does not establish the exact compiler or
full allocation history that produced each target. The adjacent unknown byte
is excluded: the compact index writer stores only one byte, and cannot explain
the target's following value. Other initial utility buffer contents and the
terminal contribution padding remain unregistered.

The assembly expresses the named null-overlay index directly. Its verifier
derives placement from the existing complete literal declarations and checks
the full one-byte extent, release, object, bindings and absence of relocations.
Neither assembly nor verification reads a compiler, archive, executable or
research packet. Original references are used only by the separate acceptance
checks.
