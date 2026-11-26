# File retention with an unknown delimiter allocation

`file_record_retention.py` derives nine bytes per release, including eight
nonzero bytes, from earlier complete file-utility literals. It shares the
[partial-buffer engine](XMIDI-RECORD-RETENTION.md) and treats the entire path
delimiter allocation as unknown. No delimiter suffix or replacement value is
inferred. All nine bytes receive generated-data credit only.

## Changed assumption, not a fitted byte

The earlier whole-string model had one counterexample at relative330, predicting
a space where the original has zero. Related historical RT_UTIL.C declares a
quoted backslash string and supplies no extra NUL. That whole-string candidate
remains rejected; no extra terminator is appended to make it match.

The new partial model omits the entire independently bounded `[328,332)` slot,
including its two already-restored prefix bytes. The original consumer is the
inline GetPathFromEnvironment delimiter copy. The next established field starts
at332. Its allocation's unused contents and producer extent are unproved.
Every position in that four-byte slot becomes unknown, regardless of whether
the compiler initialized or skipped it. Tests change both known prefix bytes
arbitrarily and require identical model output.

The slot's end plus the maximum normal16-byte request fits inside the current
187-byte record. Thus any normal primitive writes or skipped positions in that
bounded slot cannot force a capacity flush. The next complete literal extends
the used range past the whole slot before a flush, so its uncertain initialized
extent cannot affect the computed record boundary. No discarded slot byte is
ever used as retained-value provenance.

## Producer stream and output

Eleven complete ASCIIZ fields provide 411 semantic producer bytes from existing
plain-text, file-input and remaining-literal declarations. With the unknown
delimiter slot, the fixed29/40-byte chunk and16-byte reservation rule computes
`[0,187)`, `[187,361)` and `[361,430)` records. It starts the payload unknown
and permits only complete literal writes to establish a value.

All nine resulting predictions match all three fully pinned originals. The
zero-valued prediction comes from a prior literal's explicit terminator, not
an assumption that a matching hole is padding. The six initial literal-gap
positions, two unproved delimiter suffix bytes and two terminal contribution
bytes remain excluded. The delimiter prefix already restored elsewhere
receives no new credit.

This bounded normal-CONST model assumes no intervening unrelated buffer
writes and does not recover the original target OMF or exact compiler identity.
It is distinct from filtering the earlier model's predictions by whether they
matched: its whole uncertain allocation is discarded before generation and
every remaining determined output must pass comparison.

The four groups per release have independent original SHA-256 pins and no
intersecting LE operand or incoming LE target. Guards check exact source,
object, variant, group, bindings, origin, extent, body, classification, absence
of fixups and physical-page context. Generation needs only seven Python modules
and two semantic catalogs, with no SDK, executable, ignored packet or raw tail
table. Tests include original assembly pins, invalid contexts, arbitrary
delimiter contents, unsafe-capacity rejection and isolated generation.
