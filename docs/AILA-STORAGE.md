# Timer storage and file/cinema declarations

Reconstructed 2026-11-24 from the pinned DOS executables' consumers,
Watcom symbols and LE relocation records. These declarations do not copy
instruction bytes or use an original executable during source generation.

## AILA fields

`src/aila_runtime_data.s` contributes six disjoint groups totaling 934
bytes per release relative to `_locked` (US `0xbf84`, EU `0xbdcc`,
September `0xc170`). `tools/inputs/aila-data.json` names every field,
width, count and zero initializer; `tools/aila_data.py` validates them.

| Relative interval | Declaration |
| --- | --- |
| 36..96 | Fifteen null callback pointers |
| 100..356 | Four sixteen-dword timer status, elapsed, period and pending banks |
| 356..416 | Fifteen callback user values |
| 420..460 | Saved vectors, selectors, PIT state and interrupt/API depth fields |
| 460..972 | 512-byte USE16 thunk stack |
| 3020..3022 | Saved timer stack selector |
| 3024..3028 | Saved timer stack pointer |

The callback/user loops have exclusive byte-offset bound `0x3c`.
The four timer banks have sixteen entries, including the BIOS timer.
[Dispatch and bounds](../src/aila.s#L49) ·
[Initialization](../src/aila.s#L221) · [Registration](../src/aila.s#L777)

For the USE16 stack, code rounds logical base S down to P=S&~15,
then sets initial ESP to S-P+512. Its linear top is S+512, proving
the capacity even for the unaligned EU and September bases.
[Descriptor setup](../src/aila.s#L486) · [Stack switch](../src/aila.s#L388)

Offsets 96..100, 416..420, 972..3020 and 3022..3024 remain excluded:
2,058 bytes per release. The USE32 stack's lower bound is unproved.
No outgoing relocations exist in the selected fields. The enclosing
contribution has 78 incoming records, including an AILSSA lock endpoint;
that endpoint establishes no additional callback element.

## Filename storage and palette pointers

`_GTL_prefix` is a 128-character buffer initialized to `SAMPLE` and a
terminator, followed by the remaining zero-initialized characters.
Both XMIDI lock calls specify 128 bytes; the next Watcom global `_entry`
independently bounds its extent. The range helper includes its endpoint,
so that endpoint alone is not used to enlarge the buffer.
[Lock](../src/ailxmidi.s#L19) · [Setter](../src/ailxmidi.s#L2955) ·
[Unlock](../src/ailxmidi.s#L4532)

`_FileNames` contains twenty null filename pointers (80 bytes). The open
path checks handles against twenty and indexes dwords; the close path
frees and clears them. `_SoftwareErrorStarted` independently follows
at +80. [Open](../src/file_lib.s#L42) · [Close](../src/file_lib.s#L164)

`_cinpalfname` contains sixteen named palette string pointers (64 bytes).
The consumer bounds a zero-based index at sixteen, and `_nBeforeScene`
follows at +64. All sixteen ASCIIZ targets already have source coverage.
The original pointer descriptors are kind 7, flags 0, Object 3, page 10.
The incoming displacement reference to `_cinpalfname+62` is preserved.
[Palette loading](../src/paul.s#L2542) · [Before-scene lookup](../src/paul.s#L3035)

| Release | GTL prefix | File pointers | Cinema pointers |
| --- | ---: | ---: | ---: |
| US | 0xbeec | 0xbbf0 | 0xad1f |
| EU | 0xbd34 | 0xba38 | 0xab6f |
| September | 0xc0d8 | 0xbddc | 0xaf1f |

The typed catalogs `gtl-prefix.json` and `file-cinema.json` pin placement
and original hashes. The model reconstructs strings, null pointers and
symbolic targets; source tests assemble every span and reject altered
fields, missing classifications and changed relocation operands. Isolated
model checks require neither originals nor ignored research artifacts.
The total contribution is 1,206 data bytes per release, with no instruction,
alignment or BSS credit. Full rebuild verification is still reference-assisted.
