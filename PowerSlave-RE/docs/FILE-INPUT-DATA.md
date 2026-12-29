# File-library fields and input state

Reconstructed from the three pinned original executables, their Watcom symbols,
original LE operands and the existing symbolic consumers. These sources restore
292 initialized data bytes per release. They earn no instruction or BSS credit.

## File and utility fields

`file_util_fields.s` emits eight separately selected fields totaling 266 bytes.
Six are complete error formats or messages used by `SafeClose_`, `SafeRead_`,
`SafeWrite_`, `ExtractFileBase_`, `GetPath_` and `SafeFree_`. Each caller pushes
the format as its first stack argument to `Error_`. The receiver saves three
dword registers and reserves 32 bytes, then fetches the format at ESP+0x30
and the next argument address at ESP+0x34. It forwards them to `vprintf_`.
That live formatting path establishes each field's first NUL terminator.
The `%ld` and `%d` arguments occupy four-byte slots; `%s` arguments are pointers.
See [file consumers](../src/file_lib.s) and [utility receiver](../src/util_lib.s).

The seventh text field is the two-byte backslash ASCIIZ operand used by
`GetPathFromEnvironment_`. The routine checks whether the destination already
ends with a backslash; otherwise its append loop copies each source byte before
testing for zero, including the NUL. The last field is a four-byte shutdown
reentry flag in the `util_lib.c` contribution. `Error_` compares the dword with
zero, skips shutdown on reentry, and stores one before calling `ShutDown_`.
The original initializer is zero. `error_shutdown_active` is a descriptive
label; the historical local name is unavailable. The neighboring `_MemoryZone`
field is outside this addition.

The file-library contribution adds 220 bytes and the utility contribution adds
46, with nine incoming LE records and no outgoing operands per release.
Twenty-seven interstitial bytes remain unproved and excluded, including nonzero
data and zero runs. No padding is inferred from their contents.

## Named input globals

`input_state_fields.s` emits seven complete named fields totaling 26 bytes:

| Fields | Width |
| --- | ---: |
| `_nLocalPlayer`, `_nNetPlayerCount`, `_nNetMoves` | 4 bytes each |
| `_lLocalButtons`, `_lLocalCodes`, `_lStartupTime` | 4 bytes each |
| `_nInputStack` | 2 bytes |

All stored initializers are zero. Their Watcom symbols, contribution ownership,
full-width original accesses and incoming LE targets establish their locations
and widths. The input-stack word has sign-extending reads and word stores;
the button/code fields have dword writes alongside narrower operations.
The startup timestamp receives the dword result of `time_`. See
[retail input](../src/input_retail.s), [September input](../src/input_early.asm)
and [code-field writes](../src/ruins.s). The input fields have
230 / 232 / 212 incoming descriptors in US / EU / September and no outgoing
fixups. The separate `_nModemPlayer` four-byte and `_bSyncNet` two-byte holes
remain excluded because these consumers do not establish their declarations.

## Acceptance

`tools/file_input_data.py` constructs ASCIIZ text and typed integer initializers
without originals, assembly files or ignored catalogs. Independent original
concatenation and ordered-origin hashes pin each group. Typed source guards
require exact release, selector, placement, bindings, full-span classification,
physical mapping and absence of outgoing fixups. Unknown adjacent storage cannot
be appended to a field. Tests assemble all 45 original placements, check their
individual hashes, reject changed fields and classifications, and run both
models in isolation. Complete EXE reconstruction remains reference-assisted.
