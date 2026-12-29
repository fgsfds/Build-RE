# Setup filename buffer and historical errno data

`setup_filename_data.s` restores the mutable 128-byte `_setupfilename`
array. The [related published config source](https://github.com/grepwood/duke3d/blob/master/source/config.c),
Git blob `ef680f64f34ed6a87d0e8593ab48173131e7b08e`, declares a static
character array of that capacity and passes 128 to its path helper.
That source's array is uninitialized. The DOS game's
[configuration consumer](../src/config.s) copies the exact ten-byte
`SETUP.CFG` string with its terminator, and every original stored buffer
equals that default followed by 118 zeros. Debug boundaries independently
confirm the capacity. The source expresses the DOS initializer explicitly;
it does not attribute that initializer to the related published source.

`watcom_errno_data.s` restores four bytes of `_sys_nerr` and sixteen
dword `_sys_errlist` entries. The original maximum is 15, inclusive.
The [historical consumer](../src/strerror.s) permits indices 0–15 and
uses four-byte pointer indexing. The modern pinned Open Watcom source
uses `_sys_nerr` as a count; its semantics are not substituted into this
DOS layout. The sixteen original messages match the named DOS runtime
counterpart in order. Their text is already restored elsewhere, so only
the bound and pointer slots receive new credit.

| Release | Setup starts | Errno starts | Errno ends |
| --- | ---: | ---: | ---: |
| US retail | `0x7350` | `0xcbbc` | `0xcc00` |
| EU retail | `0x7288` | `0xca04` | `0xca48` |
| September 24 | `0x7558` | `0xcda8` | `0xcdec` |

Every errno slot has exactly one kind 7, flags 0, Object 3 relocation
on page 12. All sixteen physical message addresses are distinct. The
setup buffer has no outgoing relocations. There is no padding or BSS
storage credit in either source.

The [catalog](../tools/inputs/setup-errno.json) retains named fields,
source provenance, physical targets, exact descriptors and independent
span/field hashes. The [typed model](../tools/setup_errno_data.py)
checks capacity, DOS default, inclusive bound, pointer count, placement,
bindings, data classification and original pins. Tests assemble all six
spans and reject malformed declarations and relocated/modified data.
An isolated model test needs no executable, upstream tree or ignored work.

Source-family notices and license references are preserved in
[SETUP-ERRNO-NOTICE.txt](SETUP-ERRNO-NOTICE.txt),
[GPL-2.0.txt](../licenses/GPL-2.0.txt), and
[SYBASE-OPEN-WATCOM.txt](../licenses/SYBASE-OPEN-WATCOM.txt). Together
the two sources add 196 data bytes per release. Full builds still use
references for other unresolved content; C conversion has not begun.
