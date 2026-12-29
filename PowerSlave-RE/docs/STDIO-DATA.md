# Historical protected-mode stdio data

`src/watcom_stdio.s` restores the 532-byte `iob` contribution in each
release. It emits twenty packed FILE records, a temporary filename seed,
the unaligned default translation mode, a retained BSS pointer and minimal
alignment. No instructions or BSS contents receive source credit.

| Field | Contribution offset | Stored width/count |
| --- | ---: | --- |
| `___iob` | 0 | 20 FILE records, 26 bytes each |
| `___tmpfnext` | 520 | One byte, initially ASCII `a` |
| `__fmode` | 521 | One dword, `O_TEXT = 0x0100` |
| `iob._force` | 525 | One relocated Object 3 offset to `___OpenStreams` |
| Alignment | 529 | Three zero bytes, reaching a dword boundary |

Each FILE has six dwords and one word: cursor pointer, signed remaining
character count, buffer base pointer, flags, signed DOS handle, buffer size,
and unsigned 16-bit pushback character. The first five records initialize
handles 0 through 4 with flags read, write, write, read/write and write.
The remaining fifteen records are zero initialized. The seven-field macro
emits this layout directly, without structure padding between records.

The historical [allocator](../src/allocfp.s) walks FILE records in `0x1a`
steps and stops at `___tmpfnext`; it also allocates and clears `0x1a` bytes
for a new FILE. [Byte output](../src/fputc.s) accesses the cursor, count,
buffer-base, flags and buffer-size fields. These consumers establish the
historical third field as a buffer base. The modern Watcom declaration
calls its third field a stream link; it is a source-family width comparison,
not an identical historical declaration. [Open](../src/open.s) reads the
default mode as a dword. Watcom debug symbols identify the field boundaries,
including the unaligned mode and `_force` pointer.

The full source-family notices from `iob.c` and `file.sp` are preserved in
[DOS-DGROUP-NOTICE.txt](DOS-DGROUP-NOTICE.txt), with the license in
[SYBASE-OPEN-WATCOM.txt](../licenses/SYBASE-OPEN-WATCOM.txt). Their pinned
Open Watcom commit and Git blobs are recorded in
[dos-dgroup.json](../tools/inputs/dos-dgroup.json). This reconstruction is
dated 2026-11-24 in the assembly source.

| Release | Object 3 offset | `___OpenStreams` BSS target | SHA-256 |
| --- | ---: | ---: | --- |
| US retail | `0xcc00` | `0x276b94` | `ceac00cb0ddb91f443ada1fcb136f1198877d19b85715a5a205923f344fb437c` |
| EU retail | `0xca48` | `0x276b6c` | `6294d3fdac4a151dc828c76c409e4876f27b9fc8ace61c1d859532054219ac67` |
| September 24 | `0xcdec` | `0x26d3f0` | `cac38341e721febe85fd824916fdd14e2759b2c37f54f291c0446e17a8a71ca6` |

There is exactly one LE relocation per contribution: site `+525`, kind 7,
flags 16, target Object 3, on object-relative page 12. The source emits
`OPEN_STREAMS` symbolically; the builder never patches the operand.
The ordinary physical-object mapper translates its page descriptor during
full verification. The target is beyond stored Object 3 data, in BSS, and
does not add any stored bytes to this contribution.

The independent [typed model](../tools/stdio_data.py) builds the named
initializers using explicit widths, verifies the three full-span pins, and
requires the exact source bindings and relocation. The registry separates
529 typed field bytes from three alignment bytes, all excluded from
instruction coverage. Tests reject changed fields, missing alignment,
relocation changes and fabricated placement. An isolated model check needs
only this Python file, without a reference image or upstream source tree.
Full executable verification still uses references for unrestored payload;
this contribution does not complete the self-contained assembly milestone.
