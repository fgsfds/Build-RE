# Watcom runtime sources

The pinned WCC386 10.5 compiler builds the C members except
[scale](scale.c), which uses Watcom 10.0b in the full build. File stems follow the original
`CLIB3R.LIB`, `MATH387R.LIB` and `EMU387.LIB` members. The small model, register calling convention and
one-byte structure packing matter here. The last CPU switch wins.

## Compiler options

The bundled compiler adds `/ms /r /zp1 /5r /bt=dos` to `/4r /s /or`.
[WMAKE](../conventional/runtime.mak) also selects the original member
names and suppresses dependency and default library records. Most CLIB3R
members have the `3sOc` model record produced with `/fpc`. The math library
and `chipbug` use `/fpi87`. Keep the compiler's default floating-point
mode for `chk8087` so the inline assembler accepts x87 operations. The
same mode preserves instruction order in `fseek`, `grownear`, `hook387`,
`nmalloc` and `open`.

The native verifier compares the entire object when possible. Thirteen
members need public aliases. Five more differ in the model record and
three in the boundaries between records (`chipbug`, `sbrk386` and
`tzset`). These members still have to match the original sections,
symbol offsets and ordered fixups.

## Origin

The full WMAKE build uses [Fate's startup-state sources](https://github.com/fgsfds/Fate-RE/tree/9ab1b9ed8ba32391517fa1788cb5d5d0018771ad/experiments/conventional)
for CRWD386, ENVIRON, ARGCV386, _8087386, STINIT and SEG386. Each WASM
object matches the complete Deer archive member, including DGROUP order
and the unused external in _8087386. The [makefile](../conventional/runtime.mak)
also assembles Deer's CHIPVAR and FLTUSED. The bundled build keeps NASM.

The C starting point was the matching reconstruction in
[Fate-RE at 969ecd65](https://github.com/fgsfds/Fate-RE/tree/969ecd653a9a24c445f7f29fddac38516a4bc82f/src/runtime)
by the same project owner. The files here were adapted for Deer's actual
members, symbols and register conventions. Deer rebuilds every CLIB3R member
it uses. The 149 members with code span 152 placements because two
routines occur twice and the startup trap has its own code segment.
Twelve more supply initialized data or callbacks. Three reserve BSS
and one publishes the absolute DOS selector marker. The archive remains
the comparison input.

[fputc.c](fputc.c) also uses the [Fate stream writer at 213bacc4](https://github.com/fgsfds/Fate-RE/blob/213bacc4ab3c1229a8da2c7e9de0750d1151b949/src/runtime/stdio_write_character.c).
Keeping the carriage return slot, character and next pointer live through
the count update lets Watcom save EBP and load the capacity itself.
Deer binds its own allocation, error and flush helpers.

The byte and word port routines use the intrinsic wrapper technique from
EPB-RE's [portbyte.c](https://github.com/fgsfds/EPB-RE/blob/d0774e0f782827b8f163d7dfcee244d9132c5e81/src/runtime/portbyte.c)
and [portword.c](https://github.com/fgsfds/EPB-RE/blob/d0774e0f782827b8f163d7dfcee244d9132c5e81/src/runtime/portword.c).
Deer keeps four separate CLIB3R members. The C wrappers export the original
names and return the intrinsic results. Watcom emits the register saves,
the input zero extension and the IN or OUT instruction of the required width.

| Fate source | Deer members or declarations |
| --- | --- |
| `c_runtime_main.c`, `random.c`, `signed_division.c` | `cmain386`, `rand`, `div` |
| `dos_descriptor_mode.c`, `library_helpers.c` | `filelen`, `getch`, `gtche`, `min`, `tell` |
| `ascii_lowercase.c`, `stdio_helpers.c`, `stdio_write_character.c`, `rtstream.h` | `tolower`, `toupper`, `flushall`, `fputc` and stream types |
| `memory_copy.c`, `far_memory_copy.c`, `string_length.c` | Intrinsic wrappers for `memcpy`, `fmemcpy`, `strlen` |
| `string_format_helpers.c`, `tokenize.c`, `port_word_io.c` | `strncmp`, `strncpy`, `strtok` and port I/O |
| `dos_interrupt.c` and its register definitions | Separate `int386` and `intx386` wrappers using [Deer's DPMI types](../dpmireg.h) |
| `allocate_stream.c`, `recycle_stream.c` | `allocfp` and its stream recycling and purge entries |
| `parse_stdio_mode.c`, `open_stdio_stream.c`, `close_file.c` | `fopen` with private open and reopen helpers |
| `stdio_close.c`, `make_temporary_filename.c`, `close_stream_resources.c` | `fclose` and temporary file cleanup |
| `close_streams_from_index.c` | `ioexit` and `fcloseall` |
| `stdio_read_items.c` | `fread` with the DOS block and text paths |
| `stdio_write_items.c` | `fwrite` with Deer's direct writes and text-mode buffering |
| `flush_stream.c` | `flush` with Deer's short-write handling |
| `seek_stream.c`, `seek_within_buffer.c` | `fseek` with the private buffer adjustment entry |
| `stdio_read_character.c`, `stdio_helpers.c`, `refill_stream_buffer.c` | `fgetc` with both refill entries |
| `seek_dos_descriptor.c`, `dos_descriptor_mode.c` | `lseek`, `isatt` |
| `read_descriptor.c`, `dos_stream_write.c` | `read`, `qwrit`, append seeking in `write` |
| `write_buffer_size.c`, `write_carriage_return.c`, `write_partial_result.c` | Text translation in `write` |
| `near_malloc.c`, `dos_free.c` | `nmalloc`, `nfree`, shared heap region layout and entry aliases |
| `environment_lookup.c`, `compare_ascii_case.c` | `getenv`, `stricmp`, `strnicmp` with Deer's byte registers and exported aliases |

[Descriptor creation](open.c) adapts
[Fate-RE's open_file.c at 53196922](https://github.com/fgsfds/Fate-RE/blob/53196922fe2cc4d115e2e3793643f6cd08468169/src/runtime/open_file.c).
Deer checks exclusive access together with creation, clears the masked
permission bits and keeps the newly created handle when sharing is zero.
The same member supplies the device IOCTL path in `__set_binary`.

[Stack availability](stack386.c) uses the entry convention from
[Fate-RE at 880ee95b](https://github.com/fgsfds/Fate-RE/blob/880ee95b3cecb3b9de0e7f89bf5b396c014b294e/src/runtime/stack_available.c).
Deer needs a volatile limit so the compiler reads ESP before changing the stack.
Both startup and the descriptor writer call this entry. The [format
installer](setefg.c) sets the floating-point callbacks for formatted I/O.
These two former address-named C routines now build as complete runtime
members. The alignment byte following the stack query stays separate.

The allocation, open, close and shutdown paths use
[Fate-RE at 44d8dad3](https://github.com/fgsfds/Fate-RE/tree/44d8dad39728b8d4d833581ecb2d16896b86dff4/src/runtime).
Deer keeps the private helpers inside each CLIB member. The
[stream table](iob.c) comes from the Deer object. Twenty packed records
occupy 520 bytes. Five start with DOS handles and the others are available
to [the allocator](allocfp.c). A filename suffix, default file mode and
pointer to the open list follow the table. The closed list starts in BSS.

[Startup](initfile.c) makes the error stream line buffered and allocates
links for the five initialized records. [Descriptor modes](iomode.c) use
a separate array of twenty words. The initial pointer targets this array.
The first query for handles 0 through 5 checks for a device and remembers
the result in the high byte of the mode's low word.

The stream read, write, flush, seek and device checks above use
[Fate-RE at b9f8f57c](https://github.com/fgsfds/Fate-RE/tree/b9f8f57c4f0d746c0145f954b603f1208db7d1bd/src/runtime).
Deer groups the three character-reading entries into a single object.
The [flush routine](flush.c) advances the cursor after a partial write
and retries the unwritten tail. A zero-length result sets error 12.
On input, it rewinds by the unread byte count for a regular file and
skips the seek for a device. Both paths reset the stream cursor and count.

The descriptor routines adapt [Fate-RE at af69d861](https://github.com/fgsfds/Fate-RE/tree/af69d861d8ca086d79b933e905d81c2d779540b0/src/runtime).
The [reader](read.c) keeps the total in ESI. A binary read makes one DOS
call. A text read drops carriage returns in place and tries to fill the
vacated space unless the descriptor is a device. At Ctrl-Z it rewinds by
the number of bytes read past that marker. The DOS count stays in a
separate frame slot for that calculation.

The [raw writer](qwrit.c) and the [translating writer](write.c) both
[seek to the end](rtwrite.h) in append mode. DOS supplies the position
in DX:AX. The inline seek rotates carry into bit 15 of DX. The compiler
shifts that word up and fills the low half of EDX from AX. Only the
translating writer checks permissions and inserts a carriage return
before a line feed in text mode. It uses a 512-byte stack buffer when
there are at least 560 bytes free and a 128-byte buffer down to 176
bytes free. Either inserted or original bytes can fill a chunk.
On a short write it sets error 12 and adds the DOS count to the source
bytes already covered by full chunks.

The [block reader](fread.c) consumes buffered input first. Large direct
reads round down to a multiple of 512 bytes unless the buffer mode
requires an immediate read. In text mode, CR consumes the following
byte and Ctrl-Z sets EOF. The copy uses the register staging technique
from [Fate's player status code](https://github.com/fgsfds/Fate-RE/blob/a7646b872fff3aebd25f34c8a8768206ad4cad8d/src/fate/adjust_player_status.c).
The saved input pointer in ESI is the source of the intrinsic copy.

The [block writer](fwrite.c) copies into an existing buffer or writes
directly in multiples of 512 bytes when possible. A positive partial write
advances the source by the reported length. A zero result sets error 12
through the runtime's errno pointer. Text output temporarily changes line
buffering to unbuffered mode and flushes after restoring line buffering.

The heap routines adapt [Fate's near heap](https://github.com/fgsfds/Fate-RE/tree/f71a4dbf568d9eda697b7d3f8eefe2691e654284/src/runtime).
[Allocation](nmalloc.c) restarts at the heap head if the request could
fit before the current region. It tries to grow DGROUP once before
asking the memory hook to retry. [Free](nfree.c) ignores null and
first checks the region used for the previous release. Both routines
use Watcom's `__segment` cast on a near pointer to pass DS to the
low-level heap functions. The compiler emits both selector reads.

The [heap walker](nheapwal.c) resumes at the address saved in a packed
14-byte record. A block starts with a size word. Bit zero marks an
allocation and an all-ones tag ends the region. The first block follows
the [44-byte region header](rtregion.h). The public wrapper and helper
share a single object.

[Resizing](nrealloc.c) tries to expand in place before the DPMI and
fresh allocation paths. The DPMI service receives the tag address.
If a new allocation fails, the final expansion request restores the
previous size.

[In-place expansion](nexpand.c) consumes adjacent free nodes, splitting
the last one only when another free header fits. Shrinking releases the
new tail through `_nfree`. The small-model caller always passes DS and
can ask for one DGROUP extension. Both public wrappers start at byte
zero. Watcom moves the first block of `_nexpand` ahead of the helper,
then resumes it at byte 455. Moving the forwarding definition changes
that layout. The code follows Deer's 560-byte member. Open Watcom's
[near wrapper](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/heap/c/nexpand.c)
and [heap resize code](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/heap/c/_expand.c)
helped identify the return values and retry logic.

[Heap growth](grownear.c) has nine entries, including five private helpers.
An extension contiguous with the last region reuses its end marker.
A separate range gets a new header in address order. Both paths mark
the new block allocated before passing it to `_nfree` for coalescing.
The DPMI path saves the handle and fallback selector in the eight bytes
before the region. Keep the previous break live in EBX across the size
update. The register constraint emits no instructions.

[Break adjustment](sbrk386.c) and [debugger notification](enterdb.c) adapt
`adjust_break.c` and `notify_debugger.c` from
[Fate-RE at 58b153fb](https://github.com/fgsfds/Fate-RE/tree/58b153fbc338bfddf0701803d8a5b050b540335a/src/runtime).
Deer passes the DPMI size in BX:CX and uses the small-model ABI for
`__brk`. Both heap members use `/ol` and share the [extender services](rtbreak.h).
The selector limit is inclusive. C adds one to recover the first byte
outside the segment. The debugger entry takes a far pointer in DX:EAX.
The jump after INT 3 skips a six-byte signature. Its eight instruction
bytes in the two pragmas count as inline assembly.

The read-only seek path first tries to advance or rewind the buffered
cursor. When that fails, a relative seek subtracts the unread byte count
saved before the helper cleared the buffer.

The additional string and far-memory wrappers, delimiter map, stream and
heap routines were recovered by comparing Deer's library members with
Watcom compiler output. Empty register bindings specify the Watcom ABI.
The compiler expands intrinsic calls. The small instruction sequences
needed for hardware access, stack allocation and register preservation
are counted separately.

## Near string copy

[The small-model copy](strcpy.c) comes from the two 31-byte placements
of Deer's CLIB3R member. [Fate's register mapping](https://github.com/fgsfds/Fate-RE/blob/3fbf4f011dc93407d7a122b2197420eb130be065/src/runtime/strcpy.c)
and [Open Watcom's 386 implementation](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/string/c/strcpy.c)
confirm the pair loop and its inline calling convention. Watcom resolves
both local branches and saves ECX around the loop. Each placement has
28 bytes of hand assembly and three compiler-generated bytes.

## Decimal input, radix output and substring search

[atoi](atoi.c) and [atol](atol.c) share a [decimal loop](rtparse.h) compiled
with `/ol`. Both use the same two references to `__IsTable`. The unsigned
accumulator also handles the magnitude of the most negative input.
An empty register binding keeps the product in EBX.

[itoa](itoa.c) and [ltoa](ltoa.c) each put a 37-byte alphabet before the
unsigned entry. All 101 instruction bytes per object come from WCC386.
[The shared register bindings](rtdigits.h) follow [Fate's revision](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime)
of Deer's conversion loops. A single unsigned remainder expression emits
`DIV`. EAX then holds the quotient and EDX the remainder. The int
version stores the quotient through EBX. The long version stores the
remainder and keeps the quotient in EAX. The later Open
Watcom [int](https://github.com/open-watcom/open-watcom-v2/blob/master/bld/clib/convert/c/itoa.c)
and [long](https://github.com/open-watcom/open-watcom-v2/blob/master/bld/clib/convert/c/ltoa.c)
sources also use these two register conventions.

The [base parser](strtol.c) shares a private conversion loop between
`strtol` and `strtoul`. The 35 dwords in DATA hold the largest
multiplicand for each base from 2 to 36. The test for wraparound also
catches overflow in the final addition. An empty conversion puts the
end pointer back at the original text, including any whitespace and sign.
The parser and [atexit](atexit.c) use the same `/ol` switch as the
decimal input loops.

The [substring search](strstr.c) returns the input for an empty pattern
and uses `strchr` for a single character. Longer searches use Watcom's
inline string intrinsics, so the compiler emits all 190 bytes.
The comparison with [Fate's runtime](https://github.com/fgsfds/Fate-RE/tree/7ed10a023a1b5014c60165f90ff7f2f1027a1774/src/runtime)
covered `atoi.c`, `digit_tables.c`, `format_radix.c` and `strstr.c`.
Deer's loops and bindings were matched against its own CLIB3R members.

## DOS startup and shutdown

[Argument setup](initargv.c) calls the same private splitter twice. The first
pass counts tokens and measures the original command line. The second writes
the strings and token pointers into a single allocation. The program name
comes from the loader. [Environment setup](setenvp.c) walks a far pointer
and builds a near copy with a per-entry ownership mask. Both members need
`/ola` for the loop and alias optimizations in Watcom 10.5.

[The callback dispatcher](inirt386.asm) runs the XI entries in ascending
priority and the YI entries in descending priority. Each six-byte slot
holds a state byte, priority and callback pointer. [The stack checker](stk386.asm)
publishes its own priority-32 selector initializer at XI offset 36. Its
original diagnostic, code and XI record are separate OMF contributions.
NASM writes the code fixups before those for XI. The verifier checks
the order within each segment.

[DOS startup](cstrt386.asm) adapts [Fate's startup](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/runtime/cstart.asm)
and [selector reload](https://github.com/fgsfds/Fate-RE/blob/d5d6f04884e0dfd6411483cb752708fd9acbf770/src/runtime/getds.asm)
to Deer's 10.5 member. NASM keeps all 23 external declarations and binds
the end-of-data symbols relative to DGROUP. Both the original MODEND and
the NASM MODEND32 select offset zero in `_TEXT`. The verifier checks all
18 segments and the order of the group members, symbols in each segment
and 34 fixups.

Both NASM and the [WASM build](../conventional/cstrt386.asm) include
[the same startup body](crtentry.inc), adapted from
[Fate's dual-assembler version](https://github.com/fgsfds/Fate-RE/commit/2cac815ce213741c28f7068cbb56d2aef6d94343).
The full trial uses the 10.5 segment declarations and runtime notice.
WASM reproduces all 1,867 bytes of the library member.

At startup, the program skips the runtime notice, the pointer to
`___begtext` and the console name. The DS selector lives after `__GETDS`.
These fields and the alignment account for 123 bytes of `_TEXT`. The
null-call trap in `BEGTEXT` occupies three bytes before 13 alignment NOPs.
Together the two code segments contain 607 bytes of retained instructions.

[The Pentium FDIV check](chipbug.c) supplies the priority-3 record at
`0xb4e92`. The volatile operands keep the division in the startup code.
WCC386 emits both the eight-byte tolerance and the six-byte XI record.
The original name of the private initializer stays local.

[CHIPD32](chipd32.asm) implements the checked register and memory forms
of x87 division. It tests the extended divisor and, for affected
significands, scales both operands before dividing. The 64 dispatch
pointers follow the mask table and three single-precision constants in
`DATA32`. All 1,820 code bytes are retained assembly. The 284 data bytes
receive no code credit. NASM keeps the three internal procedures private.
The verifier follows the near calls from the public entries and checks
their targets against the archive's local labels.

The [WASM source](../conventional/chipd32.asm), [division check](divmain.inc)
and [register forms](divreg.inc) adapt [EPB-RE at 8ecc9114](https://github.com/fgsfds/EPB-RE/tree/8ecc911437032014cbb051710d7e9fad980028ad/src/runtime),
which in turn used Deer-RE at `74c20855`. Deer declares `DGROUP` before
`DATA32` to keep the archive's name indices. WASM emits the three private
procedure records and reproduces the entire 2,742-byte object.

[Nonlocal jumps](stjmp386.inc) save the return address and the caller's
post-return stack pointer separately. The handler sees the target stack
before the switch. On return the helper checks the saved ES, FS and GS
selectors and replaces an invalid one with zero.

The stack checker and [heap primitives](memalloc.asm) adapt
[Fate's runtime at 013e1470](https://github.com/fgsfds/Fate-RE/tree/013e1470d6ab0e11d2302f23df760d5a6316d065/src/runtime).
The Deer allocator reads the allocated block count at region offset 24
when choosing between the free list and a forward scan. That load belongs
to the same assembly member in Deer.

The two assemblers share the code for DOS services, string operations
and conversion. The [interrupt dispatch table](intxa386.inc) has sixteen
rows of sixteen three-byte entries. The one-byte breakpoint instruction
needs a NOP before its return. The [decimal conversion table](i64ts386.inc)
stores the high dword first. Its [WASM macro](../conventional/i64ts386.asm)
multiplies in 16-bit halves to recover the carry using 32-bit expressions.
Both assemblers reproduce the two sentinels and all twenty powers of ten.

The shared [allocator](memalloc.inc) and [dispatcher](inirt.inc) use
[Fate's heap source](https://github.com/fgsfds/Fate-RE/blob/59df3ddd31325e1bf59b1d59d17e5768def93d81/src/runtime/memalloc.inc)
and [dispatcher](https://github.com/fgsfds/Fate-RE/blob/59df3ddd31325e1bf59b1d59d17e5768def93d81/experiments/conventional/inirt386.asm).
NASM and WASM choose opposite register fields for the same exchange, so
each allocator wrapper supplies its own operand order. The [stack
checker](stk.inc) saves a 16-bit selector. WASM emits the diagnostic and
selector before the initializer in the object file. NASM lists the
callback segments in reverse order in its group directive to match
the original DGROUP record.

[Hardware detection](chk8087.c) probes the default control word, delegates
the model test to [ini87386](ini87386.inc) and installs save and restore
callbacks on hardware. Its three hardware helpers account for 18 inline
bytes. The two callback returns are compiler output.

## Runtime callbacks and diagnostics

[Exit](exit.c) adapts `dos_exit.c` from [Fate-RE](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime).
The three initialized pointers occupy twelve bytes. Watcom folds the
public and private empty handlers to the same address. [atexit](atexit.c)
reserves 32 pointers and the count in BSS. The dispatcher sets the count
to 32 before invoking handlers in reverse order. This prevents a callback
from registering another handler while the list is unwinding.

[The calendar helpers](timeutil.c) use month boundaries counted from
January 1. The two 13-entry arrays include the end of the year. A rule
may specify a weekday in a given month, a Julian day or a day of year.
Week five means the last matching weekday. For a season spanning New
Year the code exchanges the two transitions and inverts the result.
Compare the [Open Watcom time calculations](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/time/c/timeutil.c).
Deer tests the daylight name and loads the calendar boundaries as signed
shorts. The original entry order keeps `__isindst_` 340 bytes after
`__leapyear_`. [mktime](mktime.c) and [localtime](localtim.c) share it.

[The scanner](scnf.c) restores all 3,121 bytes at `0x74d92`. Its two
input shims precede the sole public entry `__scnf_` by 15 bytes.
[The string reader](sscanf.c) shares the [20-byte input state](rtscan.h).
The field width lives at offset 12 and the flags at 16. At end of input,
a trailing `%n` can still report the count. The scanset reader uses the
eight bytes of `_lst_mask` in `CONST2` to address a 256-bit set.

Compare [Open Watcom's scanner](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/streamio/c/scnf.c)
for the related conversion loops and the `%hf` fixed-point format.
Deer's scanner keeps a separate 80-byte token buffer. The 16.16
conversion folds fractional digits from right to left. Other floating
conversions call `__EFG_scanf` and use `__FDFS` for single precision.
The width constraint keeps the decimal accumulator in EDX without
emitting any instructions.

[The printf engine](prtf.c) restores the 2,841-byte CLIB3R member at
`0x73eeb`. [Fate-RE's engine](https://github.com/fgsfds/Fate-RE/blob/2575053d16bfab6265ff0f3b6b3d4debca40ec25/src/runtime/format_engine.c)
provided the state layout, conversion paths and floating-point callback
convention. Compare [Open Watcom's formatter](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/clib/streamio/c/prtf.c)
for the related parser and formatting rules. Deer uses a 40-byte
conversion buffer and the 28-byte [shared state](rtput.h). The caller
supplies an empty byte for null strings. Both string writers and the
stream writer increment the count at offset 16.

Use `/ol` with explicit integer promotion for the character comparisons.
Keep the format cursor local. The three unsigned conversions share
digit measurement with signed decimal. The signed short path branches
back to `ltoa` after sign extension. The unmodified decimal path calls
`itoa`. Watcom emits the `strlen` intrinsic when padding hexadecimal
pointer components. The register constraints emit no instructions.

[The file formatter](fprtf.c) saves EOF and error flags, temporarily
buffers unbuffered output and restores the flags after checking for a new
error. The private character callback increments the count at offset 16.
[The default floating-point hooks](noefgfmt.c) share a diagnostic until
[setefg](setefg.c) installs the conversion functions.
[The fatal-error path](xmsg.c) offers the message to the debugger before
calling the startup exit routine. [strerror](strerror.c) uses 15 as the last
valid index in its 16-entry table.

## Calendar and clock

The [shared declarations](rttime.h) follow the 10.5 library in Deer.
The [DOS clock reader](gtctm.c) reads the date on either side of the
time request to catch a midnight rollover. Each date call accounts for
17 bytes of inline assembly and the time call for 10. [time](time.c)
rounds to the nearest second before [mktime](mktime.c) normalizes the
calendar and applies the time zone.

[Time-zone setup](tzset.c) reads the TZ variable and parses offsets,
zone names and daylight transitions. The two 31-byte name buffers and
the pointers in tzname belong to the same initialized segment. The
DOS cache routine toggles bit zero and writes the truth value of its
argument to bit one. Its low-byte and dword updates share the same
four bytes. The register constraints generate no inline instructions.

[UTC conversion](gmtime.c) and local time share the same broken-down
time calculation and have separate result buffers. [asctime](asctime.c)
also supplies both ctime entries. Its transposed abbreviation tables
occupy 57 bytes of CONST2. The decimal digits come from Watcom's div
intrinsic.

[Local time](localtim.c) calls the calendar converter with the day
offset between 1900 and 1970. If daylight saving applies, it repeats
the calculation with the adjusted offset. Its public wrapper reuses
a 36-byte private result.

## DOS services

[Access checks](accss.c), [vector reads](d_getvec.c), [vector writes](d_setvec.c)
and [selector reads](segread.c) adapt `dos_access.c`,
`dos_interrupt_vectors.c` and `segread.c` from [Fate-RE](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime).
The two vector services use the extender path for types 2 through 8.
Watcom 10.5 adds an operand-size prefix to 16-bit selector reads and
rejects the corresponding 32-bit destination syntax. The source spells
out those seven two-byte MOVs, each counted as inline assembly.
[INTDOS](intd386.c) preserves the output pointer while INT 21h consumes
the input registers. Its 45-byte transfer block ends by expanding carry
for [DOS status handling](dosret.c).

[The byte and dword fill routines](__stos.inc) share the
`rtfill.inc` implementation from [Fate-RE](https://github.com/fgsfds/Fate-RE/tree/b901f132e474767c48901887ea20558279d11e80/src/runtime). The
[memset entry](set386.inc) broadcasts the byte before calling `__STOSB`.
[The comparison routine](cmp386.inc) tests four dwords per pass. A mismatch
falls back to byte order to respect an earlier terminator.
[The x87 initializer](ini87386.inc) compares opposite infinities and loads
the caller's control word. All four are retained assembly.

The [interrupt dispatchers](intxa386.inc) and [descriptor I/O](io386.inc)
adapt the [Fate-RE frame](https://github.com/fgsfds/Fate-RE/blob/7ed10a023a1b5014c60165f90ff7f2f1027a1774/src/runtime/dosframe.inc)
and [transfer](https://github.com/fgsfds/Fate-RE/blob/7ed10a023a1b5014c60165f90ff7f2f1027a1774/src/runtime/dosio.inc)
sources for both assemblers. Both dispatcher entries address the same 256 interrupt
slots at offset 222. Each slot is three bytes. A NOP after INT3 keeps
the next slot aligned with the vector index.

The Build stereo renderer brackets its real-time clock changes with
[`_disable_`](disable.c) and [`_enable_`](enable.c). The disable
intrinsic emits CLI. Watcom's enable intrinsic also clears the direction
flag, so the enable wrapper keeps the original single STI as inline
assembly. Both C sources reproduce the entire CLIB3R member including
the three empty, DWORD-aligned data segments in DGROUP.

The [chain](chint386.inc), [drive](drive386.inc), [file](file386.inc) and
[status](error386.inc) helpers were reconstructed from the corresponding
Deer CLIB3R members. File services pass carry directly to the status
helper. Declare external callees before the code segment so the OMF frame
follows the target of the call. Together the six shared sources account for
1,169 bytes of retained assembly.

[dosret.c](dosret.c) adapts Fate's [DOS error translation](https://github.com/fgsfds/Fate-RE/blob/7ed10a023a1b5014c60165f90ff7f2f1027a1774/src/runtime/dos_errno.c)
and [error values](https://github.com/fgsfds/Fate-RE/blob/7ed10a023a1b5014c60165f90ff7f2f1027a1774/src/runtime/dos_errno_values.c).
The two DOS result wrappers share a return. The translator records the DOS
status and maps it to errno unless a high byte specifies errno directly.
The signed 20-byte mapping is local DATA, separate from the 124 CODE bytes.

## Runtime conventions

[rtargs.h](rtargs.h) describes the stack cursor that Watcom 10.5 uses
for variable arguments. The `printf` and `fprintf` entry points pass the
cursor to `__fprtf`. Each of `sprintf` and `vsprintf` owns a local
`mem_putc` callback from [rtput.h](rtput.h). Both names must resolve
inside their own object. `sscanf` similarly keeps its two local callbacks.

The [clock reader](clock.c) uses the same 28-byte register union as
int386. DOS service 2Ch returns hours and minutes in CH and CL and
seconds and hundredths in DH and DL. The elapsed time includes one
midnight rollover when the current count is below the saved start.
The five-byte [public entry](clockxib.inc) jumps to this member.
Its XI record calls the start-time initializer at priority 32.
[Standard I/O](stinit.asm) contributes both an XI initializer and a YI
shutdown record. [Floating-point formatting](fltused.asm) publishes an
absolute symbol and registers the format handlers.

The stream routines preserve the original buffer flags. In particular,
`fputs` restores unbuffered mode even on a failed write. `fgets` reads
the last character slot after the loop, so a caller must supply room for
at least one character and a terminator to initialize that slot.

For several file services the compiler places the function number in AH.
The inline interrupt and two rotations move carry into the sign bit
of the result. `kbhit` uses the console status interrupt and returns
the signed byte in AL. In [isatt.c](isatt.c), DOS IOCTL 4400h reads the
device flag in bit 7 of DX. In [lseek.c](lseek.c), service 42h takes the
offset in CX:DX. Two word stores save the result from DX:AX before the
carry test. These two objects contribute 10 and 17 inline bytes respectively.
The verifier checks every expansion of each inline body. In `write` the
four write interrupts, one seek and the stack reservation total 34 inline
bytes. The two reads in `read` use 12 bytes. The seek and one write in
`qwrit` use 14.

## Decimal conversions

[strtod](strtod.c) counts significant digits beyond the 17 it keeps.
The decimal exponent compensates for those digits, the fractional
places and any stripped trailing zeros. Without exponent digits, the
end pointer falls back to the exponent marker. Use `/ol` and promote each
masked flag byte to `int` for the original Watcom tests.

[Software conversion](amodf386.inc) shares the same normalizer between
`__ModF` and `__ZBuf2F`. The latter accumulates the digits in two
32-bit registers and rounds the significand to binary64.
[The single-precision helper](fdfs386.inc) rounds the low word and
rebiases the exponent. Both are original assembly members in CLIB3R.

[Formatted output](efgfmt.c) consumes eight bytes through the variadic
argument cursor. The existing format record has the precision at byte
eight, the flags at byte 20 and the conversion and padding characters
immediately after them. The static `forcedecpt` helper moves the exponent
suffix after removing unneeded zeros for `g` and `G`. WCC386 with
`/fpc /ol /zl` reproduces the three calls and their external name table.

## Math library

The source-built math members use `/fpi87 /zl`. The C sources except
[nan_inf](nan_inf.c) also use `/of`. These options preserve the original
hardware instructions, dependency symbols and frame conventions.

All 19 math code members used by Deer now build from source. The
independent link omits `MATH387R.LIB`. The bundled and engine-only
profiles still take `scale` from the archive. Only the Apogee tool
directory has the matching Watcom 10.0b compiler.

[Scaling](scale.c) uses `/fpd /oi /ol`. The 10.0b compiler emits the
original CPU check and the software division fallback twice. With the
same options 10.5 adds flag saves, changing the stack displacements and
growing the member by five bytes. The four binary64 constants clamp
positive and negative infinities before scaling.

[Digit conversion](cvt.c) estimates the decimal exponent from `frexp`,
rounds to a four-word integer and checks for a carry before formatting.
[Field formatting](ftos.c) uses `/ol`. It chooses fixed or scientific
notation, writes the exponent and right-justifies the result. Its
`MaxPrec` initializer supplies four data bytes at `0xb4d40`. The common
[conversion declarations](rtcvt.h) specify the packed table entries and
the C calling conventions shared by the input and output routines.

[Logarithms](log387.inc) provide three C and six `IF@` entries. The
error path passes its function number and argument to [log87e](log87e.c).
[Exception setup](math2err.c) copies both arguments and uses the low five
bits to index a 23-entry name table. [Error reporting](_matherr.c) calls
the selected handler and chooses the diagnostic and errno for an
unhandled exception. The two tables supply 29 string relocations in all.

The initial callback points at [a five-byte jump](__mtherr.inc) to
[the default handler](matherr.c). Its zero return requests the normal
diagnostic. These are the archive members at `0x8c18a` and `0x8c1ae`.
The preceding byte at `0x8c189` aligns the jump to a word boundary.

[Decomposition](frexp.c) and [special value output](nan_inf.c) use a
shared [binary64 layout](rtdouble.h). [Rounding down](floor.c) uses
[modf](modf387.inc) to split the argument. The same library supplies
[the leading zero test](leadzero.c), [conversion from a string](cnvs2d.c)
and the eight packed [decimal scale factors](fpow10.c).

[Integer conversion](i64ts386.inc) rounds the binary significand,
compares the integer with decimal powers, and formats four digits per
division by 10,000. Its address helper calls across 22 pairs of 32-bit words in the code segment. The verifier checks the sentinels and powers
of ten at offset `0x114`. Only 278 of the 454 bytes are instructions.

[Startup and shutdown](dosinite.inc) and [x87 truncation](fchop.inc)
adapt `fpu_startup.asm` and `chp.asm` from
[Fate-RE at 013e1470](https://github.com/fgsfds/Fate-RE/tree/013e1470d6ab0e11d2302f23df760d5a6316d065/src/runtime).
The original Deer objects verify the extender state, vector operands,
code, publics and all external symbol references. The other math sources
were reconstructed from the Watcom 10.5 objects used by Deer.

The [WASM wrapper](../conventional/dosinite.asm) declares the four
external routines outside the data segment. The seven external variables
use `DGROUP`. The archive marks the three-byte `mov cx, cs` at
`_TEXT:010A` as data. The wrapper spells out that instruction to preserve
the range record and the split between the two code records. NASM emits
the mnemonic. Both paths count it as executed code. The 73 bytes of
extender state are separate from the 603 code bytes.

## Software x87 emulator

The [install and removal hooks](hook387.c) adapt
[Fate-RE at 013e1470](https://github.com/fgsfds/Fate-RE/blob/013e1470d6ab0e11d2302f23df760d5a6316d065/src/runtime/hook387.c).
Deer compares the mode byte and signed service result as promoted integers.
The DPMI query puts the vendor string in ESI and the function in EAX.
The vector service receives the far handler in CX and EBX. The Windows
services, selector read, vendor query, control register operations and
DOS notifications account for 60 inline bytes across both entries.

[Fate's runtime](https://github.com/fgsfds/Fate-RE/tree/2575053d16bfab6265ff0f3b6b3d4debca40ec25/src/runtime)
provided comparisons for [heap initialization](cinit.c) (`common_init.c`),
[the process identifier](gtpid.c) (`get_psp_selector.c`), [the close
wrapper](close.c) (`close_handle.c`) and the [x87 hooks](save8087.c)
(`spawn_defaults.c`). Deer's common initializer sets the allocation
increment to 32 KiB. Both x87 hooks share one empty function. The empty
[longjmp handler](ljmphdl.c) has a separate pointer.

[Extender state](crwd386.asm) defines the DOS startup variables and
the default floating-point exception handler. NASM keeps its one-byte
handler private. The verifier checks the archive's local name, the
return instruction and the pointer at offset 61 in the 65-byte data
section. Both public handler names refer to that pointer.

[The heap switch](heapen.c) exchanges `__heap_enabled` and returns
its previous value. Both machine references point to the initialized
word at object 3 offset `0x14cdc`. This member accounts for both the
flag used by [heap growth](grownear.c) and the 16-byte routine.

The [argument vector](argcv386.asm) and [environment](environ.asm)
register their initializers at priority 32. [Coprocessor detection](_8087386.asm)
runs at priority 2. The [division flag](chipvar.asm) publishes two names
at the same address and retains the external reference to the hardware
check. These four objects define data and startup records. Their code
sections are empty.

The [control word](8087cw.c), [positive infinity](hugeval.c),
[heap growth step](amblksiz.c), [creation mask](umaskval.c) and
[character classes](istable.c) are data members. The scanner and the
number parsers share the same 257-byte table with a reserved EOF slot.

[emu387.asm](emu387.asm) rebuilds the complete Watcom 10.5 emulator.
The pinned member and the one identified in
[Fate-RE's inventory](https://github.com/fgsfds/Fate-RE/blob/dcaf5ab0157dcdc14d4908fa5d55f7d07c896d94/tools/data/historical-emu387-bindings.json)
share the same SHA-256. The routine names, handler map and coefficient
boundaries draw on [Fate's x87 sources](https://github.com/fgsfds/Fate-RE/tree/dcaf5ab0157dcdc14d4908fa5d55f7d07c896d94/src/runtime).
The [later Open Watcom implementation](https://github.com/open-watcom/open-watcom-v2/blob/9b2d603c019abc38fd23e43c9f3d9d3a2c3c52f8/bld/fpuemu/386/asm/emu387.asm)
documents the assembler design. Its state layout and dispatcher differ
from the 10.5 object. The Deer source follows the instructions and symbolic
references in the supplied 10.5 member.

Three INT 7 entries translate the exception frames into a common register
layout. The decoder walks prefixes and ModR/M operands before selecting a
memory or register handler. Arithmetic operates on 80-bit values. The
control word selects where execution resumes for precision rounding.
The `rr` macro preserves the original register-destination instruction
encoding. `wrt _TEXT` retains OMF relocations even for near branches.
There are 692 fixups. The 292 relative operands resolve within the code
object and the other 400 sites become LE records.

[386inite.asm](386inite.asm) registers two priority-one callbacks.
The ten bytes at `0x635c0` transfer control to the system functions in
`dosinite`. The byte before the jumps is linker alignment.
The XI and YI records at `0xb4e74` and `0xb4e9e` each hold two control
bytes and a relocated pointer to one of those jumps.

[Object verification](../../tools/emu387.py) compares every initialized
byte and checks the public entries, DGROUP, external names and ordered
fixups. It combines each in-place operand with its OMF displacement.
The startup member uses the older 80386 record convention. Declaring the
two external entries before the first segment preserves the original
target frame on both jumps.

The emulator's 122-byte state and the two callback records are DATA.
In the CODE segment 1,700 bytes hold constants, masks, coefficients and
248 dispatch pointers. The remaining 11,138 bytes and the two jumps
count as retained assembly.

## Verification

[Runtime layout](../../tools/runtime_layout.py) selects complete members.
[OMF checks](../../tools/omf_contributions.py) compare loaded segments,
attributes, data, public and local labels, externals, relocation frames,
targets and addends. The linker resolves alternate public names at
the same checked entry addresses. A difference fails the build.

The far copy member appears twice at `0x61987` and `0x62a66`. Both ranges
use a single newly compiled object and are checked at their own placements.
The initial seed, tokenizer pointer, delimiter masks and three heap words
come from compiled DATA. The last released region has its own BSS word. Only CODE contributes to the source percentages.

Use the [normal exact gate](../../docs/RESTORATION-WORKFLOW.md#check-several-changes-together)
to recompile and verify the complete executable. The independent WLINK trial
has its own provider list. A match in this directory alone earns no WLINK credit.
