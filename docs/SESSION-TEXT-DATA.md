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

## Models and verification

`tools/session_text_data.py` constructs typed words/bytes and complete ASCII
strings without originals, assembly files or ignored catalogs. Group body and
ordered-origin hashes pin each release. Guards enforce exact source, bindings,
release membership, selector, physical mapping and whole-span classification,
with no outgoing fixups. Tests assemble all nineteen original spans, reject
changed extents and classifications, preserve EU/September-only membership,
and run the models in isolation. Complete executable reconstruction still
depends on the separately reported reference gaps.
