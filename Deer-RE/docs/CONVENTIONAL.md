# WMAKE, WLINK and the extended source build

The extended profile compiles [Deer game units](#game-code), both full
Build C modules, 24 Apogee modules, twenty [Gravis modules](../src/audio/README.md#gravis-ultrasound),
all twelve [MACT modules](../src/mact/README.md)
and the [restored Watcom runtime](../src/runtime/README.md).
WMAKE assembles the [Build rasterizer](../src/build/a.asm) with WASM.
NASM assembles the x87 emulator and the remaining host runtime modules.
WLINK places all these objects in an isolated DOS/4G executable. The full Deer build then
uses the verified objects with the [exact linker](EXACT-BUILD.md).
No test host or test executable contributes bytes to the game.

WLINK now places [GF1NOTE](../src/audio/gf1note.c) directly. WMAKE
also compiles all four [GF1PATCH](../src/audio/gf1patch.c) procedures.
The exact link uses [GF1FRAME](../src/audio/gf1frame.asm) for 15 stack
instructions in the patch loader. TASM assembles the complete
CODE sections of [MIDIENG](../src/audio/midieng.asm),
[NRPN](../src/audio/nrpn.asm), [SBKLOAD](../src/audio/sbkload.asm)
and [HARDWARE](../src/audio/hardware.asm). These four Creative members
retain their library DATA. The extended exact build now supplies all
49 audio CODE sections from source. The WLINK trial still resolves the
four Creative members and GF1PATCH from the library, outside its native
coverage total.

## Local inputs

Start with the [independent original, DOSBox Staging and matching-decomp](RESTORATION-WORKFLOW.md#plan-a-batch).
Keep the compiler installations outside version control.

- Add `WMAKE.EXE`, `WLINK.EXE`, `WLINK.LNK`, `WLSYSTEM.LNK` and
  `WSTUB.EXE` to the `BINW` directory of the
  [Watcom 11.0 kit](BUILD110.md#reproduce-the-build). Use the original
  1997 tools.
- In a separate directory put the DOS Watcom 10.0b `WCC386.EXE`,
  `W32RUN.EXE`, Turbo Assembler 3.1 `TASM.EXE` and the Watcom
  `H` tree including `H/SYS`. For a 10.0a installation use the
  [historical 10.0b compiler update](https://github.com/second-impressions/watcom-compilers)
  on a private copy. The compiler update is `PTCH23.B` from `c_b.zip`.
- For the [MACT stage](../src/mact/README.md) use Watcom 10.0 GA with
  `BINB/WCC386.EXE`, `BIN/W32RUN.EXE` and the `H` tree including `H/SYS`.
  Add the Watcom 10.5 DOS assembler at `BINW/WASM.EXE` in that directory.
  The timer, diagnostics, zone allocator and controller use the bundled
  Watcom 10.5 compiler with the same 10.0 GA headers.
  The [driver](../tools/conventional.py) checks the hashes of each tool
  and header set. The compiler and header trees stay out of the repository.

| DOS tool | SHA-256 |
| --- | --- |
| 11.0 WMAKE | `059880f4a40a3e84987fbb10ec76bdb343cd8e358015fc5d41e23e555138e2dc` |
| 11.0 WLINK | `d3277fa2c242b732b6f7220ee97648aea7578e118c0b224f4942d6ffce3e60fd` |
| 10.5 WASM | `06c5bb2488d3b5f936d01c1006712ba618c8c802e1cecb8372db16d5e75adad8` |
| 10.0 GA WCC386 | `a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65` |
| 10.0b WCC386 | `2b6672b7cb109452a31cb7fd6bf6776f518f43466f66dc3efd8365708fd243c6` |
| 10.0b W32RUN | `d9028582ce7d2d7b0990d677e1947c10e0b0deaefb32d78319fbd2cea603cfcf` |
| TASM 3.1 | `80534cd6a1e2c2b4376ae3f21954c6dbfa77a6998d5e0bf8b8bee6153f3174ea` |

## Runtime providers

The [runtime makefile](../src/conventional/runtime.mak) uses the bundled
10.5 compiler with the original small-model options. WMAKE builds the
runtime C and WASM sources in a separate directory. Before WMAKE starts,
NASM supplies the two EMU387 members, `386INITE` and `EMU387`. These
objects earn only WLINK credit. The [response file](../src/conventional/trial.rsp)
names each object explicitly. The MACT recipe selects either 10.0 GA or
10.5 per module. Apogee uses 10.0b, the Gravis C sources use 10.5 and Build uses
11.0. TASM assembles the mixer, GF1 modules and AWE32 routines under WMAKE. The complete
checkout reuses the verified runtime
objects for the full link. The bundled build compiles them directly.

The [Build makefile](../src/conventional/makefile) assembles `a.asm`
with the MACT kit's WASM. The option `-nm=D:\BLDRA\a.asm` sets the OMF
module name without a second drive. The full trial requires all 10,126
object bytes to match A.OBJ. The smaller trial uses the NASM port and
checks its segment, public entries and ordered fixups. Both historical
links include the whole rasterizer. The exact link still gives the
restored C routines their own ranges and relocations.

The runtime C recipes use `/nm=$*` for the member name, `/zld` to omit
dependency records and `/zl` to omit default library references. These
flags let the verifier compare 131 of 152 WCC386 objects byte for byte.
The other 21 retain the section, public and relocation checks, including
the [explicit aliases](../src/conventional/trial.rsp). See the
[runtime notes](../src/runtime/README.md#compiler-options) for the
floating-point options.

The argument and environment setup members use `/ola`. The [stack
checker](../src/runtime/stk386.asm) contributes a priority-32 initializer
to XI and the selector and error message to `_DATA`. WLINK resolves the
[dispatcher](../src/runtime/inirt386.asm) against the XI and YI boundaries
for this link. The [division check](../src/runtime/chipbug.c) supplies
the priority-3 XI record. Its [checked division routines](../src/runtime/chipd32.asm)
use seven references to `DATA32`. WLINK resolves all 64 pointers back
into `_TEXT`. Only the code ranges count toward the progress bars.

With the MACT kit, WMAKE uses Watcom 10.5 WASM to rebuild 33 complete
CLIB3R and MATH387R objects. Compare every byte of each object, including
record order, private labels and the absolute selector marker. Only 26
of the objects contain code. The other seven define data, callbacks or
a symbol. Without this kit, NASM supplies the same routines on the host.
Both paths earn WLINK credit. WMAKE credit requires the WASM build.

The [runtime recipes](../src/conventional/runtime.mak) list every include
dependency. Pass only the target stem with the assembly extension to WASM.
WMAKE expands `$<` to the whole prerequisite list on these rules.
The two assemblers share instruction templates for 25 members. These
include the startup and floating-point routines below.

| Member | Shared instructions | WASM source |
| --- | --- | --- |
| DOS startup | [crtentry.inc](../src/runtime/crtentry.inc) | [cstrt386.asm](../src/conventional/cstrt386.asm) |
| Heap allocation and coalescing | [memalloc.inc](../src/runtime/memalloc.inc) | [memalloc.asm](../src/conventional/memalloc.asm) |
| Initialization and shutdown | [inirt.inc](../src/runtime/inirt.inc) | [inirt386.asm](../src/conventional/inirt386.asm) |
| Stack checks | [stk.inc](../src/runtime/stk.inc) | [stk386.asm](../src/conventional/stk386.asm) |
| Pentium FDIV | [divmain.inc](../src/runtime/divmain.inc), [divreg.inc](../src/runtime/divreg.inc) | [chipd32.asm](../src/conventional/chipd32.asm) |
| DOS x87 support | [dosinite.inc](../src/runtime/dosinite.inc) | [dosinite.asm](../src/conventional/dosinite.asm) |

The trial checks that WLINK starts the image at `_cstart_`, verifies
the 16-byte `BEGTEXT` segment separately and counts the three-byte trap with
the startup instructions. Both the uninitialized stack and the protected
null area in `BEGDATA` are checked outside the code counts.
WLINK omits `_edata` and `_end` from its public symbols. The verifier
derives both from the map's `_BSS` address and size, excluding the gap
before the paragraph-aligned stack.

The [floating-point output wrapper](../src/runtime/efgfmt.c) uses
`/fpc /ol /zl` to pass the packed double on to `_FtoS` without
pulling in another x87 support symbol. The [input scanner](../src/runtime/scnf.c)
uses the same flags. Check the 13 private routines, 18 absolute
references and the separate eight-byte scanset mask. The string reader
calls `__scnf_`, which dispatches floating conversions through
`__EFG_scanf` to [cnvs2d](../src/runtime/cnvs2d.c),
[strtod](../src/runtime/strtod.c) and its
[software conversion helper](../src/runtime/amodf386.inc).

The [math members](../src/runtime/README.md#math-library) use the same
small model with `/fpi87 /zl`. The link checks the complete 454-byte
`i64ts386` range. Its 176-byte power table is excluded from the code
total. The 80-byte decimal scaling table is a separate data object.

The producer builds all 19 used math code members and the eight scale
factors from source. [Scale](../src/runtime/scale.c) alone needs the
10.0b compiler in the audio kit. Its `/fpd` option generates the original
two division checks. The 10.5 compiler saves and restores flags around
each one. Full profiles count the 350 bytes as C. Bundled builds keep the
archive member and count it as precompiled code.

WLINK now uses the source-built objects for all three Watcom libraries.
The response file disables implicit library searches. The verifier alone
opens `CLIB3R.LIB`, `MATH387R.LIB` and `EMU387.LIB`. The [startup records](../src/runtime/README.md)
are assembled by WASM in the full profile and by NASM in the smaller trial.
The verifier checks BSS reservations and absolute symbols alongside the
initialized bytes. None of these data contributions earn code credit.

The [calendar helpers](../src/runtime/timeutil.c) carry two 26-byte
month tables in `CONST2`. The [heap switch](../src/runtime/heapen.c)
owns its four-byte flag and contributes 16 bytes of code. The preceding
14 bytes of linker alignment are outside that member.
[Remove](../src/runtime/remove.c) jumps to the [DOS unlink routine](../src/runtime/unlnk.c)
at `0x5e95b` in the retail layout. WLINK resolves the same `unlink_`
symbol through the source-built object.

The heap and break members
compile with `/ol`. The [debugger entry](../src/runtime/enterdb.c)
contributes 32 instruction bytes. The six bytes skipped after INT 3
are checked in the linked image and excluded from both progress bars.

The [two emulator objects](../src/runtime/README.md#software-x87-emulator)
provide the interrupt entries, initialized state and both XI/YI callbacks.
Verify every segment at the WLINK addresses and check the original
placements separately. The native bar counts 11,148 bytes of assembly
and excludes the 1,700 table bytes, including the relocated pointers.

Following [Fate's link aliases](https://github.com/fgsfds/Fate-RE/blob/5419ff8e8cc850689eebda8080bb941ff091547e/experiments/conventional/menus.rsp),
the response file names each alternate runtime entry explicitly. For
example, linking `_msize_` as `_nmsize_` prevents the library from supplying
a second copy. A diagnostic in the map fails verification. Deer places both
`fmemcpy` and `strcpy` twice. The independent link uses each object once
and receives credit for its first placement. All four copies must match
in the full image.

The two access names share the same entry. [The response file](../src/conventional/trial.rsp)
binds `_access_` to `access_`. The local callback for [file output](../src/runtime/fprtf.c)
and both private helpers in [strtol](../src/runtime/strtol.c) must resolve
within their own objects. The [printf engine](../src/runtime/prtf.c)
exports only `__prtf_`. Keep all nine private routines at their original
offsets. Of its 20 fixups, only the floating-point dispatch slot uses
an absolute address. The file writer and both string writers call the
same engine. Check the 140-byte radix limit array and the
16 error-message pointers in the respective DATA sections.

[The memory fill wrapper](../src/runtime/set386.inc) has one relative call
at operand offset 17. Declaring `__STOSB` before any segment preserves
Watcom's target frame in NASM. The [startup jumps](../src/runtime/386inite.asm)
and [math error dispatch](../src/runtime/__mtherr.inc) follow the same
rule. [The regression tests](../tools/test_runtime_layout.py) reject a
changed frame even if the call would reach the same address.

The `malloc_` and `free_` aliases resolve to `_nmalloc_` and `_nfree_`.
Each pair precedes the original DATA or BSS names in its object.
The resize entry also has two names. Watcom emits `_expand_` and
`_nexpand_` at offset zero directly. The heap manager at offset 56
sits between two blocks of the same wrapper. In the heap walker,
the two names at offset zero precede the separate helper at offset 14.
The verifier compares the ordered labels and storage along with the CODE
and all symbolic references.

For the case-insensitive comparisons, `_stricmp_` and `strcmpi_` refer
to the same `stricmp_` entry. The bounded comparison has its own
`_strnicmp_` alias. The two `mem_putc_` callbacks used for formatted
output are local symbols, so WLINK must resolve each one within its
own object. The `_lseek_` alternate name resolves to `lseek_` at the
start of the same DOS seek member. The two calls from `fseek_` to
`__update_buffer_` stay local to their object. The stream refill entries
`__filbuf_` and `__fill_buffer_` are public in the `fgetc` member.
The [descriptor reader](../src/runtime/read.c) calls `lseek_` to undo
read-ahead. Both [write](../src/runtime/write.c) and the
[raw writer](../src/runtime/qwrit.c) issue the append seek directly.
Check the relative calls in all three objects even though they add
no LE relocation sites to the linked code.

The allocation, open, close and exit paths link as whole code members.
The [stream table](../src/runtime/iob.c) is a separate data object.
Check its initialized bytes, the pointer to `___OpenStreams` and the BSS
for `___ClosedStreams` without adding any code bytes or code sites.
The character table and positive infinity use CONST2. The x87 control
word, creation mask and heap growth step use _DATA. The independent link
qualifies these complete data objects as well.

## Game code

The [scanner](../src/lexer.h) adds `is_special`, `is_alt_token`, `get_label` and
`keyword`. Its WLINK aliases select the runtime character table and `strcmp_`.
The [vocabulary](../src/script_keywords.c) supplies a literal pool in `CONST`
and a pointer array in `_DATA`. Verify each relocation independently in both
layouts. All 150 sites belong to data and stay out of the code-site count.

The viewport calls Build's `flushperms` and `setview` directly. It uses
the same packed [settings](../src/userdefs.h) as the player resets, palette
fade and distance checks. The two redraw flags follow the sync status in
Deer's data object. WLINK resolves the flags and settings through
`gamevars.obj`.

The [game makefile](../src/conventional/game.mak) uses Watcom 10.5 for
gameplay, input, sprites, geometry and drawing. Each [DOS basename](../tools/game_layout.py)
identifies one existing C source. Only whole units that need no code
corrections or padding qualify. The full build passes these freshly
verified objects to the exact linker. The bundled profile compiles the
same sources directly. WMAKE stages the same registered DOS header
names as the bundled compiler. Changing any of them invalidates the
conventional trial.

[Prediction](../src/predict_movement.c) and [correction](../src/correct_predicted_movement.c)
build as `PREDICT.OBJ` and `CORRECT.OBJ`. Correction compares the last
synchronized frame with the prediction history. On a mismatch it copies
the authoritative player state and replays input up to the local queue
end. The two units share [the player record](../src/player.h) and the
[queue and backup declarations](../src/predict.h). WLINK resolves both
slope queries, the sector update and the three collision queries to Build.
The three alignment bytes before `PREDICT.OBJ` belong to the retail layout.

The [action lookup](../src/action_lookup.c) and [name lookup](../src/action_name.c)
use the 52 pointers in `ACTNAMES.OBJ`. Both the action search and
[analog search](../src/analog_lookup.c) call the runtime's `stricmp_`.
The analog names come from `CFGTEXT.OBJ`. [Configuration defaults](../src/config_defaults.c)
use the settings, setup and player records in `GAMEVARS.OBJ`.

The [chase camera](../src/view.c) calls the game's sector lookup in
`SECTORZ.OBJ` and Build's `hitscan_` and `getangle_`. Its distance and
clock are initialized in `CFGSTATE.OBJ`. The original empty game entries
and constant returns each keep their public name and compiler-generated
body. The four CD audio entries at `0x2fdd0` through `0x2fde8` are separate
from the drive check.

The [CD check](../src/check_game_cd.c) uses eight game objects, from
[the real-mode dispatcher](../src/cd_real_interrupt.c) through [the file
search](../src/find_cd_file.c) and the missing-disc prompt. Build `CDINT.OBJ`
with `/zgp` for the far pointer passed to `int386x`. The file search saves
and restores the current DOS drive. The prompt calls `printf` and
`flushall` before polling the keyboard. Verify the [six strings](../src/cd_text.c)
at `0xa52a0` and the [availability flag](../src/cd_defaults.c) at `0xaabb8`.
Only MemCheck's first four startup bytes occupy `0xaabb4` through `0xaabb7`.

In the exact image, the drive routines and scanner call MemCheck's
`mc_fill_` at `0x61915`, which in turn calls `memset_` at `0x73370`. The
conventional trial currently links those calls directly to `SET386.OBJ`.
The verifier resolves each call independently in both layouts.

The [allocation checks](../src/mc_adjust_allocation.c) share one object
with seven Pascal entries. The client sees the address after the leading
guard and the size excluding both guards. The [record formatter](../src/mc_record_text.c)
restores the allocation after formatting it. The two-byte test compares
the first halfword directly. Wider tests use Watcom's far comparison.
The [guard pattern](../src/mc_guard_pattern.c) occupies 16 bytes in a
CODE-class segment. Verify the three original reads and exclude the
entire pattern from instruction coverage.

The [options parser](../src/mc_parse_options.c) looks up `MEMCHECK`.
`FAST` sets a flag. Other values name an [options file](../src/mc_load_options_file.c)
with a four-byte signature and 52 bytes of settings. An incomplete read
returns an error. A complete read with a bad signature reports it without
copying the settings or changing the read status. Keep the environment
name and the default `MEMCHECK.LOG` filename in separate literal pools.
Each has one initialized pointer and three following alignment bytes.

Check the [log opener](../src/mc_log_open.c) against `fopen_` inside
`FOPEN.OBJ` and the [options reader](../src/mc_read_options_block.c)
against `open_` in `OPEN.OBJ`. [The native verifier](../tools/game_layout.py)
checks the provider, public offset and original address for each runtime
alias. The two [indentation entries](../src/mc_log_indent.c) share their
output calls. The [context formatter](../src/mc_context.c) and allocation
formatter use the same 80-byte buffer. The log stream and initialized flag
occupy five bytes in a separate BSS object.

[MemCheck error lookup](../src/mc_error_name.c) uses [20 packed strings](../src/mc_error_names.c)
in 398 bytes and an 80-byte table of pointers. The log filename pointer
immediately before that table is independent. Keep the [fallback message](../src/mc_unknown_error.c)
outside the table. [Line output](../src/mc_print_line.c) calls Watcom's
`printf` through the same entry as the CD prompt.

The [game makefile](../src/conventional/game.mak) also builds the MemCheck
allocation index providers. The size-optimized [error table](../src/mc_tree_messages.c)
has 11 pointers into 306 consecutive bytes in `CONST`. `MCTERR.OBJ`
reads the pointer array in `MCTMSG.OBJ`. `MCTCOUNT.OBJ` and `MCTSTAT.OBJ`
read the [initial state](../src/mc_tree_defaults.c) from `MCTDEF.OBJ`.
The [disk capability query](../src/mc_tree_disk_rocket.c) calls
[the handle store](../src/mark_handle_store.c) directly. `MCTFMT.OBJ`
supplies the [filename patterns](../src/mc_tree_formats.c).

WMAKE builds the [checking flags](../src/mc_is_checking.c),
[logging flags](../src/mc_logging_enabled.c),
[near and far pointer tests](../src/mc_near_pointer_small.c) and
[node edits](../src/insert_handle_words.c) as four complete objects with
nine entries. Watcom shares branches across entry boundaries, including
the Pascal return that removes the pointer argument. The verifier checks
the public offsets, internal branches and ordered references before the
exact linker uses the same object for each registered function.

The [current store](../src/mc_handle_state.c) is an initialized null
pointer at `0xb4d44`, following the runtime precision setting. The
[far and near null words](../src/mc_null_bss.c) are two separate BSS
reservations. [Reset](../src/mc_reset_nulls.c) calls the far check
first and tail-calls the near check. Neither data object earns CODE credit.

The [callback initializer](../src/mc_callbacks.c) in `MCCBACK.OBJ` names
`_handle_noop` in `MCCALL.OBJ`. Watcom's game speed settings produce the
single return instruction for the [two-argument callback](../src/handle_noop.c).
The caller removes the event and allocation record arguments. Check the
12 data relocations separately from instruction coverage.

The [operation hooks](../src/mc_operation_hooks.c) at `0xad34c` start
with the no-op entry in `MCEXNOP.OBJ` and a null end hook. The
[shutdown hook](../src/mc_final_hook.c) at `0xabe48` points to the same
function selected by [a null setter argument](../src/mc_set_final_callback.c).
The [heap handler and busy word](../src/mc_heap_state.c) start at `0xabe64`.
Their [request](../src/mcops.h) passes the busy word by address.

The [stack check](../src/mc_in_stack.c) uses the exclusive bounds
`__STACKLOW` and `__STACKTOP` in Watcom's `CRWD386.OBJ`. The
[bootstrap](../src/mc_bootstrap_reset.c) clears the 20-byte
[snapshot](../src/mc_stack_bss.c) separately from the four-byte flags.
WLINK resolves `_mc_stack_state` to the low byte of `_mc_stack_flags`.

The [report slots](../src/mc_report_strings.c) and
[operation names](../src/mc_trace_strings.c) bracket the packed state.
Watcom emits 45 and 95 local pointers in `_DATA`. Resolve each LEXTDEF
against its own LPUBDEF and check the FLAT frame, including the separate
empty report strings. The first word at `0xab234` holds the exception
walker's saved code selector. The six trace labels precede the names.

The [name lookup](../src/mc_operation_name.c) copies up to 19 characters
into a [20-byte buffer](../src/mc_operation_bss.c). Its exact call uses
the second copy of `_fmemcpy_` at `0x62a66`. The independent link uses
the single `FMEMCPY.OBJ` above. The [allocation initializer](../src/mc_initialize_allocation.c)
uses `FMEMSET.OBJ` for the entire packed 22-byte record. The
[leak report](../src/mc_report_one_allocation.c) uses the same
[operation list](../src/mcnames.h) as the name table. Its
[27-byte work area](../src/mc_report_bss.c) starts at object 3 offset
`0x23ef18`. The phase byte follows the record and the counter starts
immediately after the phase byte.

The packed [MemCheck state](../src/mc_state.c) runs from `0xab7d0` through
`0xab894`. The two bulk resets start at `mc_flags0` and `mc_total_added`.
The [entry checks](../tools/test_memcheck_runtime.py) distinguish the
[client and log recursion guards](../src/mc_message_state.c). The client
guard also prevents a recursive null check during message dispatch.

Watcom resolves the heap walker, stream flush, path length and timer
against `NHEAPWAL`, `FLUSH`, `FLUSHALL`, `STRLEN` and `TIME`. The
[default startup hook](../src/mc_default_initialization.c) has its own
return at `0x88ebe`. Its initialized pointer at `0xb4874` is distinct from
the exit record at `0xb4ea4`, which calls [shutdown](../src/mc_auto_stop.c).

The [game timer](../src/start_game_timer.c) schedules
[`next_counter`](../src/next_counter.c) at 120 Hz with priority 1.
MACT's `TASK_MAN.OBJ` calls it with a [task pointer](../src/mact/task_man.h).
The callback increments Build's volatile `_totalclock`. The handle lives
in `CFGSTATE.OBJ` at offset `0x1f4`. [Shutdown](../src/stop_game_timer.c)
terminates the task only if the handle is nonzero, clears the handle
and shuts down the scheduler in both cases.

The game makefile builds `GAMEDEF.OBJ`, `CFGSTATE.OBJ`, `HUNTDEF.OBJ`, `HUNTDATA.OBJ`,
`SCORDATA.OBJ`, `SCOPDATA.OBJ`, `INPUTDEF.OBJ`, `PKTDEF.OBJ`, `CDTEXT.OBJ`
and `CDDEF.OBJ`.
Following [Fate's driver state checks](https://github.com/fgsfds/Fate-RE/blob/2499e73d2d71d3b9fc4f7c61bce28455a5ae4306/experiments/conventional/check_hmi.py)
and [menu data checks](https://github.com/fgsfds/Fate-RE/blob/656abfdbc7f8d4ea95ef4e5d22fe1bfd0b867908/experiments/conventional/check_menus.py),
verify each block at its WLINK location and in the
[original layout](EXACT-BUILD.md#hunting-state). The score setter and
scope initializer import globals from these objects. Only their executable
code and its relocations contribute to the bars.

The six [hunt text blocks](EXACT-BUILD.md#hunting-state) provide 203
named arrays from the log filename and audio diagnostics through the
score screens, weapon messages, tracks and status bar. `SCORDATA.OBJ`
imports `_score_scratch` from `TROPTXT.OBJ`. Check that WLINK resolves the
pointer to this array and the exact link restores the relocation at
`0xaa390`. `HUNTVARS.OBJ` supplies uninitialized storage for the log,
trophy hits and three weapons' saved sector heights.

[Text entry](../src/read_text_entry.c) and [the frame-rate toggle](../src/toggle_tics.c)
use the configuration block. The [slider](../src/bar.c) and text entry share
MACT's 128-byte key array. Compare the scan array, last scan and both
keyboard queue entries with the keyboard object's own bindings and exports.

The [default controls](../src/default_bindings.c) use a separate set of
59 action names, 59 pairs of keyboard bindings and 14 button slots.
Watcom shares 124 literals across all 250 pointers. Only the keyboard
table puts `Moon_Pie` before `Beer`. Its unused slots point at the shared
empty string. The pool ends after the final `C` key, two alignment bytes
before the animation strings.

[Level entry](../src/show_front_screens.c) reads the local player index
from the high word of the dword starting at `numplayers`. Check both shorts
for adjacency in the game and WLINK layouts. The current player uses the
shared 1,571-byte record. Preserve the two separate `ENTERING` labels in
[the loading messages](../src/level_entry_text.c) and reserve 44 rows
of 33 bytes for names supplied by the script. The normal path restores
the screen size after fading and flushing the MACT keyboard queue.
Demo playback uses a single loading label.

[The temporary transfer buffer](../src/dpmi_temp_buffer.c) comes from
[the DPMI state](../src/dpmi_state.c). The real-mode interrupt stack and
transfer buffer have separate DOS memory selectors. The buffer helper
rejects requests above 1,024 bytes.

The [menu cursor](../src/change_menu.c) uses `MNUDEFS.OBJ` for the visible
selection and `GAMEVARS.OBJ` for the last choices in menus 0 and 50.
[Escape release](../src/escape_key_released.c) reads scan code 1 in MACT's
key array and clears the latch in [MNUSTATE.OBJ](../src/menu_state.c).
[Reset](../src/reset_menu_state.c) writes only the first 28 bytes of the
40-byte menu actor. The active clock, trigger clock and event survive.

The [weapon tables](../src/weapon_defaults.c) hold 71 frames and the
initial state for the shotgun, rifle, pistol and bow. The rifle has a
separate set of 17 scoped frames. Verify all 39 symbols in the 1,780 bytes
before `HUNTDATA.OBJ`. The four ammunition queries use this same object.
[Game defaults](../src/set_game_defaults.c) write the packed user settings.

The [fog switch](../src/set_fog.c) saves five palette pointers in
`GAMEVARS.OBJ` on first use. The RGB offsets and initialization flag
come from [FOGDEFS.OBJ](../src/fog_defaults.c). Build supplies the
palette table and lookup generator. Check [the DOS text page](../src/binscreen.c)
against the three `CACHE1D.OBJ` entries and the [filename](../src/text_screen.c).
Initialized data and BSS receive no CODE credit.

The [animation object](../src/check_anim_started.c) combines the eleven
Deer entries using the packed stream reads from
[EPB's ANIMLIB.C](https://github.com/fgsfds/EPB-RE/blob/013d060742af3aeb8e4a4005a58d3c8727b99659/src/mact/animlib.c).
Deer calls MemCheck at the four original copy sites. The caller supplies
the animation state. The 1,043-byte contribution contains 1,027 instruction
bytes and 16 bytes of alignment. Its 139-byte literal pool ends just before
the alignment byte at `0xa3a8b`. The pointer and started flag occupy eight
bytes at `0xa9df4`.

The exact build checks all 18 calls and 31 address operands with automatic
inlining disabled. WLINK still uses [the decoder](../src/play_run_skip_dump.c)
alone until the checked copy is available there. Both compilations must
produce the same 132 bytes. Only the standalone placement counts toward
native code coverage.

The [sector animation setter](../src/set_animation.c) registers each
coordinate with [the interpolation routine](../src/set_interpolation.c).
It shares the count and pointer array with [the lookup](../src/get_animation_goal.c).

[Queue reset](../src/clear_fifo.c) clears one input, the current frame
and the entire 256-frame history. Check their extents against the packed
[packet](../src/packet.h). [Timer reset](../src/reset_time_vars.c)
writes the same Build clock that [packet timeout](../src/set_packet_timeout.c)
reads. The timeout loop updates the send timestamp for each connected player.
The two initial intervals come from [packet defaults](../src/packet_defaults.c).

The [network driver](../src/mmulti.h) exchanges a 16-byte header and a
2,048-byte buffer through `int386`. [Setup](../src/init_multiplayers.c)
reads Watcom's argument vector and converts the driver's one-based player
numbers. Check the command, player and byte count separately. The generic
command copies whole dwords, so its caller must supply the rounded length.

[Send](../src/send_packet.c) and [retransmit](../src/do_send_packets.c)
share a 16 KiB ring. As in
[EPB's MMULTI](https://github.com/fgsfds/EPB-RE/blob/9bdc7375aa8d5bd852a1a7d7a6413cf89ee9607d/src/build/mmulti.c),
sequence arithmetic and deadline addition wrap at 32 bits. The timeout and
resend tests interpret the results as signed longs. The native trial links
13 of the 14 routines. [Receive](../src/get_packet.c) also needs Deer's
MemCheck copy routine. It expects a valid peer and complete packets with
each message at most 576 bytes.

The [wall mover](../src/move_sector_walls.c) passes the X offset in EBX
and Y in ECX to Build's [rotation routine](../src/rotatepoint.c).
Check both offset arrays in the WLINK map and the calls to `rotatepoint` and `dragpoint`.

The same makefile builds `GAMEVARS.OBJ` for routines that use player,
actor, network, water-sprite and sound state. Following
[Fate's network storage checks](https://github.com/fgsfds/Fate-RE/blob/7817e66024e02b8948006d39bf0818704bf66dbb/experiments/conventional/check_netlink.py),
check the BSS reservation and the address of each symbol in the WLINK
map. Compare each import separately at its [original offset](EXACT-BUILD.md#uninitialized-game-storage).
After linking, compare each Build data import with the original ENGINE
binding. The [sound callback](../src/sound_callback.c) addresses sector
`lotag` at offset 34 and uses the actor table shared with movement. The
[lock reset](../src/clear_sound_locks.c) uses the same sample table.

[Sound startup](../src/sound_startup.c) and [music startup](../src/music_startup.c)
use the Apogee 1.1 headers. Both pass the seven fields of
[the Blaster configuration](../src/cfgvars.h) on the stack by value.
The FX driver receives the address of `sound_callback_`. Its unsigned tag
is checked as a signed index before any array access. Check both shutdown
paths against the same FX, MUSIC and MACT providers, including
`_MUSIC_ErrorCode` in MUSIC data and the variadic `Error_` in UTIL_LIB.
Use `option caseexact` in [the link response](../src/conventional/trial.rsp)
to keep Deer's `music_shutdown_` distinct from `MUSIC_Shutdown_` in the
driver. Otherwise WLINK issues W1027 and drops the second definition.

The game supplies [USRHOOKS_GetMem](../src/audio_get_memory.c) and
[USRHOOKS_FreeMem](../src/audio_free_memory.c) to MULTIVOC, MIDI and
GUSMIDI. Check each driver binding against the two game entries. The
hooks call MACT's `SafeMalloc_` and `SafeFree_`.

The Build visibility routine `cansee_` supplies `can_see_`. The scope
sprite initializer and the actor predicate are direct game providers.
[Level tile selection](../src/cache_level_tiles.c) follows the engine's
sector sprite chains and calls [sprite tile selection](../src/cache_sprite_tiles.c).
Both routines read Build's resident tile addresses (`_waloff`) and set
the same bitset (`_gotpic`) as `mark_tile`.

[Actor steering](../src/alter_angle.c) calls `get_inc_angle_` in `INCANG.OBJ`,
`scan_player_view_` in `VIEW.OBJ` and `furthest_angle_` in `FARANGLE.OBJ`.
Its wind direction comes from `GAMEDEF.OBJ`. [Background drawing](../src/draw_background.c)
uses the same packed settings as the menus and the send flag in `GAMEVARS.OBJ`.
It calls Build's `flushperms_` before `draw_menu_background_`. The debug
[slot writer](../src/store_slot.c) uses the same storage as the five
[player readouts](../src/draw_player_debug.c).

[Quote display](../src/draw_quotes.c) and [quote selection](../src/set_player_quote.c)
share the player layout, user settings and both redraw flags with other game
code. The timer and quote index are at offsets 740 and 742 in each player.
Watcom reads the index by shifting a dword loaded at offset 740. The two
text calls resolve to the same `draw_text_` entry in `TEXTPAIR.OBJ`.

[Mirror initialization](../src/initialize_hunt_mirrors.c) clears the dimensions
of tile 7059, records sectors with that floor tile and supplies a 256-byte
identity map to Build's `makepalookup_`. [Feedback initialization](../src/initialize_hunt_feedback.c)
reads `_totalclock` from `ENGINE.OBJ`. The three speech clocks live in
`HUNTDATA.OBJ` and the feedback flags and mode in `GAMEVARS.OBJ`.

The [hunting map](../src/draw_hunt_map.c) uses Build's `drawline256_`
and the same viewed player as `myos`. Check the original address even
when the import uses the alternate name `_screenpeek`. The
[overhead map](../src/draw_overhead_map.c) also imports Build's
`_picanm` for the signed sprite offsets. Its scroll and cooperative
settings both resolve through `_ud` in `GAMEVARS.OBJ`.

The [sprite mover](../src/move_sprite_engine.c) calls Build's `clipmove_`,
`changespritesect_` and `setsprite_`. The velocity helper calls the mover
directly. Both [actor height queries](../src/get_global_z.c) and
[falling objects](../src/make_it_fall.c) use the engine's `getzrange_`
and the same 71-byte actor state. Gravity comes from `GAMEVARS.OBJ`.
The falling code calls the floor test first at `0x23f74`, then the ceiling
test at `0x23f28`. After WLINK finishes, verify the exact linker's game
and engine targets against the named entries to catch swapped calls.
[Underwater player sprites](../src/move_dummy_players.c) use the player
layout shared with the mover and call Build's `deletesprite_` and
`setsprite_`. Both network player searches read `connecthead` and `connectpoint2`
from `GAMEVARS.OBJ`. The two sector loops call the game providers that
add and remove interpolations. Keep the two initialized counters in
`GAMEDEF.OBJ` and the three arrays in `GAMEVARS.OBJ`. Only the
[fixed-point interpolation loop](../src/do_interpolations.c) requires
`/ol /ot` in this group. Its six inline bytes stay in the assembly total.

The [random selector](../src/select_random.c) seeds the DOS generator
once in single player. Multiplayer calls Build's `krand`. WLINK resolves
both `game_random_` and `hunt_random_` to `select_random_`. Check the owner
of each exported symbol and the actual operands, following
[Fate's menu lifecycle checks](https://github.com/fgsfds/Fate-RE/blob/670129fb1d3f1c9ba7a76b3755933f3fbe3ff88f/experiments/conventional/check_menus.py).
The [range setup](../src/initialize_range_targets.c) resets the shared hit
counter, changes sprite status via Build's `changespritestat_` and takes a
short speed from [the range helper](../src/random_target_speed.c).
The game alias `config_clock_` resolves to [Watcom's clock entry](../src/runtime/clockxib.inc).
Its five-byte jump and XI startup record both target [the clock object](../src/runtime/clock.c).

The [game response file](../src/conventional/game.rsp) uses WLINK aliases
for the names found in each subsystem. For example, `_sprites` resolves
to Build's `_sprite`, the map arrays use Build's `_show2dsector` and
`_show2dwall`, and `_last_scan` resolves to MACT's `_KB_LastScan`.
The verifier checks the owning module and the exported address before
resolving each operand. The game calls `CONTROL_DefineFlag_` in the
source-built [controller](../src/mact/control.c). The full WLINK stage
has no MACT386 archive on its drive. The game alias `long_to_string_`
resolves to the signed entry in [ltoa.c](../src/runtime/ltoa.c). Each
radix conversion object starts with a 37-byte digit table. WLINK checks
both tables and only the remaining 101 bytes per object count as code.

[Level entry](../src/reset_pre_stats.c) calls the weapon and inventory
resets and clears the same sprite queue used by `SPRQUEUE`. The game
owns the end-of-game and earthquake bytes. Build provides the random
seed. [Palette fading](../src/palette_fade.c) reads the player's palette
and the game brightness setting, then calls Build's `setbrightness`.
Its 14-byte inline VGA retrace wait remains assembly.

Following [Fate's keyboard and menu link](https://github.com/fgsfds/Fate-RE/blob/44ebec65f8076af4a49f71b2e03221e79362c3c5/experiments/conventional/check_menus.py),
verify complete tables along with their code. In Deer, the initials
reader starts after a 35-entry switch table. Its 64 relocation sites
count toward the site total. Of the 657 linked bytes, 517 contribute
to code coverage. The other 140 are data. The [hidden key handler](../src/handle_hunt_keys.c)
has six dispatch entries and 307 code bytes. It reads the MACT scan array,
advances the step in the hunting defaults and calls the map and frame-rate
toggles. Both text drawing entries in
`TEXTPAIR` share a single object and count once.

## Run a full checkpoint

Use the `$rekit` variable from the workflow. Replace the three example
installation paths with the local directories.

```powershell
$wc = 'C:/Watcom110'
$audio = 'C:/ApogeeTools'
$mact = 'C:/Watcom100'
python tools/restore.py batch --finish --watcom110 $wc --apogee $audio --mact $mact --rekit $rekit --build work/full
python tools/restore.py doctor --build work/full
(Get-Content work/full/coverage.json -Raw | ConvertFrom-Json).mact
```

The top-level report describes the bundled build. The `watcom110` key
covers Build alone, `apogee` adds the audio sources, `mact` adds the MACT
sources and `wlink` records the independent link. To run the smaller
Build and Apogee trial, omit `--mact`. The smaller trial leaves out the
game units because some of them call MACT. Each profile counts a given
CODE byte at most once.
The game is never launched.

For the SFX and MIDI drivers, see the [source notes](../src/audio/README.md).
To repeat the independent inline experiment use the following command.
Add `--write` only when refreshing the [inline sites](../tools/data/audio11.json)
and [link measurements](../tools/data/wlink-trial.json) after changes to
the participating sources or recipes. Recheck the full image afterward.

```powershell
python tools/conventional.py --watcom110 $wc --apogee $audio --mact $mact --rekit $rekit
```

The full audit also checks the [MACT inline sites](../tools/data/mact10.json).
Use all three kits with `--write` to refresh the joint WLINK report.

## What the checks establish

1. The [producer](../src/conventional/makefile) builds in an empty staging
   directory. Only sources, recipes, compilers, headers and required libraries
   enter that directory. NASM runs on the host. DOSBox Staging runs WMAKE
   and WLINK windowlessly and exits before a new process starts.
   The producer never reads the original game, placement lists or Build
   objects. The [response file](../src/conventional/trial.rsp) lists the
   restored modules explicitly before the remaining library providers.
2. The verifier checks the provider of every public and static label, segment
   extents and native operands against WLINK's map. Object references supply
   the symbol names, frames, target methods and addends. Every linked code
   byte and each LE field is validated. Seven bytes in four initialized-data
   segments fall outside all LEDATA and LIDATA records. The map verifier
   checks the exact positions of these gaps and permits no fixups in them.
3. The same modules must also reproduce Deer's original CODE placements,
   relative calls and LE sites. The verifier counts each original site once,
   including cross-page fields. CODE spans use the restoration table's
   byte denominator. Site coverage uses unique relocations in LE objects
   one, two and four. Object two holds only the 93-byte MACT joystick
   routine. Its five sites include the axis mask read and the four counter
   stores. The five public variables reserve 17 bytes without initializing
   them. Verify the uninitialized range, symbols and lack of relocations.
   Ignore WLINK's fill in this range. The exact build checks the 17 bytes
   against the original, including their zero values.
   The [temporary host](../src/conventional/host.c) supplies an entry
   point and timer callback. Only the toolkit build without MACT and the
   game uses the host's memory hooks. Never run this image.
4. The [audio verifier](../tools/audio_layout.py) compares loaded sections,
   statics, public labels, externals and ordered OMF fixups. It resolves
   external declaration numbers to names. GUS debug information can reorder
   the declarations. Historical Watcom data padding between string literals
   and five pairs of fields is specified separately. Only DATA gaps are
   eligible. No instructions or relocated fields are filled this way.
   GF1 far types reproduce the original segment declarations and BSS
   alignment. The verifier requires the empty FAR_DATA segment and rejects
   storage, labels or fixups involving it. The voice state, the configuration
   string pointer and the referenced initialization list match in full.
   Watcom 10.5 reproduces all 9,268 bytes and 522 ordered operands in
   GF1NOTE. The compiler alone selects the original stack slots in
   note-on. Loading a balance or envelope byte through a cleared
   accumulator preserves the original zero extension. The 16-byte
   vibrato table stays outside the instruction count. The marker
   builds identify five bytes of flag and interrupt instructions
   inside note-on and 94 inline bytes across the complete member.

   In GF1PATCH the raw compiler still exchanges the layer limit and
   waveform cursor at EBP-34h and EBP-3Ch. The two local file reads
   write 96 bytes at EBP-CCh and 47 bytes at EBP-6Ch. Both end below
   these slots. TASM builds paired MOVs with width assertions. Before
   relocation the verifier requires a matching compiler instruction,
   identical registers and direction, and no intersecting field at each
   site. It joins the untouched compiler ranges with the 15 complete
   assembled instructions in the loader [0xe8, 0x57c). All 1,555 bytes
   and 41 fields must match. The 45 assembled bytes count as guarded.

   For MIDIENG the verifier checks all 7,284 bytes of CODE, 16 exports,
   71 direct calls, seven indirect calls and 227 ordered absolute fields.
   The 157 external references and 47 CODE references take their frame
   from the target in MetaWare. TASM uses the FLAT group. All 23 DATA
   references use FLAT in both objects. The archive supplies the original
   1,424-byte DATA section, including two SysEx callback addresses.

   The controller tables have 12 and 33 case entries. Each table follows
   an indexed jump and three alignment bytes. The verifier checks the
   bounds, the relocated base and each target, including the shared
   default. These tables and their alignment account for 186 bytes in
   the Creative data total. The remaining 7,098 bytes count as assembly.

   For NRPN the verifier checks all 2,808 bytes of CODE and the
   initializer's three callback addresses. Each pointer store has two
   ordered operands. There are 13 calls within the member and 19 to
   the register helpers. Of the 149 fields, 60 reference CODE, 13
   reference the original 580-byte DATA section and 76 reference
   externals. The two switches have 34 and 21 cases. The 220 bytes
   of targets and one alignment byte leave 2,587 bytes of assembly.

   SBKLOAD has 4,884 bytes of CODE, 15 exports and 13 internal calls.
   The 149 ordered fields comprise 35 references to CODE, 11 to the
   original 520-byte DATA section, 77 references to external storage
   and 26 calls to MIDIENG. The generator switch accounts for 34 dword
   targets and one alignment byte. The remaining 4,747 bytes count as
   assembly.

   For HARDWARE the verifier checks all five exports, 13 internal calls
   and 2,660 bytes of CODE. Its 154 ordered OMF fields include 111 calls
   to the register routines, 25 absolute external operands and 18 local
   references to DATA. The local references use the FLAT frame in both
   objects. They address the two boundary markers and the 128-word banks
   at offsets 4 and 260 in the original 520-byte DATA section.
   The exact build verifies the entire final payload, including padding.
5. The inline audit first compiles every assembly helper in isolation.
   Two marker builds locate the actual expansions in optimized code and
   require unchanged entry points, unrelated instructions and references.
   The verifier checks each measured instruction against its isolated bytes.
   CI can replay the source and site checks with the pinned library alone.
