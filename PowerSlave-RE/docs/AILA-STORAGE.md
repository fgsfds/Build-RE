# Timer storage and file/cinema declarations

Reconstructed 2026-11-24 from the pinned DOS executables' consumers,
Watcom symbols and LE relocation records. These declarations do not copy
instruction bytes or use an original executable during source generation.

## AILA fields

`src/aila_runtime_data.s` contributes ten disjoint groups totaling 2,992
bytes per release relative to `_locked` (US `0xbf84`, EU `0xbdcc`,
September `0xc170`). `tools/inputs/aila-data.json` names every field,
width, count and zero initializer; `tools/aila_data.py` validates them.

| Relative interval | Declaration |
| --- | --- |
| 36..96 | Fifteen null callback pointers |
| 96..100 | Reserved sixteenth callback slot |
| 100..356 | Four sixteen-dword timer status, elapsed, period and pending banks |
| 356..416 | Fifteen callback user values |
| 416..420 | Reserved sixteenth callback user value |
| 420..460 | Saved vectors, selectors, PIT state and interrupt/API depth fields |
| 460..972 | 512-byte USE16 thunk stack |
| 972..3020 | Private uninitialized reserve below the timer stack top |
| 3020..3022 | Saved timer stack selector |
| 3022..3024 | Omitted alignment storage |
| 3024..3028 | Saved timer stack pointer |

The callback/user loops have exclusive byte-offset bound `0x3c`.
The four timer banks have sixteen entries, including the BIOS timer.
[Dispatch and bounds](../src/aila.s#L49) ·
[Initialization](../src/aila.s#L221) · [Registration](../src/aila.s#L777)

For the USE16 stack, code rounds logical base S down to P=S&~15,
then sets initial ESP to S-P+512. Its linear top is S+512, proving
the capacity even for the unaligned EU and September bases.
[Descriptor setup](../src/aila.s#L486) · [Stack switch](../src/aila.s#L388)

The independently archived [AIL.LIB](https://github.com/FoxAhead/IDA-Projects/blob/210ba1a91b7ad4b3fb32219a349fd1cd85dc4c2f/Ascendancy/AIL.LIB)
has size 134,144, Git blob `ad953cd077044bc831044139189555f2a945397d`,
and SHA-256 `095bd76a3336d3d378f0636dd8cb8e9f7588a97f83d0db981be94525e8eb226d`.
Its `aila.asm` member has SHA-256
`84bee53aa94bc53d32dbffc099b66cb52ccce621ba569b1945b79698e4a48cf8`,
2,551 code bytes and a 2,992-byte DATA allocation.

All 33 public function placements, 123 OMF fixups and 89 resulting LE operands
were compared with each pinned target. Two 18-byte blocks at module offsets
`0xe9` and `0x11d` differ: the targets decrement timer depth before restoring
SS/ESP, while the archived code decrements it afterward. Accounting for only
those two instruction permutations reproduces every code byte and relocation
site/target in all three releases. This is not an unmodified object identity
claim. The complete DATA allocation matches all three targets separately.

Six OMF iterated-data records declare sixteen zero dwords each at DATA offsets
0, 64, 128, 192, 256 and 320. The first and last banks establish the two reserved
sixteenth entries even though callback dispatch visits only fifteen. A 40-byte
initialized state record occupies 384..424. SEGDEF declares 2,992 bytes; the
remaining 424..2992 has no initialized-data record or outgoing relocation.
Reproducing the [linker's default zero fill](WATCOM-DATA-ALIGNMENT.md) generates
this omitted allocation without copying its bytes.

After subtracting the already proved USE16 reserve and saved SS/ESP fields,
the newly covered omitted intervals are `_locked+972..3020` (2,048 bytes) and
`_locked+3022..3024` (two alignment bytes). The source names the first interval
as private uninitialized reserve below the known stack top. No recovered SDK
declaration or separate USE32 stack lower bound is claimed. Neither new reserve
intersects an incoming relocation target. The two reserved array entries and
both omitted allocations add 2,058 source bytes per release; no AILA bytes
remain reference-dependent. The library is an analysis input only. Production
assembly and its isolated typed model read neither the library nor ignored
research files.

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
The total contribution is 3,264 source bytes per release, including two
alignment bytes and the 2,048-byte linker-filled private reserve. It earns no
instruction or BSS credit. Full rebuild verification is still reference-assisted.
