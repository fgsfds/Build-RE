# Keyboard constant contribution alignment

`keyboard_const_alignment.s` emits two bytes of minimal DWORD fill per release,
after the keyboard constant contribution and before `file_lib.c` constants.
It uses `.zero ((-CODE_ORG) & 3)`, without an object or executable payload.

The archived `STUP1122.ZIP` has SHA-256
`d581ae99bf9168b2f17bf07b1bdf90aadaa2f1ef96bf53e6141125d866613b7a`.
Its `MACT/MACT386.LIB` has SHA-256
`2439913cdab4d20f67c622ddde8843c8f958863467d2c9d8abae9d7ee02574ab`.
The [archive footnotes](https://github.com/fgsfds/dos-build-exe-archive/blob/main/reference/binary-footnotes.md)
identify the source package and its published ZIP password. ZIP extraction
checks member CRCs. These archives are analysis inputs only.

The keyboard OMF member has SHA-256
`baff394e699e26c38a4f74ae292ca4e88d05a2fa21455de4aefe1f75e38be276`.
Its second SEGDEF32 declares a 594-byte `CONST` segment in class `DATA`, with
DWORD alignment, PUBLIC combination and USE32. The final LEDATA32 contribution
ends exactly at the terminating NUL of the startup diagnostic. All 416 already
classified original bytes below that boundary match at the same offsets.
All 106 constant-relative destinations in the archive's `_ScanStrings` bank
match the corresponding original LE targets and stored pointer values.

The following `file_lib.c` member, SHA-256
`df65246673bf66a7c31651c522b3e2a04852b5854b075505ab621a9e9bc95910`,
also declares DWORD-aligned PUBLIC USE32 `CONST`. In each original executable,
the next owner starts at precisely the first DWORD boundary after the keyboard
diagnostic and matching 594-byte extent. Neither a debug symbol nor an LE
source or target intersects the calculated gap. The linker aligns successive
public contributions and fills the intervening output with zero, as documented
in [the existing linker evidence](WATCOM-DATA-ALIGNMENT.md).

| Release | Keyboard CONST origin | Source extent ends | Next owner starts |
| --- | ---: | ---: | ---: |
| US retail | `4760` | `49b2` | `49b4` |
| EU retail | `4574` | `47c6` | `47c8` |
| September | `498c` | `4bde` | `4be0` |

All offsets are hexadecimal Object 3 addresses. Each two-byte gap has original
SHA-256 `96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7`.
`tools/watcom_data_alignment.py` restricts the source to those three origins,
the 594-byte extent, exact bindings, valid page translation and a single
complete `zero_alignment` range with boundary four. Tests assemble every gap
and reject interior placements, extended spans, fixups and altered fill.

The archive does not establish whole-member identity: its keyboard code extent
and initialized table order differ from the game. Seven unwritten internal
record-gap bytes are [separately established](KEYBOARD-RECORD-ALIGNMENT.md).
The remaining 171 interior bytes contain all 129 archive/target mismatches
and stay excluded. The separate
two-byte Pause tail also differs from the archive and remains excluded.
Matching layout does not justify reproducing those bytes as padding. This adds
only two alignment bytes per release and earns no instruction credit.
