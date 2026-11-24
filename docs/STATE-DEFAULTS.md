# Initialized state, callbacks and version text

Seven symbolic sources add 434 / 434 / 424 initialized data bytes for
US / EU / September. All locations, field hashes and relocation records
were checked against the pinned complete executables. The additions earn
no instruction or BSS credit.

| Source | US/EU bytes | September bytes |
| --- | ---: | ---: |
| `named_scalar_defaults.s` | 298 | 288 |
| `game_dispatch_state.s` | 38 | 38 |
| `paul_private_fields.s` and `paul_save_name_cursor.s` | 33 | 33 |
| `dll_version_pointers.s` | 12 | 12 |
| `version_build_stamp.s` | 21 | 21 |
| `ailssa_mixer_state.s` | 32 | 32 |

## Named scalar defaults

The 119 / 119 / 115 fields retain their original Watcom names and owner
identities. Full-width original memory operands establish their byte, word
or dword extents. The audit excludes embedded code tables before decoding,
matches each displacement with its original LE site, and checks every incoming
operand for indexed, interior or wider access. No array prefix is registered.
Address-taken uses are size-bounded settings/level I/O or VMM locking.
Fields with outgoing pointer operands use the separate pointer source below.

The fields include game flags and counts, actor indices, screen dimensions,
sound volumes, stream and cache positions, file handles, CD/DPMI state,
joystick state and AIL lock flags. Duplicate `_locked` and `_cachesize`
spellings preserve their distinct modules and addresses. Four retail selectors
are not registered for September: `_lMouseSens`, `_bShowTowers`, `_nEnergyTowers`
and `_nGamma`. The chosen signed packing preserves the original bits without
claiming every historical C typedef. There are 834 / 835 / 792 incoming LE
records, including one repeated US page record, and no outgoing fixups.

## Dispatch and menu state

Lighting adds two dword effect flags, a word torch flag, two -1 flash-list
sentinels and the word flash depth of two. Recording adds a word mode, a
dword read-limit sentinel of -1 and the dword initial buffer index 16384.
Run dispatch adds five named words and the separate reentry word at
`_nStackCount+2`. `SignalRun_` queues a nested signal, sets the guard before
dispatch, and clears it afterward. The words on either side are not merged
into a dword. These fifteen fields total 38 bytes and have 92 incoming
records per release. The record-index and function-table tails stay excluded.

The Paul contribution contains the live save-slot word, plasma lock byte,
two random-generator dwords, energy countdown word, plasma tile word,
sprite-frame dword and six menu-key words. The keys are N, L, M, V, Q and
the zero sentinel. The pinned PCExhumed declarations corroborate their order;
the [full source and license notice](PAUL-PRIVATE-NOTICE.txt) is preserved.
The separate period-plus-NUL cursor is passed in EBX to `myprintext_`, whose
byte loop stops at zero. These two spans total 33 bytes and retain 34 incoming
records per release. Seven neighboring bytes stay excluded.

## Symbolic pointers and build stamps

The allocation callbacks start at the original `malloc_`/`_nmalloc_` and
`free_`/`_nfree_` aliases. The source emits symbolic `.long` targets.
The slot setters replace full dwords; DLL allocation/free paths call through
them with EAX holding the size or address. The third pointer is `_versionstr`,
targeting the release's readable date/time string. Its caller pushes that
pointer and duration 300 for `StatusMessage_`. The receiver reads the format
at ESP+0x14 and passes it in EDX to `vsprintf_`, establishing the first NUL.
Each timestamp has twenty visible characters plus its terminator.

All nine outgoing pointer records preserve original kind, flags, target object,
target offset and page. The allocator records use flags 16 and target Object 1;
the version pointer targets Object 3. Physical mapping translates source pages
without changing target offsets. The three bytes after each timestamp remain
excluded. The model generates the stored timestamp from fixed date/time fields,
independently of the current clock; no C macro identity is assumed.

## Mixer state

Eight dwords hold dispatch flags, source cursor/end, output begin/end,
fixed-point fraction step and floor/next byte strides. `_AILSSA_merge` sets
each complete field, and the mixing routines consume them at those widths.
All stored initializers are zero. The `_locked+4..+32` operands use a base
alias belonging to the preceding `ail.c` contribution; the actual 32-byte
owner is `ailssa.asm`. All 236 / 236 / 237 incoming records match, including
September's duplicated cross-page stride operand. There are no outgoing fixups.
The VMM lock uses an inclusive endpoint in the next AILA contribution; that
neighbor's byte is outside the restored storage. Owner bounds and the eight
field accesses establish the accepted extent.

## Independent generation

`tools/remaining_state_data.py` constructs typed initializers and exact symbolic
bindings without originals, assembly files or ignored catalogs. Original body
and ordered-origin hashes pin each group. Guards require exact source, release,
selector, extent, whole-span classification and relocation descriptors. Tests
assemble all 419 original spans, reject extended fields and changed fixups,
check sparse membership and physical mapping, and run the models in isolation.
The complete executable builder still depends on the separately reported gaps.
