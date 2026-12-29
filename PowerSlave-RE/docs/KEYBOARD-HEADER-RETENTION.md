# Identified keyboard header residue

The constructor restores 134 data bytes per release by generating named
alphabetic scan-code declarations and propagating them through the existing
keyboard record schedule. It reads no original executable, archived object,
compiler, SDK header or ignored research report. This is a reconstruction of
identified historical source-text residue. The exact compiler heap-allocation
history that put that text in the record buffer remains unproved.

The earlier literal-only model leaves 134 explicitly stored CONST positions
unknown. The established four-record schedule maps these to seventy positions
in the initial 187-byte payload; forty positions have repeated observations.
All observations agree internally and across all three releases. These observed
values are analysis constraints, never a generator input or checked-in seed.

A fixed contiguous-window comparison against two independently preserved
keyboard headers, in raw and LF forms, finds one exact seventy-position match:
the named `sc_A` through `sc_Z` declaration group in the MACT header. The source
position, 2109, is an analysis result, not a generator parameter. No allocation
overhead, reverse-order or alignment search selects individual output values.

The independently archived `KEYBOARD.H` is 5,686 bytes, SHA-256
`4671761e21c01de1d74066f1823d400d9f4f5646184e1dd7b5c63f792b3fd13d`,
from the STUP1122 archive identified in [keyboard provenance](KEYBOARD-RECORD-RETENTION.md).
Its alphabetic group has 26 records of 31 bytes each. Each record contains
`#define`, two spaces, the named `sc_` letter left-aligned in sixteen columns,
the hexadecimal scan code with two lowercase digits, and CRLF. The complete
806-byte source block has SHA-256
`55c9765e1f6806d2189bc559cad36867e76d6eebee554cc6ac04eb2b8b3fe170`.
This validates the complete format, including more than six hundred bytes
beyond the initial payload window and its observed constraints.

The production constructor parses the scan codes from the already tracked,
pinned [public keyboard header](../tools/inputs/apogee-keyboard/duke_keyboard.h),
preserving its existing attribution. It renders all 26 named records using
that independently identified format. The first 187 bytes are six complete
declarations, A through F, followed by the next declaration's `#` character.
The known literal writes then overwrite their established record positions.
Only positions whose provenance still names a header macro and column are
emitted. All 37 earlier literal-derived bytes remain unchanged.

The result occupies 77 groups per release. Every group has an original SHA-256
pin, exact origin and extent, strict bindings, and no intersecting outgoing LE
operand or incoming LE target. Generation uses no tail array, executable slice,
numeric source-window offset, or build-time search. Tests independently check
the complete macro block, all original group hashes, invalid contexts and
generation with only the required Python files, two semantic catalogs and the
public header present.

The pinned compiler allocates uncleared record memory, so source-buffer reuse
is possible. That fact does not prove the specific transfer. The separately
archived keyboard object has a different consistent initial state; its 129
differences from the target remain expected. This constructor describes the
identified target-library source residue, not a universal compiler seed or a
claim that the archived object's tails match. Coverage is data credit only.
Independent whole-executable matching remains incomplete.

The subsequent [compiler buffer analysis](COMPILER-BUFFER-MODEL.md) identifies
a separate source-input buffer on the same raw heap. A short final header read
can preserve this entire alphabetic group. It also distinguishes the 256-byte
backing allocation from the 192-byte output limit. The precise transfer into
the target record remains unproved; this adds no further coverage.
