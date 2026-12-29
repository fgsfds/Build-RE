# Session fields and release-specific diagnostics

Three sources restore 13 / 42 / 182 initialized data bytes for US / EU /
September. The original full-file pins, field boundaries, stored hashes,
consuming instructions and all LE descriptors were independently checked.
No instruction or BSS credit is added.

## Session state

`anonymous_session_fields.s` emits four disjoint groups totaling thirteen
bytes per release. Descriptive labels identify fields whose original exact
addresses are represented by addends to neighboring Watcom symbols.

| Group | Stored fields | Bytes |
| --- | --- | ---: |
| 0 | Frame-statistics tick word, initially zero | 2 |
| 1 | Head-sector dim countdown, tile-variant countdown, tile bias and frame countdown, initially 0 / 0 / 0 / 10 | 8 |
| 2 | CD playback reentry word, initially zero | 2 |
| 3 | UART modem-status cache byte, initially zero | 1 |

The timer increments the complete word, sign-extends it, latches the FPS
statistic at 120 ticks and resets the count. The pinned PCExhumed `scan_char`
declaration corroborates the role; its [full notice](ANONYMOUS-SESSION-NOTICE.txt)
is preserved. The four head-animation words have distinct decrement, reset,
variant and timing paths. The CD word brackets playback while a volume-update
callback can reenter it. The UART code reads AL from port base+6 and compares
and stores exactly that byte. Retail and September use different neighboring
symbol aliases, preserving the same field roles and widths. There are nineteen
incoming LE records per release and no outgoing fixups. Adjacent gaps remain
excluded. See [session consumers](../src/ruins.s),
[CD consumers](../src/cdaudio.legacy.asm) and [UART consumers](../src/serial.s).

## EU CD diagnostic

`eu_cd_driver_text.s` emits the 29-byte, NUL-terminated MSCDEX failure message
only for EU. `initcdaudio_` calls `check_mscdex_` and, on failure, pushes the
message as the first and sole stack argument to `printf_`, removes four argument
bytes and exits. The formatter reads through
the first NUL. One original incoming kind-7, flags-0 descriptor targets the
field; it contains no outgoing fixup.

The old aggregate CD-byte count combined separate contributions. All three
releases have the same 32-byte active DATA layout and 496 virtual BSS bytes.
EU's additional 32 CONST bytes comprise this diagnostic and three unproved
trailing bytes. Those trailing bytes remain excluded; no duplicate DATA block
or alignment credit is inferred.

## September input formats

`september_input_constants.s` emits three complete formats totaling 169 bytes:

| Field | Consumer | Bytes |
| --- | --- | ---: |
| Lost network communication | `StatusMessage_` | 41 |
| Mismatched move numbers | `bail2dos_` | 71 |
| Stale acknowledgement | `DebugOut_` | 57 |

The original caller sequences push the duration/format/player, fatal
format/node/move numbers, or debug format/node/move arguments in the receiver's
actual stack order. Their cleanup sizes are 12, 16 and 12 bytes. The receiving
formatters establish each first NUL. All three incoming LE records match;
there are no outgoing fixups. See [September input](../src/input_early.asm).

Five other input call sites load text addresses into EAX for `MonoOut_`.
Its original implementation reads the first stack argument at ESP+0x120
after its frame setup and never forwards the initial EAX. Those 157 bytes
remain unproved by these calls. Two CONST tail bytes and six unused global
bytes also remain excluded. No string credit is inferred from appearance.

## Serpent-camera title

`status_camera_title.s` adds the complete 22-byte ASCIIZ title
`S E R P E N T   C A M` in all three releases. Its Object 3 origins are
0x3a84 / 0x3898 / 0x3cb0. Each has one incoming kind-7, flags-0 LE operand
and no outgoing fixups. The common original field hash is
`3b4575314df65f0b5cb64a17775fc7943b631aaa7ceaf392ea0bb6e53385da46`.

The original DrawStatus_ checks `_nSnakeCam` and enters the camera path for
a nonnegative value. It pushes color 255, loads the title address into EBX,
preserves EBX across the join and calls the debug-named printext_. The renderer
saves EBX, starts its character index at zero and reads one byte at a time
until the first NUL. Its separate color stack argument is removed by RET 4.
This original consumer path establishes the whole text field. No published
source declaration is incorporated. The two following zero bytes in each
status.c CONST contribution remain excluded; their declaration is unproved.

## Player status and deity mode

`player_status_literals.s` adds four complete September expiry notices and
the two deity-mode strings in all releases. Retail expiry notices are already
registered uppercase fields and receive no new credit here.

| Selector | Complete field | Bytes | New releases |
| ---: | --- | ---: | --- |
| 0 | Weapon power is about to expire | 32 | September |
| 1 | Invisibility is about to expire | 32 | September |
| 2 | Invincibility is about to expire | 33 | September |
| 3 | Mask is about to expire | 24 | September |
| 4 | OFF | 4 | All three |
| 5 | ON | 3 | All three |

Every size includes its first NUL. The September notice origins are 0x444,
0x464, 0x484 and 0x51f. The OFF/ON origins are 0x4fe/0x502 in US retail,
0x506/0x50a in EU retail, and 0x4a5/0x4a9 in September. Each new field has
one original kind-7, flags-0 incoming LE operand and no outgoing fixups.
The batch adds 2 / 2 / 6 spans and 7 / 7 / 128 bytes.

The original expiry paths load the notice address into EAX and call
PlayAlert_. It preserves EDX, pushes the format and duration 300, calls
StatusMessage_ and removes eight argument bytes. StatusMessage_ distinguishes
duration, format and variadic cursor at ESP+0x10, +0x14 and +0x18 after its
frame setup, and forwards the format to vsprintf_. The formatter reads through
the first NUL. These four notices have no conversion specifiers.

The invincibility toggle selects OFF when clearing its negative timer and ON
when setting it to 0xffff. US and September carry the pointer in EAX, while
EU carries it in EDX. All three push the player number, chosen string,
registered `Deity mode %s for player %d` format and destination, then call
sprintf_. Its `%s` path treats the argument as a near byte-string pointer and
scans to the first NUL with default unlimited precision. The fields derive
from these original consumers and Watcom ownership, without incorporating a
published source declaration. September byte 0x537 remains excluded because
its declaration is unproved.

## Slip mode and September diagnostics

`ruins_toggle_text.s` adds complete ON and OFF fields, totaling seven bytes
per release. Their Object 3 origins are 0x4/0x7 in both retail releases and
0x10/0x13 in September. DoPassword_ writes `_bSlipMode`, tests AX and selects
the corresponding pointer. It pushes the pointer, existing `Slip mode %s`
format and duration 300, calls StatusMessage_ and removes 12 bytes. The live
formatter's near-byte `%s` path establishes each first NUL. The paired original
initializer hash is
`f85b710d7bf91269ec6437f4193af96f665fa59ddd4a70214597e9606809ddb8`.
The separately placed player ON/OFF declarations corroborate these values.

Four additional September-only fields add 133 bytes:

| Source | Object 3 origin | Bytes | Field |
| --- | ---: | ---: | --- |
| september_net_prompt.s | 0x34d2 | 22 | Waiting for player... |
| september_serial_completion.s | 0x3ba1 | 30 | UpdateSerialInputs() done... plus newline |
| september_serial_contact_copy.s | 0x391a | 43 | Second placement of the existing serial-contact format |
| september_switch_message.s | 0x6d7 | 38 | You do not have the key for this door |

Each size includes the first NUL. Every new field has one original kind-7,
flags-0 incoming LE operand and no outgoing fixups or interior targets.

DoTimeoutQuery_ pushes the network prompt as Query_'s third stack argument,
the first of its two line pointers. Query_ passes that pointer to `_strupr_`
and MyGetStringWidth_, whose original loops establish the first-NUL extent.
The retail paths instead format a countdown line in a stack buffer. The
other 42 September net CONST bytes and ten DATA bytes remain excluded.

The serial completion path pushes its diagnostic, stores the incremented
`_nNetMoves` value and calls the live DebugOut_. Its formatter consumes the
stack format through its NUL. The retail completion paths instead update
`_nNetMoveFrames`. The following September byte at 0x3bbf stays excluded.

The serial contact copy is a second assembly placement of the already
verified `variant_literals.s` field-15 initializer,
`InitSerial(): Contact made, I'm player %d` plus newline and NUL.
The first copy occupies 0x38ef..0x391a and the second 0x391a..0x3945; the next
registered field starts at 0x3945. Both have original hash
`802ecfdcaa94061ddb000a14f37bc2a08af31e3a162f8780248c115a57b1f064`.
Their separate LE references and exact consecutive boundaries establish two
placements of the same complete initializer. The first copy reaches the live
DebugOut_ formatter. The second is loaded in EAX before MonoOut_; that call
does not prove format consumption, and its known ABI mismatch remains.
The new source declares the known text again and reads no original payload.

The sector-switch missing-key path pushes the September message and duration
300 for StatusMessage_ after playing its sound. Its original formatter scans
to NUL. Retail uppercase counterparts are already registered. Three trailing
September CONST bytes and one byte after each retail counterpart stay excluded.

## Torch text and CD marker

`torch_cd_text.s` adds eight literal placements: eight bytes in each retail
release and 33 in September. Selectors 1 and 2 are the retail LIT and OUT
suffixes; September uses selector 0 for `Torch is `, 3 and 4 for lit and out,
and 5 for `X:pwrslave.lid`. Every declaration includes its first NUL and has
one original incoming LE operand with no interior target or outgoing fixup.

SetTorch_ copies exactly ten prefix bytes with two MOVSD and one MOVSW.
It selects the suffix from `_bTorch`, locates the stack prefix's NUL and
appends characters through an explicit byte-and-NUL loop. It pushes the
finished buffer and duration 150 for StatusMessage_. The existing uppercase
retail prefix receives no new coverage. The torch suffix origins are
0x3ee/0x3f2 in US, 0x3f6/0x3fa in EU, and 0x3b2/0x3b6 in September;
the September prefix starts at 0x3a8. Two following bytes per release remain
excluded.

September checkcdrom_ copies the complete 15-byte marker initializer at
0x360c with three MOVSD, one MOVSW and one MOVSB, then patches the drive
letter in the stack copy. It passes that filename in EAX and the already
registered `rb` mode in EDX to fopen_, whose wrapper forwards both registers
to _fsopen_. Retail instead copies the already registered eleven-byte
`X:demo.vcr` initializer. The two September bytes following the mode remain
excluded. These declarations derive from the original fixed copies and
consumers; their source-only model reads no executable or saved payload.

## Miles debug text and IRQ key

`miles_debug_text.s` adds three fields totaling eleven bytes per release:

| Selector | Field | Bytes | US origin | EU origin | September origin |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | Indentation marker and NUL | 2 | 0x4c55 | 0x4a69 | 0x4e81 |
| 1 | Reported version 3.02 | 5 | 0x4cc4 | 0x4ad8 | 0x4ef0 |
| 2 | IRQ configuration key | 4 | 0x5f6a | 0x5d7e | 0x6196 |

The indentation format consists of the named byte constant
`AIL_TRACE_INDENT_MARKER = 0xfa` and a terminating NUL. All sixty original
references per release push it as fprintf_'s format, then push the original
FILE pointer. The verified first loop counts up to `_indent`. The marker is
an observed library output byte; its source does not assume a Unicode encoding.
The formatter reads that literal byte and then the NUL.

The original version call pushes 3.02 as the sole `%s` argument of an already
registered banner format. The near-byte string formatter establishes its
first-NUL extent. September's single push operand straddles an LE page boundary;
both original relocation records remain intact.

The INI reader passes the IRQ pointer in EDX, the input token in EAX and count
four in EBX to the live strnicmp_ variant. Its original byte loop folds case,
stops on NUL and advances within that count. All nine fields have original
incoming references, no interior targets and no outgoing operands. Unrelated
storage and tail bytes remain excluded.

`miles_debug_data.py` separately models the named byte and the two ASCII fields.
It preserves their original body and origin pins and strict complete-field
classification. This keeps the general ASCII text model unchanged. Tests
assemble all nine fields, reject changed bytes, selectors, boolean bindings,
extents and fixups, and run the model without originals, catalogs or sources.

## Filename extensions

`filename_extensions.s` restores the complete `.map`, `.xmi`, and `.voc`
suffixes, each five bytes including its NUL. Their object-3 origins are
0x296 / 0x29b / 0x10f0 in US, 0x29e / 0x2a3 / 0x10f8 in EU, and
0x25a / 0x25f / 0x1037 in September.

The original LoadLevel_ code appends the first two suffixes to its stack
buffer; LoadSound_ appends the third. Each pointer has one original LE
reference at its start. The original inline byte-copy loop tests each copied
byte for NUL and branches back after advancing both pointers, establishing
the complete five-byte extent. No interior targets or outgoing operands
intersect these fields. Neighboring storage remains excluded.

The source-only ASCII model pins both the field bodies and ordered origins.
Its existing assembly, mutation and isolated-generation checks now cover
these nine additional fields.

## Bounded command prefixes and the EU pause label

`command_literals.s` restores three prefixes per release: `null` (four bytes),
`ATDT` (four bytes), and `AT` (two bytes). Original callers set EBX to those
counts, EDX to the initializer and EAX to the input before calling strncmp_.
Its original loop checks the count before loading bytes, compares EAX/EDX
characters, then advances both pointers and decrements the count. The three
prefix declarations use `.ascii`; their following NUL bytes remain excluded.

The same source separately declares the EU-only `PAUSED` label as seven bytes
including NUL. The original pause path sets EDI to its stack buffer and copies
one dword, one word and one byte from object-3 offset 0x34. That explicit
seven-byte copy establishes the complete initializer independently of rendering.

Each of these ten fields has one original LE reference at its start, no
interior target and no outgoing operand. `command_literal_data.py` models
their differing termination rules, original bodies and release-specific origins
without binary input. Assembly and isolated-generation checks cover all ten
fields; classification checks reject appended NULs, tails, changed origins,
boolean selectors and bindings, incorrect release bindings and fixups.

## Retained mono opening banner

`mono_open_banner.s` emits the 25-byte initializer `Mono screen on the air!`
followed by newline and NUL. It occurs at object-3 offsets 0x17f4 / 0x17fc /
0x1868 in the three targets. Each retained copy lies in the original `mono.c`
contribution and matches the complete initializer in the 0.90 beta. Its three
following zero bytes remain excluded.

The beta original is pinned by size 774,614, CRC32 934A9E23 and SHA-256
bf0bdf29cf45c7c7f03342470c29c6a0a878e30edecacda8723cbc372b9d18da.
Its `MonoOpen_` loads the banner at object-2 offset 0x12b4, pushes the pointer,
calls `MonoOut_` and removes four argument bytes. The receiver saves six dword
registers and sets EBP, so its format load from `[ebp+0x1c]` reads that exact
incoming stack argument. It passes the format in EDX to vsprintf_, which
forwards the cursor to __prtf_. The original literal loop reads each byte,
advances the cursor and stops on NUL; this banner contains no conversion.
Its checked output callback preserves the format cursor.

That earlier valid consumer establishes the complete initializer, including
newline and first NUL. The later copies have no incoming references or outgoing
operands and are restored as retained data. Their code and calling conventions
retain the historical behavior. The other excluded MonoOut formats still need
their own evidence; this banner does not repair or validate those calls.

The independent ASCII model pins all three bodies and origins. Existing tests
now assemble 59 session/text spans and reject extra tails, altered fields,
incorrect releases and fixups, including the retained banner copies.

## Models and verification

`tools/session_text_data.py` constructs typed words/bytes and complete ASCII
strings without originals, assembly files or ignored catalogs. Group body and
ordered-origin hashes pin each release. Guards enforce exact source, bindings,
release membership, selector, physical mapping and whole-span classification,
with no outgoing fixups. Tests assemble all 59 session/text spans, reject
changed extents and classifications, preserve EU/September-only membership,
and run the models in isolation. Complete executable reconstruction still
depends on the separately reported reference gaps. The Miles tests separately
cover the nine fields described above.
