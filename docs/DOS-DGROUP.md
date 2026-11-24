# Typed DOS DGROUP source

The DOS load-image interval `[0x2620,0x29ee)` contains 974 stored DGROUP
bytes. Nine symbolic assembly modules restore 970 bytes in named fields.
Four bytes remain unclassified and outside the source registry. No data in
these modules receives instruction credit or carries an MZ relocation.

| Source | DS interval | Bytes |
| --- | --- | ---: |
| `dos_dgroup_strings.s` | `[000,1c2)` | 450 |
| `dos_dgroup_pointers.s` | `[1c4,1ee)` | 42 |
| `dos_dgroup_state.s` | `[1f0,336)` | 326 |
| `dos_dgroup_file_mode.s` | `[337,339)` | 2 |
| `dos_dgroup_heap.s` | `[33c,36e)` | 50 |
| `dos_dgroup_exec.s` | `[370,3ce)` | 94 |
| `dos_dgroup_errno_bound.s` | `[1c2,1c4)` | 2 |
| `dos_dgroup_tmpfile.s` | `[336,337)` | 1 |
| `dos_dgroup_stream_head.s` | `[339,33c)` | 3 |

The [typed catalog](../tools/inputs/dos-dgroup.json) names all 167 fields,
their offsets, types, values, evidence and independent field/span hashes.
The [validator](../tools/dos_dgroup_data.py) reconstructs expected contents
without reading a stub or game executable. It checks the exact span shape,
pointer bindings, field rows, alignment and zero instruction count. Assembly
emits data through strings, scalar words, local label expressions, FILE
macros and initialization-record macros. It never emits an extracted byte bank.

The sentinel has sixteen `0x0101` words and a terminating zero word; startup
scans it for null assignments. Strings include launcher paths, sixteen errno
messages and EXEC diagnostics. The strerror routine bounds its signed index
to `0..15` before selecting a near pointer at DS `0x1c4`. Its historical
`_sys_nerr` word immediately before that table is 15, the inclusive bound.
Three one-byte zero
fills are minimal alignment of distinct string contributions to even offsets.

Twenty fourteen-byte FILE records start at DS `0x21e`. Their seven words
are cursor, signed character count, buffer base, flags, signed handle, buffer
size and pushback character. The first five initialize DOS handles 0 through
4 and their access flags; fifteen records are zero initialized. Twenty
handle-mode words at DS `0x380` use the same access modes. DOS open tests
the unaligned file translation word at DS `0x337`, initially `O_TEXT=0x0100`.
Historical debug records in all three game releases identify the preceding
byte as `___tmpfnext`, the temporary-file name seed initially ASCII `a`.
The following `iob._force` word is a near pointer to `___OpenStreams` at
DS `0x424`, a BSS location. No BSS storage receives source credit here.
One zero byte then aligns the following DOS error table to a word boundary;
the corresponding 16-bit `dosret` OMF contribution declares word alignment.

DOS error translation at DS `0x33c` uses twenty signed-byte errno indices.
The historical ordering retains an unknown-error index at slot 13 and the
cross-device index at slot 15. Code indexes a byte and sign-extends it.
The heap includes two null region pointers and an eleven-word near header
at DS `0x354`. Its rover and free-list links point to the embedded freehead
at DS `0x364`. The following fields initialize heap growth, stack selector,
EXEC reservation, transfer pointer, permissions and handle modes.

Five XI records and one YI record use a kind byte, priority byte, near code
word and segment word. All have near kind and zero segment. Argument setup
has priority 1; the other routines use priority 32. Code-pointer bindings
match the assembled labels `empty_exit_hook`, `initialize_argv`,
`initialize_environment`, `initialize_streams`, `initialize_stack_segment`,
`initialize_exec_pointer` and `finalize_streams`. In-span data pointers use
local label differences relative to DGROUP; out-of-span pointers use named
DS bindings. No build step patches these words.

Source-family declarations were checked at Open Watcom commit
[`ea9d6d3f47b163555dc12174dd367316c18a168b`](https://github.com/open-watcom/open-watcom-v2/tree/ea9d6d3f47b163555dc12174dd367316c18a168b).
The catalog pins individual Git blobs for startup declarations, FILE layout
and defaults, DOS flags and errno conversion, heap declarations and handle
defaults. These comparisons corroborate observed historical consumer widths;
they do not assert that modern Watcom objects match this DOS stub.
Full upstream notices and the source-family license are preserved in
[DOS-DGROUP-NOTICE.txt](DOS-DGROUP-NOTICE.txt) and
[SYBASE-OPEN-WATCOM.txt](../licenses/SYBASE-OPEN-WATCOM.txt). Reconstructed sources are
marked with their modification date, 2026-11-24.

## Excluded storage

| DS interval | Bytes | Missing evidence |
| --- | ---: | --- |
| `[1ee,1f0)` | 2 | Unreferenced storage between argument and environment pointers. |
| `[36e,370)` | 2 | No established declaration between stack selector and EXEC reservation. |

Source-only verification assembles all nine modules and checks their pins.
Full reconstruction additionally compares every span with the verified stub,
then checks complete executable sizes, CRC32, SHA-256 and byte equality for
all three targets. The full builder still needs original inputs for unresolved
storage; these data modules do not complete the independent assembly milestone.
