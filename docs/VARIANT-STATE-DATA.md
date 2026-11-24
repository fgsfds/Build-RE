# Subsystem fields and release-specific text

Reconstructed 2026-11-24 from the pinned DOS executables, their symbolic
consumers, Watcom ownership/symbols and original LE descriptors.
These additions restore 49 / 54 / 935 initialized data bytes for US,
EU and September respectively, with no instruction, padding or BSS credit.

## Named subsystem fields

`subsystem_state.s` emits five independently bounded groups totaling
41 bytes per release. All stored initializers are zero; later startup
values are separate runtime behavior.

| Group | Owner | Named fields | Bytes |
| --- | --- | --- | ---: |
| 0 | file_lib.c | `_SoftwareErrorStarted`, `_SoftwareErrorHandle` | 8 |
| 1 | control.c | Gamepad-present, mouse-enabled, joystick-enabled flags and observed joystick-port byte | 13 |
| 2 | aildebug.c | Module-local `_locked` flag | 4 |
| 3 | ailss.c | Module-local `_entry` and `_locked` flags | 8 |
| 4 | ailxmidi.c | Module-local `_entry` and `_locked` flags | 8 |

The error logger tests the first-open flag and passes the dword file
descriptor to its file operations. Controller code tests the first
three globals through dword operands. It clears EAX and loads the port
selector into AL before selecting joystick button bits. Only that
observed byte is covered; no complete declaration width or alignment
is inferred for the following three bytes.

Each Miles module independently tests and sets its own lock flag.
The SS and XMIDI service routines guard reentry through `_entry`, and
startup locks four bytes at that address. Duplicate symbol names retain
their module identity in separate source instances. The separate
twelve-byte TIMB copy remains outside the XMIDI group.
[Error logger](../src/file_lib.s) · [Controller](../src/control.s) ·
[Audio debug](../src/aildebug.s) · [Sample service](../src/ailss.s) ·
[Sequence service](../src/ailxmidi.s)

## Version-specific ASCIIZ fields

`variant_literals.s` emits only fields proved for the selected release.
The catalog has 37 distinct selectors and 39 original placements.

| Release | Fields | Bytes | Incoming LE records |
| --- | ---: | ---: | ---: |
| US | 2 | 8 | 2 |
| EU | 3 | 13 | 3 |
| September | 34 | 894 | 38 |

The retail fields contain the shutdown newline and movie drive-path
format. EU additionally has the math-error separator passed to `fputs_`.
September has 887 bytes of active diagnostic/configuration/assertion
formats and its seven-byte terminated movie path format. Its drive
format includes a backslash after the colon, unlike the retail format.
Both initializers retain the shared semantic role and distinct selectors.

September's `DebugOut_` reads its first stack argument and forwards the
format and variable arguments to `vfprintf_` or `vsprintf_`. Both retail
versions return immediately. Only the active September consumers earn
new diagnostic text coverage here. Other accepted paths use live
assertion, fatal-error, file-open and formatting consumers. The proof
checks the actual argument location and exact incoming LE records,
first NUL extent and Watcom owner. All 41 cited variant call paths were
independently checked. RET-only calls and ambiguous/partial fields remain
excluded. [September formatter](../src/ruins_early.s) ·
[Retail formatter](../src/ruins.s) · [Movie path](../src/stream.s)

## Generation and verification

`tools/variant_state_data.py` packs named integer/byte state fields and
the catalog's quoted text. It validates exact release availability,
per-field size/hash pins, three independent original concatenation and
packed-origin hashes, and the reviewed semantic metadata hash. A retail
`DebugOut_` use cannot be added as text evidence. Every instance needs
an exact full-span data classification and zero outgoing fixups.

Tests assemble all 54 instances to their original hashes, preserve
version-specific membership, reject altered fields/placement/classification,
and prevent the controller byte prefix from absorbing unproved bytes.
Isolated model generation needs only its Python helper and the text
catalog. It reads no original binary, assembly source or ignored artifact.
Complete executable rebuilds remain reference-assisted.
