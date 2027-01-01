# C restoration progress

## Measured coverage

Each [README](../README.md#restoration) column divides the counts below by
the instruction bytes in that executable. The columns cover the US retail
`PS.EXE`, EU retail `EX.EXE` and modified September 24, 1996 `PS.EXE` builds.

| Measure | PowerSlave US | Exhumed EU | PowerSlave Sep 24 |
| --- | ---: | ---: | ---: |
| Instruction bytes | 446,883 | 451,137 | 441,724 |
| Restored C | 169,113 | 176,056 | 166,498 |
| ASM to reconstruct | 262,070 | 259,335 | 259,526 |
| ASM to keep | 15,700 | 15,746 | 15,700 |
| WMAKE / WLINK | 139,697 | 140,724 | 138,490 |
| Precompiled code | 0 | 0 | 0 |

Across all 1,339,744 instruction bytes, **61.809% remains in assembly**
including inline code. The retained assembly total includes 1,404 inline bytes in
each PowerSlave release and 1,450 in Exhumed.
The [independent build](INDEPENDENT-BUILD.md) uses assembly throughout
and consumes no precompiled code.

WMAKE / WLINK measures the overlapping share verified by the [forty-nine
native targets](../experiments/conventional/README.md).
The native relocation counts are 6,416 for US retail, 6,440 for Exhumed
and 6,310 for September. [CD audio](#cd-audio), [packet handling](#input-and-packet-handling)
and the [HUD](#inventory-and-status) each have a separate program for
every release. The actor, bubble, calendar,
creature, engine, event, file, flight, grenade, map, object, spawn, stream
and text programs each cover two profiles.
Shared modules count once per release, including the five MACT modules in
the [settings tests](../experiments/conventional/README.md#dos-settings)
and the XMIDI driver in the [audio tests](#miles-audio-tracing).
Of the 418,911 bytes across the releases, 404,660 also count toward C.
The 14,251 remaining bytes comprise 9,951 bytes of retained Build
rasterizer assembly, 639 bytes of HMI interrupt helpers,
2,868 inline engine bytes, 366 inline map bytes, 213 bytes of DOS file services,
90 inline bytes from fish bites and mummy revival, 54 inline bytes from radial
damage, 18 inline bytes from the ammunition counter, 44 bytes of DOS clock access,
six bytes from Watcom stack allocations and the two-byte Exhumed video
interrupt.
The test drivers and precompiled runtime receive no credit. The complete
builds still use the assembly versions.

### What counts

- Sum the instruction counts from [assembly coverage](../tools/restoration_coverage.py)
  for the primary LE object, the real-mode handler in object 2 (140 bytes) and
  the DOS stub (9,376 bytes) in each file. Object 3 contributes only data.
  Exclude embedded data, declared alignment, loader records and debug metadata.
- For C, resolve each [registered unit](../tools/inputs/c-units.json) by
  release. Use the full span for a whole unit and the selected public symbol
  through the next public or module end for a function. Take the union within
  each file, remove [module data ranges](../tools/source_modules.py) and count
  only verified instructions. Count aliases once. Inline instructions stay
  in assembly. Precompiled code stays in the denominator and earns no C credit.
- The current retention plan covers the six original `.asm` modules in the
  [Watcom debug records](../tools/inputs/debug-metadata.json) (`a`, `aila`,
  `ailssa`, `bimo`, `joystick`, `netasm`, 13,541 primary-object instruction
  bytes), the real-mode `bimo` handler (140), Watcom `cstrt386` and BEGTEXT
  (607), the DOS BEGTEXT and DOSSEG markers (8), and the
  [measured inline helpers](#inline-assembly). Treat the remaining
  assembly as candidates until evidence supports keeping another range.
- Count [conventional linking](RESTORATION-WORKFLOW.md#historical-linking)
  only for placements verified from a real WLINK output. The optional library
  comparison and the Python OMF verifier give no WLINK credit.

### Comparing the C verifier

The [C verifier](../tools/c_restoration.py) lists 153 units. It checks
145 for each PowerSlave build and 152 for Exhumed. In all three releases,
98 match as whole CODE modules. The retail input modules, September network
and movie modules and both PowerSlave `strtod` modules also match in full.
Exhumed additionally matches complete `prtf`, `efgfmt`, `gtctm`, `mktime`
and eight more [floating-point units](#floating-point-runtime). That gives
100 / 110 / 101 whole modules in US / EU / September order.
Other coverage uses selected public functions, which can vary by release.

| Release | Matched span bytes | Primary CODE object | Matched instructions |
| --- | ---: | ---: | ---: |
| PowerSlave US retail | 171,516 | 445,051 | 169,113 |
| Exhumed EU retail | 178,505 | 449,309 | 176,056 |
| September 24 modified | 168,882 | 439,915 | 166,498 |

The verifier counts the union of the matched spans. The retail spans include
999 bytes of tables or alignment. September includes 980. The [inline counts](#inline-assembly)
vary by release. The README excludes both from C credit and includes
instructions outside the primary CODE object in its denominator. Recompute
the intersections when registrations change. Keep compiler hashes and per-unit
flags in the [manifest](../tools/inputs/c-units.json).

## C data references

The [literal resolver](../tools/c_literals.py) uses the actual OMF
`CONST` bytes including each terminating NUL. It resolves strings within the
calling module's DGROUP contributions. For repeated diagnostics within
one module, the verifier checks the complete ordered set of strings and
every referenced offset before distinguishing the copies. It also preserves the September
disc filename and the single-byte DOS indentation character. Alignment
residue after strings is outside this measure.

The C sources now supply the save names, network options, diagnostics
and driver strings previously masked by 323 manual offset entries.
The [storage check](../tools/c_storage.py) also covers complete
initialized and zero-filled contributions. The [unit manifest](../tools/inputs/c-units.json)
identifies these modules with `verify_storage`, including `control` and
the MACT file, archive, script and allocation modules.
It compares every public data offset and checks initializers against the source catalog.
The [numeric link](../experiments/conventional/README.md#what-matches)
now includes the initial random seeds and the full 8 KiB Q16 sine table.
Data carries no instruction credit. Unregistered functions in other
modules can still contain provisional code and data.

## Watcom runtime

Fourteen complete modules adapt [Deer-RE's runtime](https://github.com/fgsfds/Deer-RE/tree/3ce42f6a4709e7e8ca955755d93114509812e6b9/src/runtime)
and its [earlier source references](https://github.com/fgsfds/Deer-RE/blob/3ce42f6a4709e7e8ca955755d93114509812e6b9/src/runtime/README.md).
Watcom 10.0 GA with `/5r /s /ox /ms /r /zp1 /bt=dos` reproduces 674
instruction bytes in US retail and September, and 668 in Exhumed. This
profile identifies a way to reproduce the objects. The original runtime
compiler version remains uncertain.

- [Stream flags](../src/c/chktty.c), [string formatting](../src/c/vsprintf.c)
  and [environment setup](../src/c/setenvp.c) retain the one-byte packing
  and the DOS calling conventions. The private formatter callback is
  distinct from the routine of the same name in `sprintf`.
- [Error messages](../src/c/strerror.c) include 317 bytes of strings and a
  68-byte table. The verifier checks the inclusive last error number and
  all 16 pointers against both OMF fixups and the LE loader. [Error
  setters](../src/c/seterrno.c) include a floating-point exception callback
  only in the two PowerSlave releases.
- [The random generator](../src/c/rand.c) keeps the seed and its accessor
  private. [Allocation size](../src/c/nmsize.c) and both case conversions
  ([lower](../src/c/tolower.c), [upper](../src/c/toupper.c)) share entry
  addresses with their forwarding names. Each pair counts once.
- [Bounded string copy](../src/c/strncpy.c), [integer minimum](../src/c/min.c),
  [binary exponent extraction](../src/c/frexp.c), [decimal input](../src/c/cnvs2d.c)
  and [floating-point handler setup](../src/c/setefg.c) complete this group.

### Formatted output and scanning

Eight more runtime modules adapt [Deer-RE's formatter](https://github.com/fgsfds/Deer-RE/tree/0562f2d1766b54ad86fb8bebcc0ced35c2c14602/src/runtime)
and [scanner](https://github.com/fgsfds/Deer-RE/tree/a705c9563efcd638741960ae2799c5fa76dfcb5e/src/runtime).
The [runtime notes](https://github.com/fgsfds/Deer-RE/blob/a705c9563efcd638741960ae2799c5fa76dfcb5e/src/runtime/README.md)
trace the earlier Fate-RE and Open Watcom references. The counts below
exclude the existing 40-byte `vsprintf` match.

| Verified C | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| [printf](../src/c/printf.c), [fprintf](../src/c/fprintf.c) and [stream writer](../src/c/fprtf.c) | 217 | 211 |
| [String writer](../src/c/sprintf.c) | 67 | 67 |
| [Formatting engine](../src/c/prtf.c) and [floating output](../src/c/efgfmt.c) | 1,054 | 3,201 |
| [Scanner](../src/c/scnf.c) and [string input](../src/c/sscanf.c) | 246 | 2,703 |
| **Instruction bytes** | **1,584** | **6,182** |
| Verified code relocation records | 4 | 21 |

All three releases use a 28-byte [output state](../src/c/rtput.h) and
a 20-byte [input state](../src/c/rtscan.h). EU promotes byte comparisons
and calls private input helpers. The PowerSlave variants use direct
callbacks. The scanner's eight-byte character mask passes the full
storage check. Both memory writers have a private `mem_putc` at offset
zero in their own modules. Empty register constraints and the segmented
return declaration emit no inline instruction bytes.

Both PowerSlave builds prepare the conversion buffer, formatter state
and fallback string in that order. Loading the state before each padding
character also matters. The 641-byte output driver and the complete
string writer now match. The conversion body is still partial.

### Floating-point runtime

The [Deer runtime](https://github.com/fgsfds/Deer-RE/tree/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/runtime)
and its [compiler rules](https://github.com/fgsfds/Deer-RE/blob/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/conventional/runtime.mak)
provided the starting point for the math functions. The
[Lot7P decimal parser](https://github.com/fgsfds/Lot7P-RE/blob/98dcca6d838cbfe82de840c81af8dd7f3046e9ea/src/c/parse_floating_text.c)
and [x87 return convention](https://github.com/fgsfds/Lot7P-RE/blob/98dcca6d838cbfe82de840c81af8dd7f3046e9ea/src/c/floating_power_stack.c)
helped recover the input conversion and sign handling. Each entry below
counts C instructions after the OMF code, target and fixup checks.

| Source group | US | EU | September |
| --- | ---: | ---: | ---: |
| `scale` | 296 | 350 | 296 |
| `nan_inf` and `floor` | 192 | 206 | 192 |
| `strtod` | 425 | 0 | 425 |
| `ftos` | 212 | 968 | 212 |
| `leadzero`, `cvt` | 0 | 534 | 0 |
| `log87e`, `matherr`, `math2err`, `_matherr` | 0 | 417 | 0 |
| Total | 1,125 | 2,475 | 1,125 |

- The PowerSlave [scaler](../src/c/scale.c) divides directly. In Exhumed
  the [10.0b profile](RESTORATION-WORKFLOW.md#compiler-environment) checks the low bit
  of `___chipbug` before two x87 divisions and calls `__fdiv_m64` when set.
  Native loader references rise from nine to thirteen. All three objects
  reproduce the 32 bytes of binary64 limits.
- [PowerSlave input](../src/c/strtod.c) accepts D and E exponents in either
  case and bounds the adjusted exponent at -325 and 308. Exhumed accepts
  E/e and includes the significant digit count in range checks. Its parser
  is still open. PowerSlave [output](../src/c/ftos.c) covers only
  `_SetMaxPrec_`, `DoFFormat_` and `AdjField_`. Exhumed matches the whole unit.
- Storage checks cover the infinity and NaN labels, initial precision 17
  and the 23 math names with their pointer table. Binary64 `CONST`
  references require the exact scalar, owning module, verified storage base
  and zero addend. `floor` and `leadzero` each use their own -1.0.
  [Callback handling](../src/c/_matherr.c) earns CODE credit only. Its
  external callback storage and redirected constants remain separate.

### Integer conversion and strings

Ten whole CODE modules also link in [two isolated libraries](../experiments/conventional/README.md#integer-conversion-and-strings).
The [Deer-RE runtime](https://github.com/fgsfds/Deer-RE/tree/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/runtime)
provided the starting point. The PowerSlave long formatter uses the
[stack return slot from Fate-RE](https://github.com/fgsfds/Fate-RE/blob/654f092128926177df3c775d2819497e8c0e6b63/src/runtime/ltoa.c).
[EPB-RE's comparison routine](https://github.com/fgsfds/EPB-RE/blob/57f273ec782f058ff70444af1ceb14c9e78dae83/src/runtime/stricmp.c)
shows how Watcom folds a forwarding function onto its destination. The
three names for case-insensitive comparison and both signed formatter
aliases match their original public offsets.

| C instructions | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| [Decimal parsing](../src/c/rtparse.h), `atoi` and `atol` | 174 | 218 |
| [Int formatting](../src/c/itoa.c) | 101 | 101 |
| [Long formatting](../src/c/ltoa.c) | 100 | 101 |
| [Case-insensitive comparison](../src/c/stricmp.c) | 57 | 71 |
| [Length](../src/c/strlen.c) and [bounded comparison](../src/c/strncmp.c) | 66 | 66 |
| [Bounded copy](../src/c/strncpy.c) | 37 | 37 |
| [Delimiter map](../src/c/bits.c) and [tokenization](../src/c/strtok.c) | 211 | 211 |
| **Total** | **746** | **805** |

PowerSlave tests classification bytes directly. Exhumed widens the results
before testing them. Both formatters keep a private [37-byte digit alphabet](../src/c/rtdigits.h)
in CODE. The verifier compares each table and its CS-relative reference
but excludes the 74 data bytes per release from instruction totals.
The delimiter map uses an eight-byte bit table. The tokenizer keeps one
private continuation pointer. Both storage contributions match in full.

### Calendar and time

The [calendar routines](../src/c/rttime.h) adapt [Deer-RE's Watcom runtime](https://github.com/fgsfds/Deer-RE/tree/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime).
All three releases use a 36-byte calendar record. The [UTC conversion](../src/c/gmtime.c)
and [calendar formatter](../src/c/asctime.c) match in full. The formatter
indexes a fixed 57-byte table of month and weekday initials. The table
check excludes three alignment bytes and does not count the private
result buffer as verified storage.

| Verified instructions | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| Calendar formatter | 327 | 331 |
| UTC conversion | 318 | 320 |
| [Local time](../src/c/localtim.c) | 94 | 94 |
| [Calendar rules](../src/c/timeutil.c) | 1,067 | 1,095 |
| [Time zone parser](../src/c/tzset.c) | 721 | 976 |
| [Time query](../src/c/time.c) | 45 | 47 |
| [DOS clock](../src/c/gtctm.c) | — | 195 |
| [Calendar normalization](../src/c/mktime.c) | — | 340 |
| **Instruction bytes** | **2,572** | **3,398** |
| **C instruction bytes** | **2,572** | **3,354** |
| Verified code relocation records | 43 | 67 |

The last four routines adapt [Deer-RE's later runtime](https://github.com/fgsfds/Deer-RE/tree/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/runtime).
Only Exhumed matches the clock reader and normalization code. Its two
date reads bracket the time query to detect midnight. The DOS calls and
register packing account for 44 inline bytes. The other releases retain
their original assembly for both routines.

The parser checks cover 154 writable bytes in each PowerSlave build and
158 in Exhumed, including both pointers to the private 31-byte name buffers.
Their two data relocations are outside the code counts. PowerSlave keeps
the end transition as parsed and defaults to 02:00. Exhumed subtracts the
daylight offset, defaults to 01:00 and maintains a cache flag.

The PowerSlave builds compare the day numbers of both daylight saving
boundaries. Exhumed compares their months first. PowerSlave preserves the
output pointer in ESI across `tzset` and keeps the end week in a local.
Both [standalone library tests](../experiments/conventional/timetest.c)
exercise the complete conversion and daylight routines.

The Watcom 10.0a compiler with the same 10.0 GA headers and flags
reproduced the original local-time register difference and missed the
same daylight code. It also lost the US calendar formatter and both
profiles of the stream writer. The 46 matched Build routines passed
with either compiler. Keep 10.0 GA as the baseline for these modules.

### File streams

Five complete modules adapt [Deer-RE's stream code](https://github.com/fgsfds/Deer-RE/tree/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime)
and its [Fate-RE references](https://github.com/fgsfds/Deer-RE/blob/15ef119a379932381b372a26255f04e2b3c2586d/src/runtime/README.md).
The [stream table](../src/c/rtstream.h) holds 20 packed, 26-byte entries,
including five standard streams. Closed streams can be reused. Once the
table fills, the allocator places the stream after its eight-byte list node.

| Verified C | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| [Open and reopen](../src/c/fopen.c) | 557 | 642 |
| [Close and remove temporary files](../src/c/fclose.c) | 322 | 323 |
| [Flush open streams](../src/c/flushall.c) | 52 | 52 |
| [Shutdown](../src/c/ioexit.c) | 99 | 105 |
| [Allocate and recycle](../src/c/allocfp.c) | 255 | 253 |
| **Instruction bytes** | **1,285** | **1,375** |
| Verified code relocation records | 22 | 22 |

Exhumed validates the mode before allocating or closing a stream and
passes the flags to a five-argument open helper. PowerSlave parses the
mode inside the four-argument helper. Exhumed also closes temporary
files in the standard slots on shutdown. The counts exclude the linker
padding after the close module in each release.

### DOS descriptors and buffered input

Fifteen full translation units adapt [Deer-RE's DOS runtime](https://github.com/fgsfds/Deer-RE/tree/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/runtime)
and its [Fate-RE sources](https://github.com/fgsfds/Deer-RE/blob/1a00eddddc0f5f2791ec8e26519231eec9e100ce/src/runtime/README.md).
The [mode table](../src/c/iomode.c) has 20 four-byte entries, an initial
count and a pointer to the array. Its 88 initialized bytes include a data
relocation. They receive no instruction credit.

| Modules | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| `iomode`, `accss`, `isatt` | 195 | 204 |
| `lseek`, `filelen`, `tell` | 143 | 145 |
| `qread`, `close`, `_clse`, `remove`, `unlnk` | 122 | 127 |
| `ioalloc`, `ftell`, `fgets`, `vprintf` | 289 | 289 |
| **Instruction bytes** | **749** | **765** |
| Inline assembly | 71 | 71 |
| **C instruction bytes** | **678** | **694** |
| Verified code relocation records | 6 | 6 |

Watcom folds the [access](../src/c/accss.c) and [seek](../src/c/lseek.c)
entry pairs. Each pair gets credit once. PowerSlave passes the seek origin
in a full register. Exhumed replaces only AL in the handle register.
Writing AH through a union keeps service selection in C in both cases.
The interrupt, position stores and carry transfer remain inline.

[Line input](../src/c/fgets.c) requires a buffer length of at least two.
The direct AIL caller passes 80 in [US](../src/ail.s), [EU](../src/ail_eu.s)
and [September](../src/ail_early.s). The [DOS tests](../experiments/conventional/fdtest.c)
also cover an exact two-byte buffer, binary EOF markers, a descriptor
past 64 KiB and restoration of the cursor after a file length query.

### Runtime initialization and exit

The [startup code](../src/c/initargv.c) combines [Deer-RE's runtime](https://github.com/fgsfds/Deer-RE/tree/e6ace45a595e4212fcb65061ca8557833d06dceb/src/runtime)
with the register constraints in [Fate-RE's argument initializer](https://github.com/fgsfds/Fate-RE/blob/1253732fa8fba609f376518e8ff558fc137a8306/src/runtime/initialize_arguments.c).
The parser first counts arguments, then edits a copy of the command line
and stores the pointers immediately after it. Exhumed promotes the
characters before comparing them. PowerSlave compares bytes directly.

| Complete module | US and September, each | Exhumed EU |
| --- | ---: | ---: |
| [Arguments and token parsing](../src/c/initargv.c) | 422 | 436 |
| [Standard stream initialization](../src/c/initfile.c) | 120 | 119 |
| [Environment lookup](../src/c/getenv.c) | 90 | 97 |
| [Exit hooks](../src/c/exit.c) | 47 | 47 |
| **Instruction bytes** | **679** | **699** |
| Verified code relocation records | 26 | 26 |

The argument module ends one byte before the next aligned contribution.
The two empty exit hooks share a return instruction. The [storage check](../tools/c_storage.py)
distinguishes them by OMF scope, owner and symbolic destination. It checks all
three initialized pointers per release against the [typed fields](../tools/watcom_library_data.py),
the LE records and the complete field digest.

## Setup and configuration

All 15 [configuration routines](../src/c/config.c) match as a single unit.
Each retail build has 2,728 instruction bytes and 136 LE sites. September
has 2,623 bytes and 129 sites, with part of the setup reader placed after
the button reader. The storage checks cover all 170 pointers in the
[six default tables](POINTER-BANKS.md), the [128-byte filename](SETUP-ERRNO-DATA.md),
the strings and the 48-byte uninitialized state. Retail also has an
initialized sensitivity of 32, reset to 8 by the defaults routine.

The file chooser and key reader adapt the [3D Realms configuration code](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/game/config.c)
under [GPL version 2 or later](../licenses/GPL-2.0.txt).
The DOS menu assumes at most 20 configuration files. Use trusted original
setup files. Both controller branches call the joystick defaults routine
before applying overrides. September stores the port speed in a word and
uses three extra weapon keys in place of the retail mouse options.

## MACT controls

The [control module](../src/c/control.c) matches 31 of 32 entries in each
release, covering 3,467 instruction bytes and 131 distinct LE sites.
Exhumed has one extra record for a page crossing. The complete storage
check covers four strings, the four initialized options and 700 bytes
of BSS. The [numerical target](../src/c/ctstate.c) uses the same
[option definitions](../src/c/control.h) without linking the input code.
The [device button reader](C-RESTORATION-ATTEMPTS.md#device-buttons)
remains in assembly.

The input sequence and joystick calling convention adapt
[Deer-RE's controller](https://github.com/fgsfds/Deer-RE/blob/7ac622963753e856c93d38034a12d5ec0905941d/src/mact/control.c)
and [3D Realms' public interface](https://github.com/fgsfds/Deer-RE/blob/7ac622963753e856c93d38034a12d5ec0905941d/src/mact/control.h).
PowerSlave uses two 16-bit calibration sets, six motion axes, 16 device
buttons and 64 one-byte flags. The [hardware loop](../src/joystick.s)
preserves EBP and the flags. Its clobber declaration and the AX identity
for a low-side joystick sample emit no instructions. Keeping both signed
mouse deltas as local words also preserves Watcom's out-of-line mouse
movement call.

## MACT WAD archive reader

All 17 [archive functions](../src/c/wad.c) match in one 1,883-byte
object per release. The 1,861 instruction bytes include two inline
bytes from Watcom's `alloca`. All 68 LE sites match. WLINK supplies
the five following zeros. The object has 20 aligned strings, including
a [four-byte signature and its terminator](../tools/wad_record_retention.py),
and four BSS globals. Defining the numbered cache routine before the
name wrapper lets Watcom share its cache-hit path and fall through
from the name lookup into the numbered entry.

The directory reader adapts [Apogee's released W_WAD.C](https://github.com/dos-games/vanilla-rott/blob/9906a9da85a19ec1486fce72fe1a6bc9483b4804/rott/w_wad.c).
The forward name lookup also follows [the Duke 3D 1.3D MACT reconstruction](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/wad/WAD.C).
See the [GPL terms](../licenses/GPL-2.0.txt). PowerSlave uses 16-byte
directory records and 20-byte in-memory entries. It uppercases a bounded
eight-character key and returns the first matching entry.

This is historical DOS behavior for trusted inputs. The cache saves
a two-byte checksum immediately past the requested data and rechecks it
every twenty hits. That write can overlap the next block header. The
isolated test uses an otherwise empty zone and leaves a free block after
the lump. It also tests the single-file path without a game archive.

## MACT zone allocator

All 21 [zone routines](../src/c/zone.c) match as one object in every release.
The 1,990 CODE bytes contain 1,966 instruction bytes and 34 relocation
sites. The ten bytes to the next paragraph belong to the linker.
The verifier checks all 29 diagnostic strings in the 1,207-byte CONST
contribution, the eight near pointers in DATA and the 52-byte DPMI
buffer in BSS. The [separate archive evidence](ARCHIVED-CONST-ALIGNMENT.md)
identifies the final byte of CONST alignment.

The allocation, owner tracking and diagnostics adapt
[Deer-RE's MACT zone code](https://github.com/fgsfds/Deer-RE/blob/eb00facfdbf96faa5565f9b8fade221dfecd4078/src/mact/zone.c)
under the [Apogee terms](../licenses/GPL-2.0.txt). PowerSlave uses one
circular list, a rover, 24-byte blocks and a 32-byte zone header.
The allocator splits when more than 64 bytes remain. It can discard a
block tagged 100 or higher and clear its owner's pointer. `Z_ZoneFree`
returns the size of the largest available block, including the header.

Adding `/oe=25` to the MACT profile expands `Z_ClearZone` inside `Z_AllocateZone`
and `Z_FreeZone` while retaining its public entry. A threshold of 20 left
two calls. The matching threshold is a build choice, with no claim about
the original command line. `Z_Realloc` preserves the DOS copy length,
which includes the header and can exceed the payload. The standalone
driver avoids that path.

## MACT keyboard and random numbers

All 13 entries of the [keyboard module](../src/c/keyboard.c) match,
including the private interrupt handler. Each release has 979 verified
C instruction bytes and 79 CODE relocation sites. The keypad test and
the final prefix clear both use EBX. The empty register identity emits
no instructions. The [standalone controls build](../experiments/conventional/README.md#mact-keyboard-and-controls)
links the complete handler without installing it.

The [keyboard interface](../src/c/keyboard.h) uses byte scan codes.
The 106 name pointers share 102 distinct literals, including five references
to the same `N/A`. The [storage check](../tools/c_storage.py) verifies all
106 OMF targets and the LE records, the [character maps](KEYBOARD-DATA.md),
the remaining initialized fields and 405 BSS bytes. WLINK aligns the next
module after the final byte-sized scan code. The original compiler's
[header residue](KEYBOARD-HEADER-RETENTION.md) between names and the two
bytes of [compiler residue](COMPILER-BUFFER-MODEL.md) after the Pause
sequence remain separate from the C data. The exact build preserves them.

The event logic adapts [Deer-RE's keyboard module](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/keyboard.c).
The DOS interrupt sequence follows the [Apogee ISR source](../tools/inputs/apogee-keyboard/rott_isr.c).
The sources retain the Apogee notice and [GPL terms](../licenses/GPL-2.0.txt).

All six [MACT random functions](../src/c/mactrand.c) match together,
including the two seed reads, independent cursors and all ten code
relocations. The compiler emits 220 instruction bytes and seven alignment
bytes. The [published table](APOGEE-RANDOM.md) supplies the 2,048 entries
directly. The four-byte game cursor lives in BSS. The initialized sound
cursor follows the table. Separate retail fields receive no C credit.

## MACT utilities and arithmetic

All 17 [utility functions](../src/c/util_lib.c) match in each release,
including the palette operations, command-line parser, numeric conversions
and heap sort. Each object contributes 1,064 instruction bytes and 39
relocations. The error handler's recursion flag is a private initialized
32-bit integer. The sort's three counters live in BSS after four private globals.
The verifier checks their module, section, extent and LE destinations.
The [SEGDEF byte](UTILITY-SEGMENT-METADATA.md) after the first string stays
pinned separately from the adjacent compiler residue.

The original `CheckParm` passes a three-byte prefix array to `strtok`
without writing a trailing NUL. It also changes the argument in place.
The source preserves this DOS-specific limitation. Avoid using this routine
as a general command-line parser.

All four [distance and angle routines](../src/c/mathutil.c) match.
The angle routine scales by 255 per octant. Each release has 378 C
instruction bytes, 145 measured inline bytes and four bytes of internal
alignment. WLINK coverage excludes these routines until independently linked.

These files adapt Deer-RE's [utility](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/util_lib.c)
and [math](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/mathutil.c)
implementations. The fixed-point helpers come from [watcom.h](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/watcom.h)
and [rt_sqrt.h](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/rt_sqrt.h).
Both C files retain the Apogee notice and [GPL terms](../GPL-2.0.TXT).

## MACT script library

All 40 functions in [scriplib.c](../src/c/scriplib.c) match as one
translation unit in all three releases. Each contributes 4,584 instruction
bytes and 153 code relocation sites. The other 56 bytes of the 4,640-byte
CODE contribution align functions.

The [script API](../src/c/scriplib.h) adapts the [script](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/scriplib.c)
and [token](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/tokenlib.c)
routines from Deer-RE and its [upstream sources](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/README.md#c-source-origin-and-notices).
The files retain the 3D Realms notice and [GPL terms](../GPL-2.0.TXT).
PowerSlave uses one loaded buffer. Section names and entries point into
it, and the quoted-string readers replace closing quotes with NULs.
The line reader expects DOS CR/LF endings.

The [storage verifier](../tools/c_storage.py) checks 12 initialized bytes,
284 BSS bytes, and 21 string references across the 842-byte CONST block.
Three diagnostics each have two distinct addresses. Only seven bytes of
[independently identified compiler residue](COMPILER-BUFFER-MODEL.md)
can differ between literals. They receive no credit and remain exact in
the independent builds.

## MACT file library

The [file library](../src/c/file_lib.c) matches all 19 entry points in
each release. Watcom emits 1,536 instruction bytes, 22 bytes of internal
alignment and 27 code relocation sites. The next module starts after
another ten bytes of linker alignment. The compiler leaves two return
paths for `SafeClose` after `SafeOpenAppend` and places its entry point
immediately after `CloseSoftwareError`. The complete unit checks both paths.

The [file API](../src/c/file_lib.h) is shared with the script and WAD
readers. The storage check covers the 432-byte string block, 20 tracked
filename pointers and two software error variables. The DOS code tests
the terminator of the environment path for a backslash, so an existing
trailing backslash still gets another one.

Path routines and handle tracking adapt [Deer-RE's MACT implementation](https://github.com/fgsfds/Deer-RE/blob/bc5238d55dff9374ae7b3cde803384af22549041/src/mact/file_lib.c).
The source retains the Apogee notice and [GPL terms](../GPL-2.0.TXT).

The [standalone script test](../experiments/conventional/README.md#mact-scripts-and-files)
links seven complete objects in relative release order and uses WLIB
for the CRC table. WLINK supplies the paragraph alignment and all 333
native code relocation records. Two are already counted in the numeric target.
The test uses the restored allocation and error services from the utilities.

## Build geometry

The engine profile `/4r /s /or /bt=dos` preserves the ten previously
matched entries. It also reproduces the clipping, ordering, sector search
and sprite positioning routines in [engine.c](../src/c/engine.c).
The [1995 structures](../src/c/build95.h) have unsigned sector wall ranges.
A wall has the adjacent sector at +10 and the opposite wall at +12.
`BuildNear` follows the sector, while `dragpoint` follows the opposite wall.

The adaptations use [Fate's engine](https://github.com/fgsfds/Fate-RE/tree/57e5fffad69795465934406c68d52e551720e010/src/engine)
and [Deer's engine](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/build/engine.c)
under [BUILDLIC.TXT](../BUILDLIC.TXT). Lot7P uses a different ray crossing
test. [PowerSlaveEX](https://github.com/svkaiser/PowerslaveEX) implements
the console game with its own collision system.

### Shared engine returns

The [sprite lists and rotation](https://github.com/fgsfds/Fate-RE/tree/0469d1eebf97b7ba834a68067f9d66738e719351/src/engine)
adapt Fate's complete-function variants. The sector and status arrays
each have a free-list head at index 1024. Both use PowerSlave's 43-byte
sprite. [Deer's planar reader](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/build/engine.c#L2591)
computes the same mask through a table. PowerSlave shifts a one-bit
mask and uses option 5 for four stereo banks in `clearallviews`.

| Procedures | C | Inline | Native LE records |
| --- | ---: | ---: | ---: |
| `initspritelists`, sector and status insertion and deletion | 951 | 0 | 70 |
| `rotatepoint` | 116 | 30 | 2 |
| `readpixel16` | 198 | 13 | 3 |
| `clearallviews` | 328 | 15 | 12 |
| Total per release | 1,593 | 58 | 87 |

The engine has 40 branches into another function's return code.
Seventeen enter the final five pops of `transmaskvline`, eleven the final six.
Two more from `squarerotatetile` also release its stack frame.
Four from the slope functions share the epilogue of `inside`.
`rotatepoint` uses the stack release, three pops and `RET 12` of
`clipinsideboxline`. The board reader, writer and `setverts` share the exit of
`printext256`, `cansee` shares one with `copytilepiece`, and `setviewtotile`
shares one with `updatesector`. These jumps have no OMF or LE fixups.
Their displacements depend on which other functions the compiler includes.

The [return check](../tools/c_shared_returns.py) assembles the complete
symbolic module in original order, then in compiler order with the remaining
procedures last. The original assembly must still match its full hash.
All compiler bytes outside OMF fixups must equal the second assembly.
Each shared jump must enter the same instruction in the same selected
procedure with the same complete stack cleanup. For an alternate encoding, both the branch and
exit must be free of fixups. All other bytes, including resolved OMF fields,
still face the original comparison. Neither assembly is a WLINK input.

### Sliding movement and view calculations

Seven more [engine procedures](../src/c/engine.c) match each release under
the same Watcom 10.0 GA flags. The [movement comparison](HISTORICAL-PORT-REVIEW.md#lameduke)
found a closer fit in [Fate's clip lines](https://github.com/fgsfds/Fate-RE/blob/530a95c70998e78432403df379efe16d07fdf63a/src/engine/clip_lines.c).
PowerSlave projects the remaining displacement onto the hit line with a
20-bit fractional quotient. It stops at opposing projections and returns
the first hit. Its last sector search compares plain ceiling and floor
heights even when the separate slope queries would return different values.

| Procedures | C | Inline | Absolute operands |
| --- | ---: | ---: | ---: |
| `clipmove` | 761 | 26 | 17 |
| `getceilzofslope`, `getflorzofslope` | 392 | 152 | 28 |
| `initksqrt` | 120 | 24 | 1 |
| `makeradarang` | 111 | 20 | 5 |
| `setaspect` | 199 | 60 | 17 |
| `squarerotatetile` | 156 | 24 | 3 |
| Total per release | 1,739 | 306 | 71 |

The [height routines](https://github.com/fgsfds/Fate-RE/blob/530a95c70998e78432403df379efe16d07fdf63a/src/engine/slope_height.c)
use PowerSlave's 37-byte sectors, signed 16-bit height numerator and
20-bit division. The [square-root table](https://github.com/fgsfds/Fate-RE/blob/530a95c70998e78432403df379efe16d07fdf63a/src/engine/initksqrt.c)
uses integer Newton steps followed by neighboring-square comparisons.
At each view width PowerSlave interpolates 320 angular intervals.
The reciprocal horizon tables change only with the aspect ratio.
The [tile transpose](https://github.com/fgsfds/Fate-RE/blob/530a95c70998e78432403df379efe16d07fdf63a/src/engine/squarerotatetile.c)
handles an odd last texel before paired exchanges.

### Version 6 boards, tiles and palettes

The [engine](../src/c/engine.c) uses the same file and list operations as
[Deer's later Build source](https://github.com/fgsfds/Deer-RE/blob/0d0c5f4e61ce031d73afd00a73d61f07246131fc/src/build/engine.c).
PowerSlave opens the map directly and expects version 6. The file contains
37-byte sectors, 32-byte walls and 43-byte sprites in status-list order.
On load, the engine rebuilds both sprite lists and checks the player's
sector. The original reader assumes trusted input. Visibility uses line
intersections and strict comparisons against both sectors' flat heights.

| Procedures | C | Inline | Absolute operands |
| --- | ---: | ---: | ---: |
| `setviewtotile`, `setviewback` | 606 | 60 | 67 |
| `loadtile` | 362 | 0 | 24 |
| `loadboard`, `saveboard` | 777 | 6 | 27 |
| `cansee` | 371 | 0 | 9 |
| `loadpalette` | 509 | 0 | 37 |
| Total per release | 2,625 | 66 | 164 |

[Fate's viewport stack](https://github.com/fgsfds/Fate-RE/blob/0469d1eebf97b7ba834a68067f9d66738e719351/src/engine/setviewtotile.c)
saves the same four bounds. Here the engine saves the VGA page count,
uses video option 1, and passes the column count as a byte count when
copying the short arrays. The nested pitch comes from the previous tile.
At depth zero, planar pages use one quarter of the display width.

[Lot7P's palette reader](https://github.com/fgsfds/Lot7P-RE/blob/6e4d4693b18a906f5a4fdd30b02b53a39527370e/src/c/load_palette.c)
explains the odd 128-byte block count. A 256 by 256 symmetric lookup
table needs only 32,640 bytes on disk. PowerSlave mirrors the upper
triangle, sets the diagonal to the original color indices and falls
back to the end of the tile cache if heap allocation fails.
The [native tests](../experiments/conventional/btest.c) check every entry.

### ART indexing and display modes

The [earlier Build routines](HISTORICAL-PORT-REVIEW.md#lameduke) helped
identify the VGA overflow bits and the file indexing loop.
[Lot7P's VESA routine](https://github.com/fgsfds/Lot7P-RE/blob/f10552e41bd7454b67f3635aeadd7c63b2788648/src/c/set_vesa_mode.c)
uses the same DPMI services. The 50-byte [real-mode frame](../src/c/engvideo.h)
starts one byte after `showinvisibility`. The next public, `filehandle`,
is 54 bytes after the flag in every release. VBE function 4F02h returns
an unsigned word in AX. WCC386 emits the mask when promoting it to long.
Using EAX as the return register changed allocation in the preceding loop.

| Procedure | C | Inline | Absolute operands |
| --- | ---: | ---: | ---: |
| `setverts` | 534 | 0 | 0 |
| `loadpics` | 744 | 2 | 41 |
| `setvesamode` | 288 | 6 | 11 |
| `setgamemode` | 628 | 20 | 34 |
| Total per release | 2,194 | 28 | 86 |

The ART reader assumes trusted version-one files. It scans contiguous
file numbers, preserves gaps between tile ranges and totals the pixel
bytes without alignment. Cache allocation starts at the larger of
that sum and one MiB. On failure it retries in 64 KiB steps.
[The native test](../experiments/conventional/btest.c) exercises the
index and subsequent reads. The hardware paths receive static checks.

### Port library and intrinsics

The [Deer-RE port routines](https://github.com/fgsfds/Deer-RE/tree/5dfb6e060e42494631285ffcd43c36fa3b0e6654/src/runtime)
suggested using Watcom's own intrinsics. [inp](../src/c/inp.c),
[outp](../src/c/outp.c) and [outpw](../src/c/outpw.c) match three full
runtime modules with the existing `/5r` runtime flags. Both PowerSlave
builds pass the byte output through EBX and ECX, and the word output
through EAX and EBX. Exhumed calls the intrinsics directly. The
register declarations emit no instructions. The two [WLIB profiles](../experiments/conventional/README.md)
contribute 33 and 29 bytes respectively, with no LE records.

The engine emits 112 word writes per release through the `outpw`
intrinsic. Eight further word writes are inside measured inline helpers.
`plotpixel` still calls the library.
For byte writes the intrinsic narrows some inputs to AL, changing the
instruction stream. Keep those explicit helpers. Hardware paths receive
static checks only.

### Tile storage and display

Five more [engine routines](../src/c/engine.c) account for 1,255 CODE
bytes and 49 LE records per release. Of those bytes, 1,251 come from C.
The [inline audit](#inline-assembly) identifies a pixel store and a repeated
dword fill totaling four bytes.

- `allocatepermanenttile` preserves 256 KiB for the normal cache and
  reserves space at the top. It adapts [Lot7P's tile cache](https://github.com/fgsfds/Lot7P-RE/blob/91864cf5f17b7d96b3b86407b5037f476a3382a4/src/c/tile_cache.c).
  `copytilepiece` follows [Deer's column-major loop](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/build/engine.c),
  including clipping, source wrapping and color 255 transparency.
- `precache`, `AddFlow` and `MoveBullet` all read the wall texture at
  offset 14. The masked wall renderer uses offset 16 for the overlay
  texture and 20 for the flags. These fields now share the same
  [32-byte wall declaration](../src/c/build95.h).
- `printext256` uses [Lot7P's glyph traversal](https://github.com/fgsfds/Lot7P-RE/blob/1683d09e81af0bcb4c5d3c81875bfacf2e979336/src/c/screen_text_and_projection.c)
  with PowerSlave's narrow-font offset and frame addressing. `clearview`
  chooses the stereo, planar or linear buffer before calling the timer.
  These routines follow the [Build license](../BUILDLIC.TXT).

The two planar modes and `clear2dscreen` adapt [Lot7P's VGA setup](https://github.com/fgsfds/Lot7P-RE/blob/ef02e748d493090419c33300f222df1d6fa47796/src/c/vga_modes.c)
and [Deer's Build code](https://github.com/fgsfds/Deer-RE/blob/0d0c5f4e61ce031d73afd00a73d61f07246131fc/src/build/engine.c).
The DOS code uses word writes for paired registers and retains the
split-screen and full-height clear paths. `setview` clips columns against
the viewport and recalculates the angle table only when its width changes.
These four entries contain 680 compiler-generated bytes and 132 bytes of
inline Build helpers. All 44 relocation records match in each release.

### Timing, square root and Mode X

Three routines adapted from [the reconstructed Build engine](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/ENGINE.C)
match 1,704 bytes and 12 LE records per release. The [historical comparison](HISTORICAL-PORT-REVIEW.md#build-version-comparison)
identified candidates. Watcom 10.0 GA compiled them with the existing
engine flags. The [standalone engine test](../experiments/conventional/btest.c)
checks both lookup paths and negative input.

| Routine | C bytes | Inline bytes | Evidence |
| --- | ---: | ---: | --- |
| `showengineinfo` | 122 | 0 | The [volatile clock](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/BUILD.H) is read again for the frame rate. |
| `ksqrt` | 7 | 47 | Build's register helper selects and scales an unsigned word from the square-root table. |
| `setxmode` | 1,500 | 28 | The global dimensions select four width sequences and eleven supported heights. The VGA instructions receive static checks only. |

### Clipping, stereo and table loading

Three more adaptations from [ENGINE.C](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/ENGINE.C)
and [PRAGMAS.H](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/PRAGMAS.H)
match 913 bytes and 21 LE records in each release. PowerSlave's engine
differs from the March version in all three routines.

- `raytrace` reads four parallel arrays of clip coordinates. It moves
  the endpoint back inside a blocking line, allowing for integer rounding.
  The two scale operations and four absolute values account for 32 inline
  bytes out of 520.
- `stereoblit` calls the runtime `outp` and shares the last of two
  inline copy sites. Four of the 177 bytes are assembly.
- `loadtables` builds 1,024 reciprocals, skips 4 KiB after the sine
  table, reads 320 angle values and writes the final angle separately.
  Its 216 bytes come entirely from C.

Two more routines adapt Fate's [quad clipping](https://github.com/fgsfds/Fate-RE/blob/3bfdc84226c0765ef7eb0e8c4135da495fcd104d/src/engine/clippoly4.c)
and [brightness control](https://github.com/fgsfds/Fate-RE/blob/3bfdc84226c0765ef7eb0e8c4135da495fcd104d/src/engine/setbrightness.c).
Together they add 999 bytes and 46 native LE records per release.

- `clippoly4` converts whole pixels to 16.16 before clipping. The
  [standalone driver](../experiments/conventional/btest.c) checks rejection,
  full inclusion and all eight vertices of a clipped diamond. Four inline
  calls to `scale` account for 16 of the 679 bytes.
- `setbrightness` reads the global palette. Video option 6 builds a
  32-row shade table and a red and blue DAC grid. Six of its 320 bytes
  are inline port writes. The driver links this code without programming
  the display.

### Reciprocal lookup

The public `krecip` wrapper reuses the masked column's Build helper.
Of 72 bytes and six LE sites, 65 bytes are inline arithmetic and seven
are compiler output. The driver checks both signs, the 1,023 to 1,024
boundary and zero. Zero yields 127 because the 386 uses only five bits
of the shift count.

### Masked wall columns

The [masked column](../src/c/engine.c) matches 549 bytes and 41 LE
sites in each release. Its two helpers contribute 65 bytes of inline
reciprocal arithmetic and six bytes of fixed-point scaling. The remaining
478 bytes count as C. The [LameDuke comparison](HISTORICAL-PORT-REVIEW.md#lameduke)
explains the source differences. The [driver](../experiments/conventional/btest.c)
uses the restored reciprocal table and calls both six-register assembly
routines. The test checks the resulting pixels in linear and planar buffers.
The [native rasterizer](../experiments/conventional/README.md#build-rasterizer)
matches all 25 public entries and 225 distinct relocation operands per
release. It contributes 3,317 retained instruction bytes per release to
WLINK coverage. Its 140 bytes of alignment receive no instruction credit.

The wall scanner matches 451 bytes and 24 LE sites. The tile marker
accounts for 18 inline bytes and a VGA byte write accounts for one.
The remaining 432 bytes count as C. Both retail and September use the
short tile parameter. Watcom promotes it to EAX for the marker. The
caller dispatches pairs first and any remaining column individually.

## Tile font

The [tile renderer](../src/c/engine.c) matches 701 bytes per release.
The tile marker, VGA writes and pixel stores account for 24 inline
bytes, leaving 677 C bytes. Each release has 25 relocation sites.
In Exhumed the four-byte page-count operand at function offset 588
starts at page offset 4095. The loader records it on both pages.
The [standalone test](../experiments/conventional/btest.c) covers
linear drawing with and without a transparent color.

## Cache and group files

[cache1d.c](../src/c/cache1d.c) matches as a complete Watcom object with
`/4r /s /or /bt=dos`. All ten public entries, 1,951 CODE bytes and 134 LE
relocation records match each release. The span digest also checks the
13 US or 15 EU and September alignment bytes. These belong to the linker.

The file API uses [Ken Silverman's CACHE1D.C](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera/CACHE1D.C)
and Deer's [name lookup](https://github.com/fgsfds/Deer-RE/blob/dd0a759bbf55f10387c251dd3bb27446bc0100a8/src/kopen4load.c)
and [grouped reads](https://github.com/fgsfds/Deer-RE/blob/dd0a759bbf55f10387c251dd3bb27446bc0100a8/src/kread.c)
under [BUILDLIC.TXT](../BUILDLIC.TXT). This version supports a single
group file, folds names through `{` and manages locked cache entries
in a ring. The [file slots](../src/c/grpslot.c) link before the arena
tables to preserve the complete BSS layout. The [palette loader](../src/c/light.c) shares its declarations.

## Run lists and scheduling

The [run list](../src/c/runlist.c) matches 24 entry points in each
release, covering 2,775 bytes in each retail file and 2,810 in September.
It uses the [eight-byte record](../src/c/build95.h) for both the packed
message and the 16-bit links. The [dispatch data](../tools/inputs/runlist-data.json)
has 38 September handlers and one extra retail handler, followed by a
signed recursion counter. The September diagnostics resolve from the
[variant catalog](../tools/inputs/variant-literals.json). Dispatch and
channel processing adapt [PCExhumed](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/runlist.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

| Run-list routine | Instruction bytes | Absolute operands | Calls |
| --- | ---: | ---: | ---: |
| `CleanRunRecs` | 136 | 8 | 3 |
| `ExplodeSignalRun` | 141 | 8 | 3 |
| `ProcessChannels` | 235 | 10 | 2 |
| `ExecObjects` | 25 | 1 | 2 |
| `CheckRadialDamage` | 542 | 13 | 3 |
| Total | 1,079 | 40 | 13 |

Three paths share the final six or seven bytes of `ProcessChannels`.
The [return verifier](../tools/c_shared_returns.py) assembles both public
orders and checks every transfer. After `ExecObjects`, the 85 sector-tag
pointers and the retail alignment stay with `ProcessSectorTag`. The
[boundary check](../tools/c_restoration.py) follows the range check
through both versions of the scaled jump.

The blast test shifts horizontal deltas right by 8 bits and height by 12.
All three must fit the radius. Only horizontal distance affects damage.
The original signed comparison lets statuses 151 through 1023 bypass the
sight check. Damage above 20 also applies a horizontal and vertical kick.
Three six-byte absolute values stay in the inline assembly count. These
five routines contribute 1,061 C bytes per release.

The complete [scheduler](../src/c/aistuff.c) uses separate counters for
phase selection and reservation under Watcom 10.0 `/4r /s /ox`. The
September build rotates a 16-tick window using the local clock. Both
retail executables still clear the table but return -1 from `GrabTimeSlot`.

The [animation module](../src/c/anims.c) matches all eight public entries,
1,827 bytes in each retail release and 1,826 in September. Each has 118 LE
relocation records. Its four initialized counters and five zero-filled arrays
match the original symbol order and occupy 8 and 6,800 bytes respectively.
The [shared declarations](../src/c/anims.h) keep the September argument
promotions separate from the retail prototypes. The animation logic draws
on [PCExhumed anims.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/anims.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

For sprite cleanup September passes the promoted result of signed
`lotag - 1` to `FreeRun` and `DoSubRunRec`. Their C89 definitions
narrow the index on entry. Retail callers narrow it before the call.
Eight modules now use [one player record](../src/c/player.h). The input
and item code also share a 32-byte input record. The weapon, grenade
and network accesses agree with the 64-byte player stride. The weapon
request and weapon state occupy offsets 56 and 58, respectively.
[PCExhumed's player definitions](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/player.h)
help identify these fields. The DOS build excludes the port's extra
camera and interpolation state.

All eight [bubble routines](../src/c/bubbles.c) match the complete CODE
contribution in each release, including the 415-byte message handler.
The signed low word of the sector link stays in AX while Watcom tests
the sprite tag in EDX. The register declaration emits no instructions.
The [isolated tests](../experiments/conventional/README.md#bubble-effects)
check surface effects, slot reuse and the timer sequence.
The constructor and handler draw on
[PCExhumed bubbles.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/bubbles.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

## Monochrome display

The [game monitor](../src/c/mono.c) matches all 658 bytes and 25 code
relocations per release. Seven entries cover the unit. `MonoOpen` and
`MonoInUse` share one three-byte return. `MonoOut` accounts for 534 bytes,
including the switch, scroll and escape handling. The DOS forward copy
moves 23 overlapping rows toward lower addresses. Clearing a row repeats
the low byte of the fill word.

The closed flag makes `MonoOut` return before reading any stack arguments.
An open display requires a stack format and arguments, output shorter
than 256 bytes and complete escape sequences. After advancing past ESC,
the formatter tests offsets 1 through 3. The original register-only
diagnostics remain usable only with the display closed.

## Sound

The [sound module](../src/c/sound.c) matches 36 routines, 3,088 instruction
bytes and 144 code relocations per retail release. September matches 34
routines, 2,956 bytes and 131 code relocations. The ambient sound path
sets bit 14 of the sample ID and passes the unsigned word to `PlayFXAtXYZ`.
The shared
[sound declarations](../src/c/sound.h) keep pitch and channel arguments
consistent at call sites.

`CreateDistTable` fills 256 distance entries. Starting at 260, it stores
the high byte and squares the value before shifting it right by eight bits.
Once the value exceeds `0xff00`, every remaining entry is 255. Keeping
the multiply and shift separate reproduces the 59-byte routine and both
references to the table.

`InitSoundInfo` initializes eight channels and a separate sample handle.
Its return and both outcomes of `LoadSong` reach the register restores in
`StartSwirly`. The original file read requests one 45,000-byte item but
compares the returned item count to 45,000. `PlayTitleSound` uses slot 10
and jumps to the call in `PlayLogoSound`. The seven-byte game-over wrapper
has no credit because its public span also contains part of `PlayFX2`.

`LoadSound` passes the same address as the cache handle in EAX and the
lock in EBX. The [cache manager](../src/c/cache1d.c) stores both pointers,
advances the cursor by the length in EDX and returns with the new cursor
in EBX. The loader uses that value in the allocation diagnostic. The
three-argument register declaration emits no inline instructions.

The compiler reproduces every initialized field in the sound module.
Both retail releases have 1,066 bytes of strings and 334 bytes of writable
initializers. September has 989 and 318. The 80 retail sound file pointers
use 81 US loader records and 80 EU records because one US pointer crosses
a page. September has 76 pointers and records. BSS remains external.
The data and unregistered routines contribute no C instruction credit.

The DOS code uses 64-byte active sound records and calls the Miles sample
API. The first block type follows the 26-byte VOC header. Pan and pitch
updates use the original clock, sine table and random-size helper. The
behavior draws on [PCExhumed sound.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/sound.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

### Miles audio tracing

Watcom 10.0 GA with `/4r /s /bt=dos` matches all 114 entries and 20,137
instruction bytes of the [Miles 3.02 trace module](../src/c/aildebug.c).
Each release has 1,195 absolute sites. Page crossings bring the original
LE record counts to 1,195 / 1,197 / 1,196. The verifier checks 253 references
to 126 strings in 3,773 bytes, a four-byte lock flag and 68 bytes of private
BSS. The three bytes after the strings are separate alignment.

The [digital sample service](../src/c/ailss.c) matches 36 selected
functions with `/4r /s /otexan /bt=dos`. Of the 2,328 bytes in those
spans, 2,125 are instructions. A refill clears the selected buffer cursor.
An empty buffer marks completion. A nonempty one resumes a stopped sample
and starts the driver only if it is idle. The
[offline test](../experiments/conventional/README.md#miles-audio-tracing)
links these functions to the tracing and XMIDI modules.

### XMIDI driver

Watcom 10.0 GA with `/4r /s /otexan /bt=dos` matches 58 of the 64
[AIL XMIDI functions](../src/c/ailxmidi.c) in all three releases. Of
6,964 matched bytes, 375 are alignment and 6,589 are instructions.
The [native test](../experiments/conventional/README.md#xmidi-driver)
links the complete emitted object and checks 50 LE records per release.
The sequence finder, voice dispatcher, timer service, driver constructor,
sequence initializer and timbre installer still use assembly.

The [shared layouts](../src/c/ailxmidi.h) separate the 464-byte driver
from each 1,748-byte sequence. Both event traps live on the driver.
Public channels start at one. The internal map starts at zero and ends
immediately before the 1,088-byte controller log. The original branch
table contains six-byte records after the chunk header and count.

[Lot7P-RE's delta reader](https://github.com/fgsfds/Lot7P-RE/blob/199306b3eaef40f8a57cf07977de16df5079d936/src/c/midi_tracks.c#L41)
provided a comparison for separating the byte load and cursor advance.
PowerSlave's [own reader](../src/ailxmidi.s) stops after four bytes,
even if the continuation bit remains set.

### CD audio

The [MSCDEX module](../src/c/cdaudio.c) matches as a complete object with
Watcom 10.0 GA `/4r /s /ox /bt=dos`. All 28 functions, the calls between
them and the shared returns match. The former `/5r` build reproduced
only selected routines. These flags describe this module alone.

| Release | CODE | C instructions | Absolute OMF sites | String bytes |
| --- | ---: | ---: | ---: | ---: |
| PowerSlave US | 3,881 | 3,881 | 185 | 176 |
| Exhumed EU | 3,906 | 3,904 | 186 | 205 |
| PowerSlave Sep 24 | 3,884 | 3,884 | 185 | 176 |

The EU missing-driver path restores video mode 3 before printing the
error and exiting. Its two BIOS instruction bytes stay in assembly.
September spells the playback and stop symbols differently and reports
an active player when CD status differs from four.

The [storage verifier](../tools/c_storage.py) checks 30 initialized bytes
and 496 BSS bytes per release, including the private volume state and
the position string buffer. The original linker contributes two zero
bytes after the initialized values and three after the EU strings.
The 26-byte IOCTL request stores a real-mode transfer address. The
protected-mode code uses a separate selector to access that buffer.

The [cinema caller](../src/c/paul.c) passes 9 in EAX and 1 in EDX.
The playback routine saves EDX and reads only the track number. The
volume callback passes one argument. A Watcom name alias preserves both
call sequences at the same external symbol. Declaring two parameters
on the playback definition removes a saved register and changes the
volume callback.

`GetVolSize` builds a local request while `CallDevice` submits the shared
packet. Its two local result reads have no prior write. No direct call
or jump to this routine was found in the three CODE images. Treat its
match as static evidence only.

The [three native programs](../experiments/conventional/README.md#cd-audio)
verify every instruction, call and relocation in each CD object. The
isolated driver tests the track limits and offline paths without accessing
a CD drive.

## Engine setup and diagnostics

Five [engine setup and cleanup routines](../src/c/init.c) match 266
instruction bytes and 15 absolute relocations per release. `InstallEngine`
selects the high-resolution mode when the width exceeds 320 or the height
exceeds 200. `ClearSectorsUsed` resets the 128-byte sector mask.
`ResetEngine` rereads the timer after clearing it.
`RemoveEngine` ends in a tail jump to `uninitgroupfile`.

`precachesect` loads the ceiling and floor before marking the sector
as visited. It loads every wall texture, loads positive overlays and
follows unvisited neighbors while depth is below 30. Its 225 bytes
fall through to the existing one-byte `BuildWallCenters` return.

`InitSectFlag` resets eight sector arrays in 99 bytes per release.
The following sprite-tag word values and dispatch addresses belong
to `ProcessSpriteTag` and receive no C credit.

`DeleteAllSprites` saves each successor before deleting the current sprite.
The [main game module](../src/c/ruins.c) now matches 22 routines and
1,833 instruction bytes in each retail executable. September matches
19 routines and 1,724 bytes. Each version runs the timer, reads playback
records, shows two help pages and renders text and lines. The timer queues
a frame every fourth tick up to a limit of four in retail or eight in
September. Only retail treats a bitmap space as a fixed four-pixel advance.
The tile copy itself remains outside these totals.

`DoClockBeep` follows the sprite list for status 407 in retail and 405
in September. Its branch back to the final register pops of `FinishLevel`
matches directly in each object. September runs the failed final scene on
level 20 and switches to level 100 after the credits. Retail switches to
level 100 on level zero.

The [deletion wrapper](../src/c/ruins.c) resets the selected target when
it deletes that sprite. The original diagnostic checks for indices below
zero or above 4,096. The 61-byte wrapper and the 42-byte password range
reset match all releases. Both retail builds also match the 22-byte
brightness adjustment. The [lava diagnostic](../src/c/view.c) matches
92 bytes per release. It starts with five slots when the screen has no
sorted sprites and extends the scan for each lava tile it reports.

`FlushMessageLine` draws a row of alternating tiles. `RefreshBackground`
continues the same pattern from one row to the next, then restores the
view rectangle. The pair matches 292 instruction bytes and 16 LE records
per release. Both jumps to the final register pops of `analyzesprites`
match directly. The [player checks](../tools/check_player_actions.py)
verify the return bytes and drawing calls. The targeting routine and
its shared pops receive no C credit.

## Movie stream

[serve_sample and ReadFrame](../src/c/stream.c) match 835 instruction bytes
and 34 absolute references in each retail release. September also matches
`PlayMovie`, covering the entire module with 1,467 instruction bytes and
47 references. All three checks include the four block dispatch entries.
The 16-byte table and two retail alignment bytes receive no instruction credit.

The frame reader updates the palette, fills the sound bank and applies
image runs in column order. Retail uses static sample buffers and checks
the sound card before requesting a free slot. September allocates the
buffers and bank at runtime. The verifier checks the literal blocks,
five scalar initializers and 26,500 / 26,500 / 44 bytes of BSS.

The retail caller can pass an unset sample handle with sound disabled.
The C caller initializes that handle and receives no credit in retail.

## Map cinematics

All three [menu and cinema objects](../src/c/paul.c) match 26 routines.
Each retail build covers 2,649 instruction bytes and 138 LE records.
September covers 2,485 bytes and 131 records.

`DoEnergyTile` updates a 64 by 64 region inside a 66 by 66 buffer.
Retail draws button stripes first and turns color 96 into transparency
after copying back the result. September uses a different tile and
spark range. `DoStatic` also uses a different tile and vertical center.
`GameSave2` and `GameLoad2` handle a 75-byte record. The pistol clip
uses the live ammo count before the saved player record replaces it.

Five jumps from the save, palette and text routines reuse the final
register pops in `DoEnergyTile`. The [shared return check](#shared-engine-returns)
proves both procedure orders. It verifies the 932 bytes of typed
[map data](../tools/map_menu_data.py) before the first routine in both
orders and excludes them from C credit. The sixth jump, from
`InitEnergyTile` to the end of `ClearCinemaSeen`, retains its exact
distance. Its `memset` call must resolve normally. Neither instruction
accepts a different encoding.

`FindGString` returns the index after a match or minus one at the end.
`LoadCinemaPalette` selects one of 16 files. `IncrementCinemaFadeIn`
moves each palette component by one step toward its target.
`AdvanceCinemaText` scrolls the lines and checks the keyboard during
the wait. The
[scene tables](TIMEZONE-SCENE-DATA.md) use one-based levels.
`CheckBeforeScene` (61 bytes) records each scene after playing it. Level
20 goes straight to the final sequence.

`showmap` (76 bytes) fades the screen and checks the requested level before
drawing the map. Level 11 is special. Its scene plays only if the map
returns 11, even when the player initially selected another destination.
`DoAfterCinemaScene` (20 bytes) shares the map routine's return instruction
for empty entries and tail-jumps to the cinema for other entries.
`CheckForEscape` (31 bytes) reads a key only when one is waiting and tests
the signed low byte for 27.

`ResetZoom` (24 bytes) clears the menu zoom and plays the sound in slot
31 with a pitch offset of zero. `DoCinemaText` (57 bytes) redraws the
text until the low word returned by `AdvanceCinemaText` is zero.
Two seven-entry jump tables for `GoToTheCinema` follow the return.
The verifier checks their bounds and excludes both tables from C credit.

The optional [behavior check](../tools/check_cinema.py) runs seven
verified functions in isolation with Unicorn 2.1.4. It uses the restored
scene tables and substitutes calls to the display, cinema and keyboard.
Each release covers the zoom reset, three text loops, 40 map paths,
all 20 post-level lookups, both CD states for the failed final scene and
all 256 key bytes with and without pending input. See the [acceptance workflow](RESTORATION-WORKFLOW.md#acceptance)
for the command.

## Input and packet handling

The [input](../src/c/input.c) and [network](../src/c/net.c) modules use
the same C sources across releases. All counts exclude the separate
recording module.

| Release | Input functions | Input bytes | Network functions | Network bytes | Combined LE records |
| --- | ---: | ---: | ---: | ---: | ---: |
| PowerSlave US | 15/15 | 1,175 | 18/20 | 1,765 | 152 |
| Exhumed EU | 15/15 | 1,175 | 18/20 | 1,777 | 152 |
| September | 15/16 | 1,263 | 15/15 | 1,758 | 138 |

September includes the 241-byte synchronization routine. Its
[input update loop](../src/input_early.asm) remains in assembly.
The two retail gaps are the 275-byte broadcast handler and the
1,715-byte network update loop. Exhumed skips discovery for one node.
Its initialization routine takes 12 more bytes than the US version.

The ten-byte header has four transport bytes, two copies of the
command and node byte, a length and a checksum. Retail sets the low
bit on each input byte before accumulating the checksum. September
also supports serial I/O and passes a fixed 32-byte block to HMI.
The original early senders leave some bytes unspecified, including
the one-byte control payload. The [offline tests](../experiments/conventional/README.md#packet-handling)
use synthetic data and read only the defined fields.

The host and client timeout prompts have identical text at distinct
addresses. The verifier matches the complete ordered object string
section against all fields referenced by the selected functions.
It checks each copy's use count and then the LE target at each site.
The four messages owned by the missing update loop supply no object bytes.

Retail stores a 21-byte payload at a 32-byte stride, starting 11 bytes
before the stack symbol. September uses 32-byte copies, a separate packet
type argument and 16 slots instead of eight. The space-bar routine clears
the button in retail and toggles it in September. The two versions also
differ in how they clear a departing player's input.

[Input](../src/c/input.h) and [network](../src/c/net.h) code agree on the
packet address in EBX and length in ECX. The 32-byte player input has a
target at offset 12, a horizon byte at 14 and an item byte at 15. September
also accesses the move number at 16. [PCExhumed input.h](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/input.h)
helps identify the fields. The offsets come from the DOS accesses.

### Serial communications

The [serial module](../src/c/serial.c) uses a one-based BIOS port index
and a 1,024-byte ring. The baud setter narrows the divisor to 16 bits
before integer arithmetic. The saved character takes priority over
the receive queue. September flushes at most 21 characters and retail
flushes at most 101. The port accesses have static verification only.

| Matched serial code | US | EU | September |
| --- | ---: | ---: | ---: |
| Complete entries | 30 | 30 | 25 |
| Instruction bytes | 3,297 | 3,297 | 2,593 |
| LE records | 154 | 154 | 132 |

`SendModemString` (401 bytes) finishes sending the command before it
clears the reply buffer. Dialing uses one buffer for both. The automatic
answer command waits for a line beginning with `CONNECT` and has no
deadline. The verifier checks the complete ordered strings, including
the [AT and ATDT fields](../src/command_literals.s) and both copies
of September's [contact message](SESSION-TEXT-DATA.md).

`InitSerial` (696 retail bytes and 767 in September) takes the initial
quiet count in ECX on a direct connection and resets it on the modem
path. The caller in RUINS clears ECX and the intervening calls preserve
it. Each received byte resets the five-poll wait. The register contract
emits no inline code. September calls the same `MonoOut` register aliases
as [network code](../src/c/net.h). The [callee](../src/mono.s) returns
with the original closed flag before touching the stack arguments.
The aliases do not support an open monitor.

Retail `PopPacket` (213 bytes) sign-extends each field. `PushPacket`
(172 bytes) writes from the low bits of byte 9 toward byte 0. Their
original branches reach the returns in `PacketTest` and `SendModemString`.
The [player input](../src/c/player.h) overlays the low control byte with
the two-byte packet field. The retail `GetSerialMove` draft keeps Watcom's
shared return in `PacketTest` and receives no coverage credit.

September also includes `HangUp` (one return byte) and the 31-byte
`IncreaseFeebCount`, which calls the timeout prompt on the fifth miss.

In September, `TweakChecksum` returns after 26 bytes. Three alignment
bytes and four [dispatch pointers](HISTORICAL-PORT-REVIEW.md#lameduke)
precede `SendSerialMove`. Those 19 bytes earn no instruction credit.

## Spiders, rat food and lava

| Function | Retail C bytes | September C bytes | Absolute references |
| --- | ---: | ---: | ---: |
| [BuildSpider](../src/c/spider.c) | 494 | 494 | 40 |
| [BuildRat](../src/c/rat.c) | 518 | 518 | 38 |
| [FindFood](../src/c/rat.c) | 316 | 316 | 18 |
| [BuildLavaLimb](../src/c/lavadude.c) | 406 | 401 | 28 |
| [FuncLavaLimb](../src/c/lavadude.c) | 297 | 296 | 17 |
| [BuildLava](../src/c/lavadude.c) | 509 | 509 | 41 |
| Total | 2,540 | 2,534 | 182 |

The spider and lava constructors allocate ascending slots. They save a map
sprite's coordinates and angle before changing its status. Spiders keep
the old height. Lava enemies start on the sector floor. The debris handler
moves and shades each piece, then removes it on impact or once its shade
exceeds 100.

`BuildRat` uses 50 ascending slots and checks capacity before increasing
the counter. On a map sprite it reads the old angle before changing status.
A negative angle selects action 4. Other angles select action 2. Both
versions read a 16-bit sector from the stack. The retail compiler keeps
Z in EBP and the September compiler keeps Y there.

Rats try one random chunk before looking for a player body. The first
sight line starts halfway to the ceiling, with signed division toward
zero. The second uses the rat's current height and sector. Both calls
test the low word of the visibility result.

The [native tests](../experiments/conventional/README.md#spiders-rat-food-and-lava)
also cover the three initializers and `SetRatVel`, adding 255 bytes and 17
LE records to the linked totals. The switch tables after `BuildSpider`,
`FindFood` and `BuildLava` belong to the following updates. Their 20
pointers and alignment bytes receive no C credit. The main actor updates
remain in assembly.

## Enemy pools

These six constructors allocate slots from the high end of their
[actor pools](../src/c/spawns.h). A failed allocation returns -1 and
leaves the counter negative. New sprites use the caller's coordinates.
Map sprites take their X, Y and angle after the status change and stand
on the current sector floor.

| Constructor | Slots | Retail C bytes | September C bytes | Absolute references |
| --- | ---: | ---: | ---: | ---: |
| [BuildAnubis](../src/c/anubis.c) | 80 | 590 | 590 | 46 |
| [BuildLion](../src/c/lion.c) | 40 | 538 | 538 | 43 |
| [BuildRex](../src/c/rex.c) | 50 | 529 | 529 | 42 |
| [BuildSet](../src/c/set.c) | 10 | 553 | 553 | 44 |
| [BuildScorp](../src/c/scorp.c) | 5 | 543 | 543 | 44 |
| [BuildRoach](../src/c/roach.c) | 100 | 564 | 562 | 43 |
| Total | 285 | 3,317 | 3,315 | 262 |

The [C verifier](../tools/c_restoration.py) checks the complete return,
including the stack argument size in `RET 8` or `RET 12`. The jump tables
after `BuildLion`, `BuildRex` and `BuildScorp` belong to the following
functions. Their 30 pointers and four padding bytes receive no C credit.
The [native tests](../experiments/conventional/README.md#enemy-pools)
also cover the six existing initializers, worth 105 bytes and nine LE
records. `GoRoach` adds 89 instruction bytes and six LE records per release.
For each velocity component the roach shifts the signed sine sample right
by one and three bits separately, then subtracts the second result from
the first. This preserves the rounding for negative samples.

[`BuildSoul` and `FuncSoul`](../src/c/set.c) add 396 and 421 bytes.
Their 57 absolute references and 15 calls include the September
`printf` diagnostic and its retail `DebugOut` counterpart. A soul stores
the Set index in its high tag and moves with a wrapping 2,048-step
phase. When bit 16 of the move result is set, the soul returns to the
current parent's position at half sprite height and restarts its growth.
The next 12 pointers form the `FuncSet` switch. The verifier checks
the range of BX and its transfer to EAX before the frame flag reuses BX.

## Enemy flight

The [wasp](../src/c/wasp.c) and [queen head](../src/c/queen.c) each
have a 160-byte horizontal velocity routine with 11 absolute references.
Both read a 2,048-entry sine table with a quarter-turn offset for X.
The two modules use distinct speed variables named `nVelShift` in the
original debug data. The [C manifest](../tools/inputs/c-units.json)
maps each variable to its own module's address.

The [offline test](../experiments/conventional/README.md#enemy-flight)
also exercises the existing wasp initialization and queen egg routines.
The egg run index occupies bytes 8 and 9 of each 16-byte slot.
`SetQueenSpeed` uses the body speed argument to shift each sine sample
right by `2 - speed`. It contributes 91 bytes and six absolute references.

`BuildWasp` adds 648 bytes and 49 absolute references. Its 100 records
fill 3,200 bytes immediately before `nVelShift`. Sprite argument -2
selects the smaller wasp, halves the damage and replaces the first
random draw with a 60-tick timer. The EDI declaration emits no code.
September uses a different assertion line and keeps Z in EBP
where retail keeps Y. The seven pointers after `RET 8`
belong to `FuncWasp`. Its switch reloads the same stack word used in
the unsigned bounds check.

### Queen body, eggs and tail

| [Queen routine](../src/c/queen.c) | Retail bytes | September bytes | Absolute operands | Calls |
| --- | ---: | ---: | ---: | ---: |
| `BlowChunks` | 52 | 52 | 0 | 2 |
| `DestroyEgg` | 245 | 244 | 14 | 7 |
| `DestroyTailPart` | 109 | 109 | 3 | 5 |
| `BuildTail` | 347 | 347 | 31 | 4 |
| `BuildQueenEgg` | 637 | 637 | 49 | 8 |
| `BuildQueenHead` | 440 | 440 | 38 | 7 |
| `BuildQueen` | 537 | 537 | 43 | 7 |
| Total | 2,367 | 2,366 | 178 | 40 |

A single body can spawn ten eggs. Small eggs inherit a randomized angle
and launch horizontally. Large eggs start a 200-tick timer. Cleanup
removes three run records and returns each occupied slot to the free
list. September passes the signed tag subtraction in a full register.
Retail narrows the result to a signed word.

The head keeps seven tail sprites and 25 samples of position and sector.
The three coordinate arrays occur in Z/Y/X order in US retail, Y/X/Z in
Exhumed and Y/Z/X in September. The [flight checker](../tools/check_flying_link.py)
validates the queen's 664-byte pool and 108-byte initialized data block
against each build's debug records.

Five jumps share the last six or seven bytes of `BuildTail`. The
[return verifier](../tools/c_shared_returns.py) assembles the original
and compiler orders. In each order, the three switch tables stay with
the following callbacks. The verifier checks the branch destinations,
the stack cleanup and the table boundaries. The 25 pointers and their
alignment receive no C credit.

The two flight programs each link 15 routines with 50 calls and 264
native LE records. They cover 3,584 instruction bytes per retail release
and 3,583 in September.

## Enemy spawning

The [mummy](../src/c/mummy.c) and [fish](../src/c/fish.c) constructors
match 518 and 521 instruction bytes in every release, with 43 and 42
absolute references respectively. The [actor records](../src/c/actors.h)
occupy 16 bytes each. A full mummy pool leaves the counter at 150.
The fish allocator increments its counter before testing the old index
against 128. Both paths return -1 on failure.

Both constructors preserve a map sprite's position and angle or allocate
a sprite for a new enemy. Each sprite receives a private run list and
a second record for the game clock. The [native tests](../experiments/conventional/README.md#enemy-spawning)
also check the fish bite range, blood animation and cleanup order.
The two retail register declarations emit no instructions.

When a fish idles, `IdleFish` turns it around with a random angle offset,
derives both horizontal velocities from the new heading and resets the
action and frame. It draws a random bit for the sign of the vertical
velocity only when the caller supplies no direction. The volatile sprite
store preserves the two reads of the new angle in all three 205-byte
functions.

`CheckMummyRevive` tests each fallen mummy within 20 whole steps of
256 units on both axes. It skips the caster and checks line of sight
8,192 units above each sprite. The 283-byte function includes two
six-byte `klabs` expansions. The following three alignment bytes and
eight switch pointers belong to `FuncMummy`. The verifier follows its
checked 16-bit index through both stack saves and reloads before counting
the preceding function.

`BuildFishLimb` takes a slot from the 128-entry free stack and registers
the new sprite with two run lists. It performs the sequence lookup but
starts with the part number as the picture. `FuncFishLimb` draws the
requested view, advances animation on game ticks and removes a sinking
piece only after its depth exceeds 25,600. The pair matches 852 bytes
in retail and 851 in September. The earlier call to `FreeRun` passes
the promoted index. The [inline audit](#inline-assembly) counts 30
assembly bytes per release across the fish and mummy objects.

## Weapons

Fourteen functions in [gun.c](../src/c/gun.c) match 1,183 instruction bytes
in each retail release and 1,182 in September. Each has 66 LE records.
The initializer clears 16 short grenade slots in September and eight in
retail. Weapon selection saves the previous weapon before mummification
and updates the local ammunition display. Only seven slots receive ammo.
The current weapon can also be 7, so the player record includes the
following short in the range the display can read.

`WeaponCanFire` checks the player's view sector for water before comparing
ammunition with the weapon cost. `CheckClip` refills an empty M60 clip
with at most 99 rounds. The next 80 bytes belong to two `MoveWeapons`
switches. Their comparisons bound the arrays at 12 and eight entries.
The verifier checks both indirect jumps, their LE targets and the exact
split before giving the 53-byte clip routine credit.

The close-range hit test keeps the low 32 bits of the squared distance
and returns a tagged sprite or wall index. The DOS register calls and
object layouts were checked against all three releases. The behavior
draws on [PCExhumed gun.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/gun.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

The complete [grenade module](../src/c/grenade.c) matches all eight
public entries, the literal order and 196 LE records per release. Its
2,840 retail instruction bytes include 555 in `ThrowGrenade`, 519 in
`BuildGrenade` and 532 in `ExplodeGrenade`. September totals 2,839 bytes
because its `DestroyGrenade` is one byte shorter. `GrabGrenade` shares
the initializer's return sequence. `ExplodeGrenade` jumps back to the
constructor's register restores. Each shared tail counts once.

The [pool](../src/c/grenade.h) holds 50 records of 32 bytes. Each has
separate sprite and clock run handles. The handler advances the fuse
and animation, switches weapons when a held grenade expires and handles
bounces and radial damage. The [DOS tests](../experiments/conventional/README.md#grenades)
cover creation, throws, drops and all three explosion effects. Three
empty register declarations in the handler emit no instructions.
The behavior draws on [PCExhumed grenade.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/grenade.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

## Objects and moving sectors

[object.c](../src/c/object.c) adapts [PCExhumed object.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/object.cpp).
Every entry in the current C file matches in its release. The original
module has additional functions that still use assembly.

| Verified object code | US | EU | September |
| --- | ---: | ---: | ---: |
| Public entries | 26 | 26 | 23 |
| C instruction bytes | 3,744 | 3,744 | 2,680 |
| LE records | 224 | 224 | 149 |

The DOS [records](../src/c/object.h) use eight bytes per trail and
16 per moving sector. Wall switches allocate backwards from 4,096 and
return an index tagged with `0x70000`. The handler accepts a frame
equal to the stored count. `CheckSectorSprites` returns a short. A gap
exactly as high as the sprite causes no damage. `MoveSectorSprites`
leaves sprites with status 200 in place.

Both versions build traps with two optional wall pictures and a minimum
interval of five ticks. Retail keeps the speed argument in a separate
stack slot. `FuncTrap` arms on a positive channel, fires at five ticks
and restores the pictures at zero. It uses the low word returned by
`BuildBullet`. The DOS address calculation also preserves the historical
failed-shot case. For sprite -1 the angle and clip distance land 20 and
27 bytes before the sprite table, respectively.

`AddSectorBob` stores the starting floor or ceiling height, derives an
eight-bit phase from the ID and marks the sector. The two retail spark
routines account for 944 bytes. They handle the two launch speeds,
smoke, collisions and removal from both run lists. The register-only
declarations in the object module emit no inline instructions.
The [native tests](../experiments/conventional/README.md#objects-and-moving-sectors)
exercise these paths against synthetic data.

## Switches

All 15 functions in [switch.c](../src/c/switch.c) match together. The
module uses the same [eight-byte channel record](../src/c/channel.h) as
the run list. The link table maps eight states per link. The two pools
start at their high end and reserve 40,960 bytes in total. Their counters
start at `-1`. The storage check verifies the four initialized bytes,
the two arrays and the complete strings. The separate zero alignment
after the strings is one byte in retail and three in September.

The retail code clears the switches at startup, reuses active pause
switches and removes the timer record on expiry. September omits these
steps and uses a different door-key message. Together the handlers and
constructors account for 2,890 bytes and 178 absolute sites in each retail
release, and 2,709 bytes and 167 sites in September. The implementation
adapts [PCExhumed switch.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/switch.cpp)
under [GPL v2](../licenses/GPL-2.0.txt).

## Inventory and status

All 17 [item routines](../src/c/items.c) match as a single object.
The retail span contains 1,911 bytes and 109 LE records. September omits
the finale check in `DropMagic`, giving 1,898 bytes and 108 records.
Each span includes a six-entry jump table and one byte of alignment.
The animation and magic tables occupy another 256 bytes, followed in
the module's zero-filled storage by four short counters and list links.
The item logic and tables draw on [PCExhumed items.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/items.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

The [status display](../src/c/status.c) matches the entire module, including
all 23 public entries and nine ordered strings. The [native HUD checks](../experiments/conventional/README.md#status-display)
also cover the original animation pool, page counts and score cache.

| Release | CODE bytes | C instruction bytes | Original LE records | Native LE records |
| --- | ---: | ---: | ---: | ---: |
| PowerSlave US | 4,588 | 4,582 | 321 | 321 |
| Exhumed EU | 4,591 | 4,585 | 321 | 320 |
| September | 4,586 | 4,580 | 321 | 321 |

In Exhumed the message timer operand at byte 2,201 crosses a page
in the original image. Its two loader records become one after WLINK
places the module at byte 16 in the test image.

`RefreshStatus` checks lives, builds key indicators and updates the
item and gauges. It passes the local player index in EAX. `SetPlayerItem`
uses the signed low word. `MoveStatusAnims` wraps looping entries and
holds other animations on the last frame. `DrawStatusAnims` saves the
next link before freeing an entry on its last display page.
`MoveStatus` animates the ammunition wheels in three steps per digit.
The six bytes for the absolute value in the delay calculation stay
in the inline count.

`LoadStatus` reads column heights from the game mask and doubles the
columns in high resolution. `DrawStatus` draws the meters, compass,
item, ammunition, network display and optional diagnostics. The
[packed item table](../src/c/hud.h) holds seven sequence offsets,
eight previous scores and eight unaligned expiry times. Watcom shares
the return at byte 333 of `LoadStatus` across six branches. `DrawStatus`
uses byte 332 to restore EBP as well. `DrawStatusAnims` reaches the
same return through byte 149 of `MoveStatusAnims`.

## Sequence rendering

The [shared sequence interface](../src/c/sequence.h) returns
tile numbers, flags and sound IDs in AX. [MoveSequence](../src/c/sequence.c)
tests the signed sentinel before passing the unsigned sound ID to playback.

The [sequence object](../src/c/sequence.c) matches 15 of 17 entries,
2,604 instruction bytes and 181 LE records per release. Watcom shares
the frame and tile lookups in `GetFirstSeqPicnum` with `GetSeqPicnum`
and `GetSeqPicnum2`. Both jumps depend on the layout of the intervening
drawing routines. `LoadSequences` initializes 78 file offsets and clears
the font tile offsets.

`PlotSequence` selects one of eight directions but reads the lighting
flag from the base frame. It sorts the rotated chunks, applies flips and
reuses the original sprite for a floor shadow when visible. AX returns the
first tile even when the renderer hides the original or changes its picture.
The 834-byte routine has 69 data references and one call to `GetMyAngle`.
`ReadSequence` and `PlotArrowSequence` remain in assembly.
The C implementation adapts [PCExhumed sequence.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/sequence.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt).

## HMI network drivers

The [Watcom object check](../tools/hmi_debug.py) uses the pinned
[demand records](../tools/inputs/debug-demand.json) for all six HMI C
modules. It compares 77 routine extents, prologues, epilogues, return
locations and parameter conventions, plus 300 local names and frame
offsets. Type indices are local to each compilation. Matching debug
records alone gives no instruction credit.

The [configuration parser](../src/c/profile.c) matches all 20 functions
and 4,473 bytes in each release. It shares a 172-byte [instance](../src/c/hmiini.h)
with the [voice initializer](../src/c/vinit.c). The list cursor is a
pointer, and the hexadecimal lookup uses a string pointer and eight
multipliers. Their 36 bytes of initialized data have a separate
[verification model](../tools/hmi_hex_data.py). The [hardware settings](../src/c/hmisos.h)
are four words each, including the parameter that initialization leaves
untouched.

The [network dispatcher](../src/c/netnow.c) shares a 16-byte node address
and 24-byte transfer header with its [driver interface](../src/c/hminet.h).
Private structures preserve all 49 field positions across IPX (5,024 bytes),
NetBIOS (4,644 bytes) and NETNOW (60 bytes). The verifier compares the
compiler's structure members and local symbols to the original module's
storage. These uninitialized fields contribute no instruction bytes.

The complete [IPX driver](../src/c/ipx.c) matches all 20 entry points
and 4,241 bytes in each release. The [NetBIOS driver](../src/c/netbios.c)
matches all 18 entries, 4,276 bytes and 153 LE sites per release.
The send routine scales the 78-byte slot index in EDX before adding it
to the base in EAX. Both drivers use Watcom 10.0
`/4r /s /od /d2 /bt=dos`. Each packet buffer starts after a 48-byte IPX
event control block or 64-byte NetBIOS control block. The IPX payload
also follows a 30-byte header. Keeping the offset within its 16-bit
real-mode segment reproduces the original register choice for each store.

The [shared register declaration](../src/c/hmiregs.h) adapts the real-mode
layout from [Lot7P-RE](https://github.com/fgsfds/Lot7P-RE/blob/f10552e41bd7454b67f3635aeadd7c63b2788648/src/c/dosregs.h).
Each driver clears its own 52-byte slot for the 50-byte DPMI register image.
The release symbols place the send sequence immediately after each slot.
The network routines are verified statically. No packet or interrupt test
is part of acceptance.

## Lighting

Eleven [lighting routines](../src/c/lighting.c) match 2,181 instruction bytes
and 144 LE records per retail release. September matches nine routines,
1,431 bytes and 111 records. They allocate flashes, initialize the pools,
add glows and flickers, dispatch updates and control the local torch and
screen flash.

`UndoFlashes` fades or releases each entry and repairs the list.
`DoGlows` applies the current step before reversing it for the next
period. Both match across all three releases.

Retail matches `AddFlow` and `DoFlows` for floor, ceiling and wall
panning. The setup stops at 375 entries. It uses floor tile dimensions
for both horizontal surfaces, and scales wall tiles by their repeat
counts. The four pointers to the update cases and one alignment byte
following `AddFlow` are outside the C count. September uses the incoming
SI for a wall tile lookup and has a different jump distance to the
shared return in `UndoFlashes`. Both flow routines remain unverified
there. Flash creation and the flicker loop remain open in every release.

The [PCExhumed implementation](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/lighting.cpp)
helped identify the pools. The DOS storage check covers 16 initialized
bytes, the [torch text](SESSION-TEXT-DATA.md) and the full BSS. Retail
reserves 27,808 BSS bytes for 2,000 flashes and the other effects.
September reserves 15,808 for 500 flashes and the same other pools.
Its flow counter follows the glow count. Retail places it immediately
after the flash count.

## Overhead map

All six functions in [map.c](../src/c/map.c) match as one object. Each
retail release has 2,133 bytes and 71 LE relocations. September has 2,172
bytes and 72 relocations. The storage check covers both zoom variables
and the retail-only tower flag. The [inline audit](#inline-assembly)
excludes 122 bytes per release, leaving 2,011 C bytes in each retail
file and 2,050 in September. The two [WLINK programs](../experiments/conventional/README.md#overhead-map)
check the drawing calls with a synthetic map.

The [source comparison](HISTORICAL-PORT-REVIEW.md#build-version-comparison)
identified the wall passes. The DOS code shifts each product separately
before combining the coordinates. In September, both passes skip sectors
more than 15 shade steps from the player. Retail clamps the two-sided wall
shade at 12 and retains the cutoff for one-sided walls. Each eligible
sector draws markers inside the second pass. September scans the sector
for status 120 and uses color 152. Retail checks `bShowTowers` and traverses
status 406 with color 170.

## Game angles

[trigdat.c](../src/c/trigdat.c) matches as a complete 518-byte module.
Its [PCExhumed table](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/trigdat.cpp)
agrees with all 2,048 [computed angles](../tools/angle_table.py). The
data and adapted octant logic are covered by [GPL version 2](../licenses/GPL-2.0.txt).
`GetMyAngle` returns a 16-bit result. Its first octant indexes the table
by byte displacement after a wrapped 32-bit scale and signed division.
`AngleDelta` calls [abs](../src/c/abs.c), which matches seven instruction
bytes before linker alignment.

## Movement

[move.c](../src/c/move.c) adapts the game tick, underwater gravity,
target validation and sprite pools from [PCExhumed](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/move.cpp)
under [GPL version 2](../licenses/GPL-2.0.txt). Both retail builds run
the level 20 finale check. The September tick returns after regeneration.

The 27 verified movement entries total 4,072 instruction bytes and
168 LE records in each retail release. September has 26 entries, 3,820
instruction bytes and 156 records. All three totals include 18 inline
bytes in `FindPlayer` and six in `MoveCreatureWithCaution`.

`BelowNear` follows the sector links downward after `BuildNear`
populates the nearby list. It uses the last floor within 5,120 units
above the sprite. A sprite collision uses the hit sprite's height
coordinate instead.

`MoveCreatureWithCaution` restores the previous position on unsafe
sector changes, turns 256 angle units and resets horizontal velocity.
It rejects floor steps larger than 15,360 units. Its final jump shares
the seven return bytes of `BelowNear`.

`AboveNear` follows each nearby sector
to the top of its stack and tests the distance against 2,040.
`GetUpAngle` uses the low 32 bits of the squared horizontal distance
and shifts the signed height difference twice. The retail-only
`FindSectorCenter` averages the wall vertices. Its Watcom declaration
keeps Y in EBX across the store to X and emits no instructions.

The angle between two sprites, three pool routines and creature chunk
creation account for 932 of those bytes and 42 relocations per retail
release, or 856 bytes and 37 relocations in September. Both versions
initialize 50 weapon sprite slots. September reuses slot zero. Retail
cycles through all 50 and destroys any previous animation before reuse.
The chunk pool holds 75 sprites. An occupied slot produces a diagnostic
and a failed allocation.

`clipwall` tests an inclusive bounding box after sorting the two axes
independently. `GetSpriteHeight` multiplies the signed tile height by
four times the unsigned sprite scale. `FindPlayer` checks the distance
on each axis and then tests visibility. A negative caller index skips
the turn toward the first visible player.

`SetQuake` attenuates by distance and retains the stronger shake for
each player. At zero distance it skips both clamps. The branch at byte
171 jumps to the last six bytes of `FindPlayer`, starting at byte 329.
The [shared return check](#shared-engine-returns) verifies both layouts.
The Watcom declarations for wall Y and the sprite pointer emit no code.

### Snake targeting

[Five snake routines](../src/c/snake.c) account for 706 instruction bytes
in retail and 705 in September, with 45 LE records per release.
`FindSnakeEnemy` scans the head sprite's sector and chooses the smallest
wrapped difference from its heading. The difference is directional.
Ties favor the first sprite in list order. If the search fails, the
snake decrements its target field. A value below -25 redirects it to
its owner. The player indices, 50 records, free count, owner indices and
free stack fill the original 1,820-byte BSS block.

### Isolated player checks

The optional [player checks](../tools/check_player_actions.py) run the
verified weapon, movement, targeting and HUD routines in Unicorn 2.1.4.
They substitute math, visibility, turning and display calls and verify
the arguments in order. Each release covers 120 firing decisions,
25 clip refills or carryovers, six sector chains, four pitch calculations
and 128 combinations of lives and keys. Each retail release also checks
three sector centers.

Additional cases exercise 588 wall bounds, four sprite heights, 27 player
searches, eight quake strengths and six snake searches per release.
The tests preserve the compiler spacing of the two routines sharing a
return. See the [acceptance workflow](RESTORATION-WORKFLOW.md#acceptance)
for the command.

## Inline assembly

The [inline audit](../tools/c_inline.py) measures compiler output with
and without diagnostic markers. The [measurements](../tools/inputs/c-inline.json)
use half-open ranges within the OMF CODE contribution. They only subtract
from C coverage. The verifier checks their digest against the expanded
source, public entries and unmodified object code, then maps each measured
range into the verified function. It counts shared instructions once.

| Module | Measured instructions per release | Bytes |
| --- | --- | ---: |
| [engine.c](../src/c/engine.c) | Ten absolute values, DOS mouse calls, print screen, VGA mode, plane and palette writes, pixel access, fills, scaling, stereo copies, fixed-point division, square root, reciprocal, shade scaling, tile marking, rotation and slope products, tile swaps, horizon scaling, viewport copies, map and tile bitset clears, VESA and VGA mode selection | 956 |
| [accss.c](../src/c/accss.c) | DOS attribute query, write permission and error conversion | 28 |
| [lseek.c](../src/c/lseek.c) | DOS seek, two word stores and carry transfer | 15 |
| [isatt.c](../src/c/isatt.c) | DOS device flags and carry transfer | 10 |
| [qread.c](../src/c/qread.c), [_clse.c](../src/c/_clse.c), [unlnk.c](../src/c/unlnk.c) | DOS read, close and unlink, six bytes each | 18 |
| [gtctm.c](../src/c/gtctm.c) | DOS date and time interrupts and register packing | 44 EU only |
| [cdaudio.c](../src/c/cdaudio.c) | Video mode reset on a missing MSCDEX driver | 2 EU only |
| [light.c](../src/c/light.c) | Five absolute values in `TintPalette` | 30 |
| [fish.c](../src/c/fish.c) | Three absolute values in `FishBitesEnemy` | 18 |
| [mummy.c](../src/c/mummy.c) | Two absolute values in `CheckMummyRevive` | 12 |
| [status.c](../src/c/status.c) | Ammunition counter distance in `MoveStatus` | 6 |
| [runlist.c](../src/c/runlist.c) | Three absolute values in `CheckRadialDamage` | 18 |
| [move.c](../src/c/move.c) | Three absolute values in `FindPlayer` and one in `MoveCreatureWithCaution` | 24 |
| [map.c](../src/c/map.c) | Two absolute values and 22 fixed-point multiplies with a variable shift | 122 |
| [mathutil.c](../src/c/mathutil.c) | Four rounded fixed-point multiplies, one division and a square root | 145 |
| [wad.c](../src/c/wad.c) | Watcom 10.0 `malloc.h` stack adjustment in `WAD_AddFile` | 2 |

[Build's PRAGMAS.H](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginera/PRAGMAS.H)
supplies the Build instructions, including the shared [klabs](../src/c/buildaux.h).
The angle routine adapts [Lot7P's octant calculation](https://github.com/fgsfds/Lot7P-RE/blob/d1cb55e699ab49e1e7e268739df0d8ced987b065/src/c/angle_and_sqrt.c)
to the fractional `radarang` table. The mouse interface follows
[Deer's engine](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/build/engine.c).
See [BUILDLIC.TXT](../BUILDLIC.TXT) for the Build terms.

The complete palette object matches all 22 entries. The DOS code uses
six-bit channels and narrows the first magnitude comparison to a signed
word. [PCExhumed](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/light.cpp)
also uses `klabs` but has different channel limits.
