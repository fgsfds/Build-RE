# Timezone records and cinematic selectors

Reconstructed 2026-11-24 from the pinned DOS consumers, Watcom debug
symbols and LE relocation records, with published declarations used where
specified below. Original notices are preserved in
[TIMEZONE-SCENE-NOTICE.txt](TIMEZONE-SCENE-NOTICE.txt).

## Timezone runtime state

`timezone_runtime_data.s` emits two nine-member signed-dword `struct tm`
records, timezone offset, daylight adjustment, daylight-enabled flag,
two 31-character zone-name buffers and two symbolic pointers to those
buffers. The byte widths and capacities come from the DOS parser and
debug symbols. The parser limits the zone name to thirty characters and
adds a terminator; each initialized array has 31 characters of storage.
The declared defaults are EST/EDT, five hours west of GMT, one hour of
daylight adjustment, and enabled daylight rules.

The start rule is the first Sunday of April at 02:00. The end rule is
the last Sunday of October. Its stored hour is 02:00 for US/September
and 01:00 for EU. EU additionally stores a dword bitfield with
`cache_OS_TZ` set and `have_OS_TZ` clear. Original dword reads, writes
and masks establish that width. The two bytes after the accepted
timezone contribution remain excluded in every release.

The pinned published declaration corroborates field names and defaults,
including EU's end hour and flag bits. It uses a different current
zone-name capacity; the DOS capacity of 31 is established independently.
This comparison does not claim that the modern source produced the DOS
executables. [Open Watcom declaration](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/time/c/tzset.c)

| Release | Object 3 origin | Stored bytes | Pointer descriptor page |
| --- | ---: | ---: | ---: |
| US | 0xcf34 | 154 | 12 |
| EU | 0xcd7c | 158 | 12 |
| September | 0xd120 | 154 | 13 |

The two kind-7, flags-0 Object 3 pointers sit at relative offsets
146 and 150 and target the named arrays at +84 and +115. The assembly
derives their values from local labels and the release origin.
[DOS parser](../src/tzset.s) · [EU parser and bitfield](../src/tzset_eu.s)

## Cinema and item selectors

`cinema_scene_data.s` emits signed-word selectors for levels 1–19 before
a level and levels 1–20 after a level, followed by the failure scene word.
Zero means no cinematic. Before-level scenes are 3 at level 5 and 1 at
level 11. After-level scenes are 5, 7 and 6 at levels 10, 15 and 20.
The failure scene is 4. These are consumer-derived DOS initializers.

The one-based indexed operands use displacement bases before their
first semantic row. Level 20 takes a separate before-scene code path;
its physically present table word remains excluded. Three bytes after
the failure word also remain excluded. The two selected extents total
80 bytes per release and contain no outgoing relocations.
[Before-scene path](../src/paul.s#L3035) · [Cinema consumers](../src/paul.s)

`status_item_offsets.s` emits seven signed words with initializers
91, 72, 76, 79, 68, 87 and 83. The published seven-short declaration
matches every DOS reference and the signed-word consumer. Adjacent
status fields remain outside this source.
[Published PCExhumed declaration](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/status.cpp)

| Release | Before-scene origin | After/failure origin | Item offsets origin |
| --- | ---: | ---: | ---: |
| US | 0xad5f | 0xad87 | 0xaef6 |
| EU | 0xabaf | 0xabd7 | 0xad46 |
| September | 0xaf5f | 0xaf87 | 0xb0ee |

`tools/timezone_scene_data.py` independently packs the named fields,
calendar members, one-based level mappings and published item words.
Its pure model needs no original executable or ignored research files.
Tests assemble all twelve spans against their original hashes and
relocations and reject changed values, variants, bindings, classifications
and enlarged tails. Total new data coverage is 248 / 252 / 248 bytes;
there is no instruction, padding or BSS credit. Full rebuilds remain
reference-assisted until the remaining assembly restoration is complete.
