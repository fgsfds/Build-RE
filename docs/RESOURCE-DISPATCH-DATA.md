# Sound resources and runlist dispatch data

Three symbolic modules add 478 bytes per retail release and 458 bytes in
September. Every byte is typed data. No instruction, alignment or BSS
storage credit is added.

`sound_file_pointers.s` declares `_SoundFiles`: 80 dword name pointers in
retail and 76 in September. [LoadFX](../src/sound.s) establishes the count,
four-byte indexing and use as resource names. Slots 23 and 65 share the
same physical `amb_ston` target. September uses `dr_alin1` at slot 51;
retail uses `vatr_mov`. The four additional retail tail names are
`jon_t_3`, `jon_laf1`, `blasted` and `jon_air2`. The source selector
`SOUND_FILES_SEPTEMBER` preserves these differences explicitly.

| Release | Object 3 interval | Kind 7 / flags 0 / Object 3 records |
| --- | --- | ---: |
| US retail | `[0x6f0a,0x704a)` | 81 |
| EU retail | `[0x6e42,0x6f82)` | 80 |
| September 24 | `[0x7122,0x7252)` | 76 |

The US dword at relative `+244`, Object 3 `0x6ffe`, crosses pages 6 and
7 and points to `0x0f60`. Both original page records remain mandatory.
The [catalog](../tools/inputs/sound-files.json) preserves exact names,
offsets, aliasing and initializer order. The
[model](../tools/sound_file_data.py) derives one record for every page
touched by each dword. Generic relocation verification also checks unique,
sorted page records and page ownership. No operand is patched. Referenced
text outside that pointer-only batch totaled 45/45/54 bytes. Those complete
ASCIIZ fields now have [separate source registrations](ITEM-DATA.md).

`runlist_function_pointers.s` declares `_funclist`, with 38 shared named
code pointers and the additional retail `FuncSpark_` handler. The
[runlist dispatcher](../src/runlist.s) establishes the dword stride and
indirect call. Every target matches its original Object 1 debug global,
named source label and registered instruction module. The
[catalog](../tools/inputs/runlist-data.json) retains the exact target
offsets and each original flag 0 or 16. All records are on page 6.
`RUNLIST_HAS_SPARK` selects the retail tail.

`runlist_radial_counter.s` independently declares the immediately following
signed 16-bit zero initializer. Four LE-linked word accesses per release
load, increment, store and decrement this recursion count. September also
sign-extends the word, compares it with 1 and reaches the recursion
diagnostic. The following two contribution bytes remain unclassified;
they are neither a null pointer slot nor admitted alignment.

| Release | Dispatch starts | Callback bytes | Counter starts |
| --- | ---: | ---: | ---: |
| US retail | `0x678c` | 156 | `0x6828` |
| EU retail | `0x66c4` | 156 | `0x6760` |
| September 24 | `0x69b4` | 152 | `0x6a4c` |

The [runlist model](../tools/runlist_data.py) enforces the callback count,
names, variant, original span pins, exact code-pointer descriptors and
separate two-byte counter boundary. Both models reject missing typed
classification, fabricated pointer slots, changed fields and altered
relocations. Isolated tests need only production Python and catalogs.
Source verification pins all nine assembled spans; full builds check
complete executable size, CRC32, SHA-256 and direct equality. The remaining
payload and DOS dependencies still prevent independent assembly. C remains
unstarted and will use a separate branch after that milestone.
