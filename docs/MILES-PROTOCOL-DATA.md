# Miles identifiers, configuration paths and error fields

Twenty-five consumer-proved fields add 619 data bytes per release: four
four-byte IFF identifiers (16 bytes), two terminated INI filenames (16),
seventeen NUL-inclusive error copies (485), and two distinct format copies (102).
They occupy 240 previously unrestored bytes of ailss.c and 379 of ailxmidi.c.
All original executable fingerprints, Watcom ownership bounds and existing
registrations were checked before deriving the independent span pins.

## Boundaries established by the consumers

`_XMI_find_sequence` compares CAT-space and XMID using `strncmp_` with width
four. Sequence initialization compares RBRN and EVNT the same way. The receiver
checks the count before reading each byte. These fields contain exactly four
proved identifier bytes; their following bytes remain excluded. The already
restored FORM, TIMB identifier and twelve-byte TIMB request template are separate.

The DIG.INI and MDI.INI callers push the filename and then a local result
structure. `_AIL_read_INI` receives the structure as its first stack argument
and forwards the second argument through `_AIL_API_read_INI` to `fopen_`.
The saved registers and local frame identify that filename load unambiguously.
Each path is seven characters plus its NUL terminator.

Seventeen original MOVS sequences copy text to the bound `_AIL_error` buffer.
Their ESI source operands, EDI destination operands, immediate repeat counts,
and final dword/word/byte transfers prove exact lengths including the first NUL.
The two invalid-sequence uses share one physical field. Equal messages in
different modules retain their independent original storage.

Sequence initialization and install-timbre retain two separate 51-byte copies
of the same error format. Both callers push patch, bank, format and destination,
call `sprintf_`, then remove sixteen argument bytes. The patch is zero-extended
from the low byte. The bank is extracted by signed-word extension and SAR 8;
the original `%u` conversion interprets that argument as unsigned. Those caller
instructions are unchanged. The formatter consumes the NUL-terminated format.

There are 27 incoming kind-7 records per release, including the shared-field
aliases, and no stored outgoing fixups. Sixty-four remaining Miles bytes per
release have no proved field boundaries and receive no credit. The audit also
found no additional initialized event-length table, request template or PCM
conversion table in these holes: event lengths use code branches, the known
TIMB template is already restored, and amplitude tables are built at runtime.

## Source and provenance

The symbolic source emits each field with its role-appropriate `.ascii` or
`.asciz` directive. Its pure model uses named text and format facts, checks the
independent content and ordered-origin pins, and needs no original executable,
catalog or source file. The guard requires the exact selector, full field
extent, bindings, typed classification and absence of outgoing fixups.
Tests assemble all 75 Miles placements, verify tag widths, terminators and
separate format copies, and reject changed fields or classifications.

John Miles's 1991–1992 MIDIFORM.C corroborates the IFF four-character identifier
format. Its original Miles Design copyright and fingerprint are retained in
the earlier [TIMB provenance](TIMBRE-ACTOR-DEFAULTS.md). That attribution applies
to the format reference; this packet reconstructs DOS operand-proved fields
and includes no published function implementation.
[IFF writer reference](https://github.com/mattseabrook/XMI2MID/blob/main/Reference/AIL2/MIDIFORM.C#L334-L353).

The original concatenated 619-byte SHA-256 is
`3ecf07e6992f6f73d9d5f3321318142bc66cf2fc86c4b9e63709314637d43190`.
Independent hashes of the 25 origins packed as little-endian dwords are:

| Release | Ordered-origin SHA-256 |
| --- | --- |
| US | `474e20e1bb9d267b7853398384dacb7fb3e5dd7d8338d4aae9cf82de8a16e0f1` |
| EU | `a85fa741af3b7882d560f01a37a83cb5acb87694628840de16b4c167f73b44bb` |
| September | `8de88557f07b4e664bcf88f3fb93b3e9bd69e0fa6dfe573cf53811d179780a41` |
