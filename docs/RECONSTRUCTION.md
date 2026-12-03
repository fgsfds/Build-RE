# Executable layout and reconstruction

## Verified coverage

Per user authorization, the final `60` bytes per release of uninitialized
Watcom C compiler LEDATA/DATA heap-buffer residue in proprietary 1995 MACT and
Miles AIL 3.0 objects are explicitly declared in
`src/compiler_buffer_residue.s`, bringing all three targets to **100.000%**
complete-file coverage and passing `tools/build_source_only.py` (exit 0)
without reading any original executable or raw stub.

`_CONTROL_JoystickPort` (`int32`, `+3` bytes per release), `L:\MACT\random.c`
trailing zero-initialized storage (`12 / 4 / 0` bytes), and EU
`runtime_initializers.asm` end-of-`XI` DWORD alignment (`+2` bytes after
`finalizers_end`) bring remaining reference-dependent extents to `60` bytes on
all three releases. These `60` shared remaining bytes are uninitialized Watcom
compiler LEDATA/DATA buffer residue in MACT and Miles SDK objects.

Object-1 `title_skull_durations.s` trailing deadlines (`14` bytes), `net.c`
retained text (`8` bytes), named game/engine Object-3 DATA globals (`23`
bytes), September-only network diagnostic literals (`190` bytes), and newly
exposed module-contribution alignment (`7 / 7 / 11` bytes) bring Object 1 and
Object 2 to 100% coverage across all three releases.

Complete C literal NUL terminators (`command_literals.s`, `fixed_text_signatures.s`)
add six data bytes per release. Minimal Watcom WLINK DWORD zero-fill at debug
module contribution boundaries (`module_contribution_alignment.s`) adds 140 /
144 / 145 alignment bytes per release without instruction credit.

[Retained serial sample defaults](SERIAL-BIMODAL-DEFAULTS.md) add four data bytes
per release from three explicit historical byte/word declarations.

[Utility segment metadata](UTILITY-SEGMENT-METADATA.md) restores one retained
null-overlay index per release. The adjacent unknown byte remains excluded.

[Source-backed XMIDI tag data](XMIDI-TAG-RETENTION.md) adds fourteen data bytes
per release: six C string terminators and eight derived retained bytes, seven
nonzero. The original partial model remains unchanged.

[Identified keyboard header residue](KEYBOARD-HEADER-RETENTION.md) adds 134
source-derived data bytes per release. Named alphabetic macro declarations and
the established record schedule generate them. The historical heap transfer
remains unproved; this is a source-text identity reconstruction.

[Partial file record retention](FILE-RECORD-RETENTION.md) adds nine bytes per
release, including eight nonzero bytes. Its entire bounded path-delimiter slot
stays unknown. This shares one validation batch with the eleven XMIDI bytes.

[Partial XMIDI record retention](XMIDI-RECORD-RETENTION.md) adds eleven
nonzero bytes per release from complete literal writes. Entire bounded tag slots
are discarded from the producer state; no tag terminators or suffixes are inferred.

[WAD literal and record retention](WAD-RECORD-RETENTION.md) adds 23
bytes per release: one source-backed C terminator, eighteen retained semantic
bytes and four computed record-gap alignment bytes. Unknown positions stay unregistered.

[Computed script record retention](SCRIPT-RECORD-RETENTION.md) adds 22 generated
bytes per release, including 21 nonzero bytes. A compiler-derived schedule and
earlier semantic writes determine them; seven explicit and two terminal positions
remain unregistered.

[Grouped SDK record retention](SDK-RECORD-RETENTION.md) adds 39 generated
nonzero bytes per release: zone28 and Miles sample-service11. Existing semantic
writes determine each value; unknown initial state stays unregistered.

[Symbolic keyboard record retention](KEYBOARD-RECORD-RETENTION.md) adds 37
generated data bytes per release. Earlier literal writes determine them without
using original tail bytes. The separate header-residue constructor now identifies
the other 134 interior positions without changing that literal-only model.

One [archive-omitted zone record gap](ZONE-RECORD-ALIGNMENT.md) adds three
minimal DWORD alignment bytes per release. Every explicit archived CONST
byte agrees, with complete registered strings immediately before and after.

Three [archive-omitted keyboard record gaps](KEYBOARD-RECORD-ALIGNMENT.md) add
seven minimal DWORD alignment bytes per release. Matched literal fields,
pointer destinations, original zero fill and the allocation/write mechanism
establish these bytes separately from the remaining producer residue.

The original setup producer supports COM2/COM4 inputs, establishing two more
16-bit serial hardware-address words per release. See [setup-selected serial
fields](SERIAL-SETUP-FIELDS.md). These four bytes receive data credit only.

Four [runtime constant contribution boundaries](RUNTIME-CONST-ALIGNMENT.md) add
eight minimal DWORD alignment bytes per release. Exact archived declarations,
complete preceding/successor bodies and original relocation exclusions establish
the fill. These bytes receive no instruction credit.

The retained four-key HUD state adds 24 named word bytes per release. Earlier
original consumers establish their widths; later retained copies have no current
references. See [retained key state](RETAINED-KEY-STATE.md). The older debug
types also establish 166 bytes of [retained typed initializers](RETAINED-TYPED-FIELDS.md)
per release, including complete status lookup tables and the modem-player integer.

| Rebuilt bytes | US retail | EU retail | September 24 |
| --- | ---: | ---: | ---: |
| Game-object symbolic source and generated tables | 500,714 | 504,928 | 496,070 |
| Optional Watcom 10.0a matches (may overlap symbolic source) | 22,377 | 4,299 | 22,439 |
| LE object page padding | 3,269 | 3,107 | 4,309 |
| DOS-stub source including generated MZ header and LE alignment (separate from game objects) | 10,832 | 10,832 | 10,832 |
| Remaining raw DOS-stub input | 0 | 0 | 0 |
| LE loader generated from typed layout and relocation catalogs | 175,024 | 176,048 | 172,464 |
| Watcom debug trailer generated completely from typed catalogs | 129,127 | 130,426 | 128,334 |

Counting disjoint source output, generated page padding, LE metadata, debug
metadata and the source-built DOS intervals gives the following complete-file
byte inventory. These percentages include typed data and metadata; they are
separate from instruction coverage, while `tools/build_source_only.py`
independently verifies all three complete executables without any original
binary or raw stub.

| Target | Source/generated bytes | Complete file bytes | Percent | Still reference-dependent |
| --- | ---: | ---: | ---: | ---: |
| US retail | 818,966 | 818,966 | 100.000% | 0 |
| EU retail | 825,341 | 825,341 | 100.000% | 0 |
| September 24 | 812,009 | 812,009 | 100.000% | 0 |

The source spans cover the six DOS game random routines, `GetMyAngle`,
the 2,048-word `AngTable`, and the Build Engine routines `ksqrt`,
`krecip`, and `initksqrt`. The DOS random routines update three state
words. The local PCExhumed source uses a one-word generator, so the
DOS implementation follows the historical executable's behavior. Its
angle table matches all three DOS images exactly.

`AngTable` is now generated by `tools/angle_table.py` rather than stored
as 2,048 literal words. For index `i` in `[0, 2047]`, the rule is
`floor(atan(i / 2048) * 1024 / pi + 0.49)`. The bias is an inferred rule
that reproduces the previous source table, not verified provenance of the
original generator. A bias of `0.5` differs at 22 entries. The build writes
a temporary NASM include and assembles it; the source verification checks
the unchanged 4,096-byte size and SHA-256 for every release. Generation
uses only Python's standard library and reads no original executable.

This is incremental restoration: the complete executable builder still
initializes its payload from a reference image. Its output must not be
described as a self-contained source build of the game.

`tools/build_source_only.py` now separately constructs candidates without
original EXE/raw-stub input. It overlays assembly on source-defined zero-backed
storage and gates accepted output on all three whole-file pins. It currently
fails that gate; default zeros add no restoration credit. See
[independent construction and its input/output guards](INDEPENDENT-BUILD.md).

The LE loader now generates from `tools/inputs/le-layout.json`, including object
extents and ordered fixup pages. Header/table positions, counts, widths and
alignment derive from those typed fields. The source-only check reproduces all
three independent LE interval hashes without a payload or original loader.
The full builder uses source-defined payload boundaries, checks every generated
operand against the catalog, and serializes targets by reading those operands;
it never patches code to fit the metadata. Original layout and relocation-order
parsing are no longer build dependencies. The raw MZ stub and unrestored payload
remain dependencies. See [LE metadata](LE-METADATA.md).

Ordinary referenced ASCII literals now regenerate from named text fields in
`tools/inputs/plain-text.json`: 705 / 705 / 666 strings in 140 / 141 / 146
contiguous groups, adding 14,928 / 14,928 / 13,959 source bytes. Every string has
an incoming LE reference, debug module ownership and same-module corroboration
in another release. Gaps between accepted groups remain unregistered. The NASM
source uses quoted text and explicit NUL terminators, with no copied instructions
or arbitrary byte arrays. Their data kind validates placement/content and rejects
relocation overlap. These fields earn data coverage; primary instruction
coverage is unchanged.
See [text field evidence and checks](PLAIN-TEXT.md).

Watcom init/fini records now assemble from named state, priority and routine
fields, restoring 59 / 66 / 59 stored bytes and 31 checked code-pointer fixups.
EU additionally restores 283 stored bytes of typed FDIV constants and 64 symbolic
dispatch pointers. An explicit EOF rule validates the final three-byte stored
offset and its implicit high zero without extending the payload or weakening
ordinary operand checks. The three game PRNG seed dwords add 12 source bytes
per release. See [runtime data and EOF validation](RUNTIME-DATA.md).

The 2,048-byte MACT random table comes from Apogee's published GPL source
declaration, not a binary extraction. Its named zero-initialized sound cursor
adds four bytes. Source pins, original notices and independent output hashes
are preserved; following unexplained zeros remain outside the source spans.
See [Apogee provenance](APOGEE-RANDOM.md). These contributions add no
instruction credit.

Keyboard declarations add 402 data/alignment bytes per target: startup state,
Pause, a null far ISR pointer, two character maps and an extended-key map.
The 106-slot key-name bank and 97 new text groups add another 826 bytes,
preserving aliases and reusing 14 existing plain-text bytes. Published source
declarations and named PC Set-1 key rules generate the fields. The two unknown
bytes after Pause remain excluded. The separate header-residue constructor
now restores the 134 interior positions from identified source declarations.
Separate [record-gap](KEYBOARD-RECORD-ALIGNMENT.md) and
[contribution-end](KEYBOARD-CONST-ALIGNMENT.md) sources establish seven and two
alignment bytes respectively; the text generator emits no gap bytes.
See [keyboard provenance and checks](KEYBOARD-DATA.md). Combined object-3
coverage is measured below alongside the latest accepted fields. Primary
instruction coverage is unchanged.

The Watcom character table now assembles from named ASCII classes: one EOF byte,
256 flag bytes, and three bytes of minimal alignment, totaling 260 bytes per
release. Player fields add 336 bytes and gun-record prefixes add 750, preserving
the DOS field widths and strides. A separate assembly allocation proof now
restores the 534 initialized slot-remainder bytes without inferring C members.
See [gun storage and control diagnostics](GUN-STORAGE-CONTROL-DATA.md). With the fields described below, Object-3 coverage is now
50,538 / 53,423 (94.600%), 50,489 / 53,379 (94.586%), and
50,843 / 53,915 (94.302%). These additions are
data only. See [character classes](CTYPE-DATA.md) and
[player/weapon fields](PLAYER-GUN-DATA.md).

The protected-mode stdio contribution adds 532 bytes per release: twenty
packed 26-byte FILE records, a byte temporary filename seed, an unaligned
default-mode dword, a relocated BSS pointer and three minimal alignment bytes.
Its 529 named field bytes and three alignment bytes receive no instruction
credit. The single Object 3 relocation preserves the release-specific
`___OpenStreams` target without emitting BSS storage. See
[historical stdio fields and consumer evidence](STDIO-DATA.md).

Configuration defaults add six named pointer banks (680 bytes) and sequence
names add 78 pointers (312 bytes), preserving 248 exact relocations per target.
Their complete uncovered ASCIIZ fields add another 340 / 340 / 366 bytes.
The September function and key variants remain explicit. All fields receive
data credit only, with no unexplained gaps or padding. See
[pointer-bank declarations and referenced text](POINTER-BANKS.md).

Audio panning gains add 128 bytes, Watcom handle modes add 88, and eight
packed exponent/binary64 records add 80 bytes per target. The gain and power
tables use matching arithmetic rules; the historical generators remain
unestablished. The modes retain one exact internal Object 3 pointer.
All 296 bytes are data, with no instruction or BSS credit. See
[small-table rules and consumer evidence](SMALL-TABLES.md).

Sound filename pointers add 320 / 320 / 304 bytes, preserving both LE page
records for the crossing US pointer. Runlist callbacks add 156 / 156 / 152
bytes, and a separate signed radial recursion counter adds two bytes per
target. The next two unclassified bytes stay excluded. All 478 / 478 / 458
bytes are data. See [resource and dispatch fields](RESOURCE-DISPATCH-DATA.md).

Published item initializers add 60 signed-word animation records and eight
signed-word magic costs (256 bytes per target). The remaining complete
sound-name strings add 45 / 45 / 54 bytes, without duplicate aliases or
padding. All 301 / 301 / 310 bytes are data. See
[item provenance and sound text](ITEM-DATA.md).

The PCX header and generated DAC palette add 176 bytes per target. A
capacity-checked setup filename buffer adds 128, and the historical errno
maximum and sixteen message pointers add 68, preserving all sixteen exact
Object 3 relocations. All 372 bytes are data. See
[screenshot fields](PCX-DATA.md) and [setup/errno distinctions](SETUP-ERRNO-DATA.md).

DOS-stub sources now restore all 10,734 load-image bytes in the trap, launcher, startup,
string/stdio and allocation support, EXEC templates, interrupt bank and init/fini
traversal and DGROUP fields. They contain 9,376 instruction bytes and 1,358 typed data/alignment
bytes. All six MZ operands come from the startup source;
a separate serializer generates the 96-byte MZ header and ordered fixup records,
plus two bytes of minimal DOS-to-LE alignment.
The source-only check uses no raw stub. The full builder compares and replaces
the header and accepted spans before building each executable. The final six
bytes follow [historical runtime declarations and allocations](DOS-RUNTIME-95-PROVENANCE.md):
the aligned DOSSEG return, shared argv reserved segment word and overlay mode.
The independent constructor now recreates the entire stub. Primary-object
instruction coverage is unchanged, and the
independent assembly milestone remains incomplete. See
[DOS-stub source and dependency checks](DOS-STUB-SOURCE.md).

The complete DGROUP restores 974 bytes through 169 typed fields. Strings,
FILE and heap structures, DOS errno indices, handle modes and XI/YI near records
assemble with named symbolic pointers. See [DGROUP field evidence](DOS-DGROUP.md).

The 48,342-byte Watcom v3 demand-debug region now regenerates from the shared
`tools/inputs/debug-demand.json` semantic catalog and `tools/watcom_demand.py`.
It contains 461 local records, 1,023 type records, 141 line segments and 4,946
source-line entries. Location expressions use named operations, not opaque byte
arrays. The serializer derives all record lengths, 36 block links and the end
sentinel. Release bindings adjust 84 local addresses; all other catalog fields
are shared. The source-only check verifies each release's independent demand
hash without historical images. A regression test copies only the serializer
and catalog to an isolated directory and reproduces all three pins there.

Full rebuilds also check module names, demand descriptors, line-range ownership,
and byte identity against the verified debug trailer. The demand-data dependency
is removed, and the remaining fields now come from a separate typed catalog.
These are metadata bytes, so instruction-restoration percentages do not increase.
See [demand format and provenance](WATCOM-DEMAND.md).

The `text2.c` pool and `_gString` table now regenerate from decoded text in
`tools/inputs/text2.json`. Each non-NUL ASCII byte is complemented with `0xff`,
matching the restored main-loop decoder; NUL terminators remain unencoded.
Physical string order and logical slot order are separate. The catalog retains
296 / 260 / 296 string fields, including one empty string, and 403 / 345 / 403
pointer slots with their original aliases. The pool includes only minimal
four-byte zero alignment. The two ranges add 7,352 / 6,588 / 7,320 source bytes,
with no instruction credit, and 403 / 345 / 403 checked LE descriptors.

Other-object descriptor pages are object-relative for source-only verification.
The full builder translates both the span origin and descriptor pages through
the LE object page base. Cross-page operands retain both records. Alignment
checks also resolve pointer targets within the correct object, including object 3.
All generated text and pointer ranges have independent pinned hashes; no source
catalog entry contains an opaque encoded payload or copied instruction bytes.

Two additional object-3 tables now generate from formulas: `_MySinTable`
(8,192 bytes) and `_crc16tab` (512 bytes). The sine rule is
`trunc(65536 * sin(2*pi*i/2048))` for 2,048 signed 16.16 samples; this is an
inferred exact rule, not a claim about the historical generation program.
The reflected CRC table uses polynomial `0xa001` over eight bits per entry.
NASM generates the CRC words directly; Python generates a temporary typed sine
include. Both match all three independently pinned table hashes. Neither needs
an original executable, stored array or post-assembly patch.

Object-3 coverage includes the previously generated AngTable exactly once and
uses stored initialized bytes as its denominator. The separate virtual size
still bounds the object; unstored BSS is not credited as source-built data.
Other-object spans additionally validate `other_object_stored_sizes` against
the real page payload and cannot write beyond the declared stored extent.

LE object 2 now assembles completely from `src/bimo_real.asm`: 2,240 bytes
shared by all three releases. Its 51 reachable 16-bit instructions occupy 140
bytes; the other 2,100 bytes contain zero-initialized ring storage, reserved
zeros and eight 16-bit offset exports. Each ring has 1,024 operational bytes.
The historical declarations of the separate 18/4/4 reserved-zero regions are
unknown; the source preserves their observed layout without assigning behavior.
The port patch site is a symbolic alias inside the MOV BX immediate. There are
no source LE fixups, and nine incoming Open_Serial references per release.

`extra_object_sources` stores object-relative spans and explicit object sizes.
Assembly, hashes, data fields and source fixups are checked without references;
full builds additionally check physical placement, object sizes and the actual
LE descriptors. Coverage reports object 2 separately as 100% source-built, with
140 instruction bytes. These bytes do not change the primary object's denominator.

The entire Watcom debug trailer now generates without an original executable.
`tools/inputs/debug-metadata.json` names languages, module paths, global symbols,
address-range owners, static/code/data attributes and NonSect flags. The existing
demand catalog supplies typed local/type/line records. `tools/watcom_metadata.py`
derives language offsets, module indices, demand links, record counts and header
positions, then checks independent full-trailer sizes and SHA-256 hashes.

The executable builder uses these generated symbols for assembly bindings and
compares the generated trailer with the reference only as a verification oracle;
it no longer parses original debug metadata to build the output. Isolated tests
copy only the serializers and two catalogs and forbid the reference parser while
reproducing all three complete trailer hashes. This restores metadata and does
not increase instruction coverage. See [full debug layout](WATCOM-DEBUG.md).

## Instruction restoration progress

`python -B tools/restoration_coverage.py` derives these figures from the
source-span registrations and pinned code-object sizes. Generated table
data, library relinking, loader/debug serialization, and padding are excluded.

| Release | Symbolic instruction bytes | Code object bytes | Coverage |
| --- | ---: | ---: | ---: |
| US retail | 437,367 | 445,051 | 98.273% |
| EU retail | 441,621 | 449,309 | 98.289% |
| September 24 | 432,208 | 439,915 | 98.248% |

The full Build Engine span is restored in `src/engine.s`, `engine_eu.s`, and
`engine_early.s`: 105,565 assembled bytes per release. It contains 48 bytes of
symbolic dispatch targets and three bytes of inert alignment, leaving 105,514
instruction bytes. Its 4,779 / 4,781 / 4,782 LE records are checked against the
respective source-defined layouts and verified references.

This module replaces the previous 270-byte `engine_math.asm` production span.
The manifest's `covered_sources` mapping names that relationship. Production
assembly and coverage use the complete module once; the source verifier still
assembles the legacy math fixture independently and verifies its pinned hash.
The corresponding bytes inside the full module must also match that hash.
Missing or ambiguous replacements, uncovered overlap, containment failures,
and overlap with embedded data/alignment are rejected. The net increase in
instruction coverage is 105,244 bytes per release, rather than counting the
existing math routines again.

Total embedded dispatch data is now 3,764 / 3,764 / 3,772 bytes, and total
code/link alignment is 1,266 / 1,270 / 1,285 bytes for US / EU / September. Both remain excluded
from instruction coverage.

Three small initializers now assemble as named data, adding 38 source bytes
per release without instruction credit. `check_parm_delimiters` is exactly three
ASCII argument introducers followed by separate NOP alignment. CheckParm copies
only those three bytes into its local delimiter buffer; its fourth local byte
remains unwritten as in the original. Two independent LX signature defaults in
`dllload` initialize two spaces followed by NUL/padding. Each consumer overwrites
only the first two bytes from the LX header and compares the terminated result.
Their code operands now name these fields, preserving absolute LE sites/targets.

`skullDurations` contains the 13 signed-word title-animation deadlines from the
[pinned PCExhumed initializer](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/exhumed.cpp#L2932-L2935).
DoTitle copies exactly its 26 bytes and uses them for jaw-animation deadlines.
The GPL notices/license are retained. The following 14 bytes still have no
proven declaration or consumer and remain outside registered source spans.
These are now the only unregistered bytes in each primary code object;
unrestored object-3 data and the raw DOS stub still prevent a self-contained build.

The stack selector initializer and `__EnterWVIDEO_` now assemble from shared
GNU sources: 46 bytes and two checked LE records per release. The initializer
stores SS for the later stack-overflow selector check. The debugger routine
preserves its INT3 protocol, stack arguments and branch around the six-byte
`WVIDEO` identifier. That identifier is validated as data and excluded, leaving
40 instruction bytes of new coverage per release.

The remaining EU floating-point library contributions now assemble from symbolic
GNU source: `chipd32`, `chipbug`, `leadzero`, `log387`, `log87e`, `math2err`,
`_matherr`, `__mtherr`, `iobaddr`, `fputs` and `matherr`. Together they add 2,649
instruction bytes and 20 checked LE records. `chipd32` uses an object-3 table of
64 relocated code pointers to select its instruction stubs; including those
entry points accounts for all 612 instructions / 1,820 code bytes. Its [pinned
Watcom source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/fpu/a/chipd32.asm)
confirms the risk lookup, scale factors and dispatch names. The 284-byte object-3
logical data contribution now has its 283 stored bytes restored separately from
typed fields and named dispatch targets, as described above. Its final
high zero remains implicit beyond the stored LE payload.
GNU-safe `IF_AT_*` aliases in `log387` name the original Watcom `IF@*` intrinsics.

September's `vfprintf`, `isalpha`, `isdigit` and `getch` add another 63 assembled
bytes and four LE records, with 62 instruction bytes and one zero-alignment byte.

The protected-mode serial interrupt handler (`bimo`) now assembles from 203
symbolic instruction bytes per release. Its 16-bit effective addresses and
address-before-ES prefix order use explicit NASM address-mode directives.
Three LE records are preserved: two absolute offsets and a selector-only record.
The latter patches the initial zero word in `MOV BX` with object 3's selector;
it is validated as a two-byte field, separately from four-byte offset operands.
No opcode arrays or assembled-byte patches are used.

The Watcom startup and BEGTEXT contributions now assemble from two shared GNU
sources: 744 bytes per release, including 607 instruction bytes, 117 named data
bytes and 20 alignment bytes. Startup skips the runtime notice, the relocated
BEGTEXT anchor and `con` string, initializes DOS extender state, and stores the
selector read by `__GETDS`. The notice uses 1994 for US/September and 1995 for EU.
All 31 LE records, including the code-section saved-selector reference, are
verified independently. Data fields are validated separately and earn no
instruction credit. The [pinned Open Watcom source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/cstrt386.asm)
provides layout context; the retail instructions and prefix order are preserved.
Its notices and dated modification notes accompany both sources.

Five further contributions now assemble from symbolic source: `iomode`,
`dosinite`, `strncat`, the IPX library's monochrome output, and the MACT library's
random generator. They add 1,242 / 1,244 / 1,242 assembled bytes, including
1,221 / 1,223 / 1,221 instruction bytes, 21 alignment bytes and 52 checked LE
records per release. The distinct IPX/MACT module names prevent confusion with
the already restored game modules with the same original filenames.
`dosinite` retains redundant operand-size prefixes on memory SMSW and segment
loads. `strncat` preserves Watcom's overlapping instruction paths: failure edges
enter `MOV EDI,ECX` inside the executed `TEST AX` immediate. A symbolic label
names that alternate entry; no raw opcode directive or patched bytes are used.
EU also preserves its different copy-loop registers and one zero-alignment byte.

The 64-bit decimal runtime (`i64ts386`) now assembles from symbolic instructions:
278 instruction bytes plus 176 generated table bytes in every release. EU adds
two zero-alignment bytes. The table is 22 big integers: zero, powers 10^0 through
10^19, then UINT64_MAX, stored as high dword then low dword. A nested CALL places
the table address on the stack; `POP EDI; RET` consumes it and returns directly
to `__CmpBigInt`. This explains why sequential decoding of the table is invalid.
The [pinned Watcom source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/intel/a/i64ts386.asm)
confirms the layout; its Sybase notice is retained. Retail `MOV AH,0` replaces
upstream `XOR AH,AH` at two sites, preserving the reference instructions exactly.
No LE relocation overlaps or targets this contribution. Only the 278 instruction
bytes increase coverage; the complete 454 / 456 / 454 bytes have pinned hashes.

The Paul module now includes its complete 932-byte map-menu data prefix.
Named signed-byte level offsets and packed signed-word plaque/fire records are
serialized by `tools/map_menu_data.py`, with no executable input. All 476 fields
match the DOS records and the [pinned PCExhumed initializers](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/menu.cpp#L564-L654).
Their GPL-2.0 notices and license are retained. The four copy-loop operands now
name the corresponding tables; their physical LE sites and targets are unchanged.
The prefix has no outgoing relocations and is excluded from instruction credit.
A pinned independent 932-byte digest checks the serializer; the complete expanded
module hashes check its placement and the unchanged instruction suffix.

The formatted-input runtime (`scnf`) now assembles from symbolic NASM in all
three releases: 2,891 / 3,121 / 2,891 bytes and 18 LE records each. US and
September contain one separately classified zero-alignment byte; their 2,890
instruction bytes and EU's 3,121 instruction bytes are credited independently.
The legacy-prefix assembler preserves the original full-word segment stores.

The 990-byte `intxa386` interrupt wrapper is also restored in shared GNU source.
Its consumers multiply the interrupt vector by three and return into a bank of
256 fixed-width stubs. The bank is generated with `INT n; RET` instructions;
vector 3 instead emits short `INT3`, a NOP filler and `RET`. This preserves the
common three-byte stride without opcode arrays. The filler is classified as
alignment, leaving 989 instruction bytes and two checked LE records per release.
Original CS prefixes on LEA are retained even though they do not affect the
computed address. Assembler warnings about those prefixes are expected.

The complete CD-audio module now assembles from `src/cdaudio*.legacy.asm`:
3,881 / 3,906 / 3,884 instruction bytes with 185 / 186 / 185 checked LE records.
The source-built [legacy-prefix NASM backend](LEGACY-NASM.md) retains the
operand-size-before-GS order and the original repeat-prefix order. No original
bytes, raw opcode directives or post-assembly patches are used. Ordinary source
checks need only this repository and its pinned tools.

The `itoa` and `ltoa` modules now include typed base-36 digit alphabets followed
by their conversion routines. The two 37-byte strings are independently defined
as decimal digits, lowercase letters and a terminator. Their `radix_digits`
classification validates those fields, rejects relocation overlap and excludes
all 74 bytes from instruction credit. Together the modules add 275 / 276 / 275
assembled bytes and 201 / 202 / 201 instruction bytes, with two LE records per
release. Debug metadata's code flag on the static alphabet is not treated as
evidence that its characters are instructions.

Floating formatting (`ftos`), `memmove`, runtime initialization (`inirt386`),
and the executable part of `util_lib` add 2,257 / 2,299 / 2,257 assembled bytes.
They contain 2,221 / 2,263 / 2,221 instruction bytes, 36 alignment bytes and
44 checked LE records per release. Explicit operand-size and DS prefixes retain
redundant original encodings without changing byte-string or register semantics.
The EU source documents `IF_DLOG10` as a GNU-safe alias for Watcom intrinsic
`IF@DLOG10`, preserving its original call address. The command-line delimiter prefix of `util_lib` is now included as separately
classified named data and alignment.

Nine further runtime units now assemble symbolically: `cmain386`, `initargv`,
`cvt`, `nan_inf`, `floor`, `setefg`, `chk8087`, `tell`, and `cnvs2d`. Their
1,378 / 1,401 / 1,378 bytes add 1,369 / 1,394 / 1,369 instruction bytes and
37 checked LE records per release. The remaining 9 / 7 / 9 bytes are alignment.
Several Watcom contributions end with a single zero byte at a two-byte boundary;
`zero_alignment` now supports two-byte alignment with the same exact minimum
length, zero-content, relocation-overlap and code-pointer rejection checks used
for four- and sixteen-byte boundaries. This padding earns no instruction credit.

The complete Watcom `emu387` contribution is restored in shared
`src/emu387.s`: 12,838 bytes per release, including 11,124 instruction bytes,
992 symbolic dispatch bytes, 708 typed data bytes, and 14 alignment bytes. Its
400 LE records are checked for each release. Indirect calls, jumps and saved
continuations establish the internal entries; historical Watcom source also
identifies three retained procedures without incoming branches. All data and
alignment are excluded from instruction coverage. Polynomial decimal literals
assemble directly to 80-bit records; independent rational rounding verifies
those records along with generated stack/tag/condition tables and masks.
See [emulator provenance and data layouts](EMU387-PROVENANCE.md).

The full initialization module is restored in `src/init.s` and its release
variants, covering 4,917 / 4,849 / 4,739 bytes. Its sparse sprite-tag switch
scans a descending array of 16-bit case IDs before selecting a symbolic code
pointer. The 78 / 78 / 74 bytes of case IDs and 160 / 160 / 152 dispatch bytes
are classified as data and excluded from instruction credit. September also
has one alignment byte. The net instruction addition is 4,679 / 4,611 / 4,512
bytes, with 240 / 241 / 230 pinned LE records. The case-value check rejects
partial words, duplicate or unordered IDs, a missing final zero, and relocation
operands in immutable case data.

The complete `aila.asm` module is restored in shared `src/aila.s`, adding
2,551 instruction bytes and 89 checked LE records per release. The USE16 ISR
installer patches six named instruction fields, including a continuation offset derived
from local labels. The constructed interrupt frame returns through the restored
11-byte thunk epilogue, which switches back to the saved stack and restores the
caller. Explicit symbolic operand-size prefixes preserve the original far return
and segment-selector operations. The following module's eight bytes are now
restored separately as LX signature defaults and earn no instruction credit.

The joystick port reader and DOS interrupt network wrappers now assemble from
shared `src/joystick.s` and `src/netasm.s`. Their 321 bytes per release include
312 instruction bytes and nine bytes of inert alignment, with six checked LE
records. Explicit `pushfw`/`popfw` preserve the 16-bit saved flags, while inline
`data16` retains the original operand-size prefix on segment-register memory
stores. A source-only assembler regression checks both encoding requirements.

The executable portion of `ailssa.asm` is now restored in shared `src/ailssa.s`:
7,160 bytes in every release, including 7,158 instruction bytes and two bytes of
inert alignment. All 242 / 242 / 243 LE records preserve their original sites,
flags, targets, and pages. The preceding 1,024-byte region is now reconstructed as two 128-entry
sample-format dispatch tables: 60 conversion and 72 mixing pointers, with null
slots for unsupported formats. Each pointer names its original routine; no
numeric code addresses or binary input are used to assemble the tables. The
consumer calls and lock range use explicit table labels. Nullable pointer data
requires complete code-pointer relocation slots for every nonzero entry and no
relocation on a null entry. These 1,024 data bytes earn no instruction credit.

The original Build renderer assembly module is restored in `src/a.s`, shared
across all releases. Its 3,457 bytes include 3,317 instruction bytes and 140
bytes of separately classified inert alignment. The `mvlineasm4` computed jump
selects fixed-stride drawing tails: all sixteen 32-byte entries are reconstructed
as instructions with symbolic branches, and their unused NOPs earn no instruction
credit. Original self-modifying instruction operands remain symbolic references
to code locations; their placeholder immediates and setup routines are preserved.
All 226 / 225 / 225 LE records match their release-specific operands and targets.

The complete `lion`, `netnow`, and `trigdat` module ranges now assemble from
symbolic source in all three releases (5,488 bytes and 297 LE records each).
`trigdat` contains the existing 383-byte `GetMyAngle` span plus the remaining
angle helpers. Its explicit `covered_sources` entry replaces that legacy span;
the legacy hash is checked inside the full module and earns no duplicate
credit. The net addition is 5,038 instruction bytes, 64 symbolic dispatch bytes,
and three alignment bytes per release. The CRC lookup now names `_crc16tab`
directly while retaining the original operand address.

Eight additional support modules (`wad`, `rgb`, `mathutil`, `file_lib`, `crc`,
`ailsfile`, `ail`, and `vinit`) add 10,345 assembled bytes in each release.
Their module address ranges come from the Watcom segment inventory; in
particular, the 1,024-byte leading region of the following `ailssa` module is
excluded from `ail`. Of these new bytes, 10,226 are instructions, 40 are
symbolic dispatch targets, and 79 are alignment. All 265 LE relocation records
per release retain their original sites, kinds, flags, targets, and pages.

A further 127 runtime units now assemble from symbolic instructions, including
formatted and file I/O, allocation, strings, time conversion, and DOS helpers.
The audio debug module is restored over its documented module range. Together
these add 39,896 / 40,932 / 39,896 instruction bytes. Unresolved runtime units,
including code mixed with alphabet, interrupt-stub, and floating-point data,
remain unregistered and receive no coverage credit.

The following `ailxdig` module starts with a 512-byte scaled MIDI pitch table.
Its three consumers index 32-bit values by MIDI note and use frequency ratios.
`tools/midi_pitch.py` generates all 128 values from twelve octave anchors,
integer octave shifts, and three preserved quantization exceptions. The
historical generator is unknown; this inferred recipe exactly reproduces the
released table in all three pinned images. No reference input is needed to
generate or assemble it. The table is separately classified as
`midi_pitch_table`, has no relocation operands, and earns no instruction credit.
Its include and the instructions are covered by the full module hash; original
code addresses and all three incoming reference operands remain unchanged.

Thirteen library/support modules are also restored: `scriplib`, `profile`,
`netbios`, `ipx`, `ailxdig`, `aistuff`, `control`, `zone`, `cache1d`, `keyboard`,
`dllload`, `ailxmidi`, and `ailss`. Their instruction spans add 50,141 / 50,141 /
50,260 bytes for US / EU / September. Original register and stack calling
sequences are preserved, without assuming that every library entry uses the
game's register ABI.

The audio libraries use long zero-displacement LEAs and no-index SIB forms
for alignment. GNU `{disp32}` and `.allow_index_reg` with `eiz*1` preserve those
encodings explicitly. The alignment checker recognizes zero displacements at
their encoded widths and requires the destination to equal the base register
with no effective index. Independent fixtures verify these encoding choices.

Short unreachable zero-filled link gaps are regenerated from the absolute code
origin and the next two-, four-, or sixteen-byte boundary. They have the distinct
`zero_alignment` attribution, are excluded from instruction coverage, and must
contain only zero bytes with exactly the minimum alignment length. Relocation
operands cannot intersect them, and full reference checks reject object-1 code
pointers targeting them. No zero-filled gap is disassembled into fake code.

Eight further complete game modules are assembled from symbolic instructions
in every release. File suffixes `_eu` and `_early` retain source differences;
identical source is shared where possible. External code and data addresses
come from named symbol bindings rather than copied instruction bytes.

| Module | US instruction bytes | EU instruction bytes | September instruction bytes |
| --- | ---: | ---: | ---: |
| Palette and fades (`light`) | 1,816 | 1,816 | 1,816 |
| View and screen settings (`view`) | 2,716 | 2,716 | 2,644 |
| Sequence/frame access and playback (`sequence`) | 4,245 | 4,245 | 4,300 |
| Movement and collision helpers (`move`) | 8,936 | 8,951 | 8,683 |
| Map display (`map`) | 2,133 | 2,133 | 2,172 |
| Input recording (`record`) | 637 | 637 | 637 |
| Save/load entry points (`save`) | 1,079 | 1,079 | 1,079 |
| Networking (`net`) | 3,755 | 3,767 | 1,758 |

The complete spans were checked against independently fingerprinted references.
A control-flow traversal from named routine entries and direct branch/call
targets reached every decoded instruction in these spans, with no unclassified
unreachable bytes.

Seventeen further modules now include explicitly reconstructed dispatch tables:
`lighting`, `runlist`, `anubis`, `spider`, `mummy`, `grenade`, `snake`, `fish`,
`bubbles`, `lavadude`, `scorp`, `rex`, `set`, `queen`, `roach`, `wasp`, and `rat`.
Their three release variants add 61,391 / 61,391 / 61,381 instruction bytes
respectively. Each release also regenerates 772 bytes of embedded code-pointer
tables. Retail variants contain 22 bytes of inert alignment instructions;
September contains 17. Tables and alignment are excluded from the instruction
coverage figures above.

Dispatch entries are `.long` expressions naming the destination labels, not
numeric instruction/data dumps. They were identified from indirect dispatch
consumers and LE object-1 pointer records; their targets seed the control-flow
traversal. Every remaining byte is a reachable instruction or a classified
alignment instruction. Alignment MOVs must preserve their register and LEAs
must compute the unchanged address; the source check rejects non-inert forms.
Relocation operands cannot intersect alignment or partially overlap a dispatch
slot, so load-time fixups cannot invalidate the inert-byte classification.
The ordinary relocation checks also cover every generated table pointer.

Another seventeen complete modules are restored: `gun`, `bullet`, `config`,
`mono`, `anims`, `items`, `paul`, `cdrom`, `stream`, `timer`, `ruins`, `player`,
`switch`, `object`, `sound`, `status`, and `serial`. Their instruction spans
add 94,875 / 95,159 / 90,824 bytes for US / EU / September respectively.
Total embedded dispatch data is now 1,360 / 1,360 / 1,376 bytes, and total
alignment is 35 / 37 / 33 bytes. Both remain excluded from instruction coverage.

GNU `{load}` also preserves the general ModRM accumulator form used by object,
sound, and status code. Serial uses an adjacent standalone `data16` prefix
where operand-size must precede a GS override. The following instruction uses
32-bit source spelling to avoid an extra automatically generated prefix; the
CPU operation remains the original 16-bit partial-register load. Prefix order
and the accumulator form have independent assembler regression fixtures.

CD audio uses the legacy-prefix NASM backend described above, which resolves
its operand-size/segment-prefix order without instruction-byte patches.

Module relocation descriptors now include the LE record's page index. A
four-byte operand crossing a page boundary can have a record on both pages:
September's map module has 71 operand sites and 72 records. Both are retained
and compared, including kind, flags, object, and target. Missing replicas,
unrelated pages, conflicting targets, and duplicate records are rejected.

The September input module (`src/input_early.asm`) adds 2,288 instruction
bytes, from `PushInput_` through `WaitAnyKey_`. It includes stack management,
local and network input, `SyncUp_`, player logoff, update dispatch, and key
waits. External calls and data references use named Watcom symbols with
release-specific address bindings. Its 115 LE relocation sites, record
kinds/flags, target objects, and generated target operands are pinned and
checked against the reference during a full rebuild. The loader now obtains
its layout and relocation order from the typed source catalog described above.

Both retail input modules now use the shared `src/input_retail.s`, adding
1,175 instruction bytes and 77 checked LE relocations per release. GNU
assembler's explicit `{load}` selector preserves the alternate register-copy
encodings in the string-copy sequences. `{noimm8s}` preserves full immediate
operands. The logoff message address is a named release binding. All code is
assembled and linked from symbolic instructions; the GNU path reads no game
reference and performs no instruction-byte patches. See the
[toolchain provenance](GNU-TOOLCHAIN.md) for pinned tools and source links.

The assembly-first milestone remains incomplete, and production C conversion
has not begun.

[PCExhumed source](https://github.com/NBlood/NBlood/tree/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src)

The originals use three LE objects with 4 KiB pages. The serializer
regenerates the header, object and page tables, and name area. It writes
20,378, 20,479, and 20,049 fixup records respectively. The target offsets
come from the stored operands, checked against the source relocation catalog.
Each image also has one selector-only fixup whose record has no offset. The
source-generated Watcom debug trailer supplies module names and original
addresses for the verified spans and library bindings.
[Watcom debug format](https://github.com/open-watcom/open-watcom-v2/blob/master/bld/watcom/h/wdbginfo.h)

Fate-RE supplied the shared stub and the basis for `initksqrt`. EPB-RE
supplied the OMF decoders and the three-object LE packing pattern. Deer-RE
supplied the OMF archive traversal and library-linking approach. Lot7P-RE
supplied the reference-assisted verification model.
[Fate-RE](https://github.com/fgsfds/Fate-RE) Â·
[EPB-RE](https://github.com/fgsfds/EPB-RE) Â·
[Deer-RE](https://github.com/fgsfds/Deer-RE) Â·
[Lot7P-RE](https://github.com/fgsfds/Lot7P-RE)

Gameplay was not verified. The DOSBox `-HELP` smoke test stalled on
the original US retail executable with the minimal test files.

AILA timer/vector fields and original OMF allocations add 2,992 source bytes per target.
The GTL prefix, twenty file-name slots and sixteen cinema palette pointers
add 272 more. The AILA allocation includes two reserved dwords, 2,048 bytes
of private linker-filled reserve and two alignment bytes; no USE32 stack
lower bound or recovered SDK declaration is claimed. See
[storage bounds and relocation evidence](AILA-STORAGE.md).

Timezone calendar records, zone-name buffers and pointers add 154 / 158 / 154
data bytes. Cinematic level/failure selectors add 80 per target and the seven
item sequence offsets add 14. EU variants and unproved tails remain explicit.
See [timezone and selector evidence](TIMEZONE-SCENE-DATA.md).

Complete zone, WAD and script diagnostics/formats add 1,653 text bytes per
target. Eight null zone pointers and three script-state dwords add 44 more.
Inter-field gaps and the bounded IWAD comparison remain excluded. See
[diagnostic operands and state bounds](DIAGNOSTICS-STATE-DATA.md).

A further 66 complete ASCIIZ operands add 673 data bytes per target. Six
four-character WAD/WAVE/XMIDI comparisons add 24, with no terminators or
following bytes claimed. See [literal and fixed-width signature evidence](REMAINING-LITERALS.md).

Five subsystem state groups add 41 data bytes per target. Release-specific
text adds 8 / 13 / 894 bytes, including September's active debug formats and
changed movie path. See [state bounds and version-specific consumers](VARIANT-STATE-DATA.md).

Published Anubis, Queen and Lion action records add 208 data bytes per target.
Matched debug call paths add 13 / 13 / 4 ASCIIZ bytes, excluding already-covered
September counterparts. See [actor fields and debug corroboration](ACTOR-DEBUG-DATA.md).

Nine further published actor action tables add 296 data bytes per target,
bringing the actor records in this batch to 504. Rex, Set and Mummy tails
remain excluded. See [actor record bounds](ACTOR-DEBUG-DATA.md).

Generated calendar name/day tables add 109 data bytes per target. Five
status defaults and two score caches add 58. The asctime tail and animation
BSS remain excluded. See [calendar and status declarations](CALENDAR-STATUS-DATA.md).

The structured TIMB template and named actor defaults add 38 data bytes
per target. Floating state, binary64 constants and callbacks add 186 / 190 / 186,
with exact pointer descriptors and the DOS save-area layout preserved. See
[timbre/actor declarations](TIMBRE-ACTOR-DEFAULTS.md) and
[floating-runtime fields](FLOAT-RUNTIME-DATA.md).

The nine published lava action records add 36 data bytes per target.
Historical Watcom OMF segment extents and linker rules establish six more
bytes of minimal DWORD alignment after the floating-runtime contributions.
No instruction credit is added. See [lava records](LAVA-ACTION-DATA.md) and
[runtime alignment](WATCOM-DATA-ALIGNMENT.md).

Stored startup and emulator globals add 138 named data bytes plus six alignment
bytes per target, preserving the original NO87 word and exception callback.
The published EGA palette and weight-table flag add 52 more data bytes. See
[DOS state](DOS-RUNTIME-STATE-DATA.md) and [EGA fields](EGA-PALETTE-DATA.md).

Named library globals, exit pointers and DOS errno rows add 80 data bytes per
target. Twelve gradient-file pointers and three tint defaults add 60 more.
The source preserves historical defaults, aliases and exact pointer descriptors.
See [library fields](WATCOM-LIBRARY-FIELDS.md) and
[gradient/tint fields](LIGHT-PALETTE-DATA.md).

Math tokens/constants and EU diagnostics/pointers add 16 / 399 / 16 bytes,
including two EU alignment bytes and excluding the separately covered separator.
Object arrays and counters add 30 / 30 / 22, preserving the shorter September
layout and original DOS dword slide count. See [math fields](MATH-RUNTIME-DATA.md)
and [object fields](OBJECT-INITIAL-DATA.md).

Two scanner masks and a saved stack selector add 18 data bytes per target.
Named runtime defaults and their five alignment bytes add 24; the hexadecimal
alphabet pointer and generated radix-place table add 36. See
[runtime field evidence](RUNTIME-FIELDS-DATA.md).

Miles identifiers, configuration paths, exact error copies and separate format
fields add 619 data bytes per target. Two retail object function-local statics
add six more for US and EU; the September tail remains excluded. See
[Miles consumers](MILES-PROTOCOL-DATA.md) and
[retail local state](OBJECT-PRIVATE-STATE.md).

File/utility error inputs, a path separator and a shutdown reentry flag add
266 data bytes per target. Seven named input globals add 26 more, preserving
the two unused neighboring holes. See [file/input evidence](FILE-INPUT-DATA.md).

Engine scalars, indirect cache-lock bytes, named network state and retry words
add 91 / 91 / 81 data bytes. Independently bounded keyboard CONST linker fill
adds two alignment bytes per target. See [engine/network fields](ENGINE-NETWORK-DATA.md)
and [keyboard contribution boundaries](KEYBOARD-CONST-ALIGNMENT.md).

Named scalar defaults, lighting/recording/dispatch fields, Paul state and cursor,
symbolic callbacks, version text and mixer state add 434 / 434 / 424 data bytes.
See [initialized state and pointer evidence](STATE-DEFAULTS.md).

Session-state fields add thirteen data bytes per target. The EU CD diagnostic
adds 29 and three September input formats add 169, for totals of 13 / 42 / 182.
See [session and diagnostic evidence](SESSION-TEXT-DATA.md).

The consumed serpent-camera title adds 22 complete text bytes per release.
Its first-NUL extent follows the original DrawStatus_/printext_ path; the
two following CONST bytes remain excluded. See
[session and text fields](SESSION-TEXT-DATA.md).

Player expiry and deity-mode strings add 7 / 7 / 128 data bytes. Original
PlayAlert_/StatusMessage_ and sprintf_ consumers establish the complete NUL
terminated fields. Retail uppercase notices remain previously counted, and
the final September player CONST byte remains excluded. See
[player status text](SESSION-TEXT-DATA.md).

Slip-mode ON/OFF fields and September network, serial and switch diagnostics
add 7 / 7 / 140 data bytes. The serial contact field is a separate placement
of an existing proved initializer; its MonoOut_ ABI mismatch remains documented.
All unrelated tail and padding gaps remain excluded. See
[session and diagnostic fields](SESSION-TEXT-DATA.md).

Torch suffixes, the September torch prefix and its CD marker path add
8 / 8 / 33 data bytes. Exact fixed copies and original NUL loops establish
their extents; adjacent tails remain excluded. See
[torch and CD text](SESSION-TEXT-DATA.md).

Miles indentation text, its reported version and the IRQ INI key add eleven
data bytes per release. Original fprintf_ and bounded strnicmp_ consumers
establish the fields; the indentation byte is named explicitly. See
[Miles debug text](SESSION-TEXT-DATA.md).

Five archived CONST contribution ends add eight bytes of minimal DWORD
alignment per release. Their registered terminal literals, original OMF
extents, following DWORD declarations and original boundaries agree.
Interior literal tails remain excluded. See
[archived contribution alignment](ARCHIVED-CONST-ALIGNMENT.md).

The [historical binary and source-port review](HISTORICAL-PORT-REVIEW.md)
checks eight DOS executables, eleven pinned source repositories and 109 relevant
GDX file revisions. It adds no accepted bytes: port indexing, removed unused
declarations and replacement MACT code do not establish the remaining target
fields or compiler residue.
