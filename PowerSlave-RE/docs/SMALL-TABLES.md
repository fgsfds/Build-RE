# Audio gains, handle modes and decimal scaling

Three symbolic data modules restore 296 bytes per release. All bytes are
typed data; there is no instruction, alignment or BSS storage credit.
The independent [model](../tools/small_table_data.py) uses only named
initializers and arithmetic. It needs no original executable or work files.

`ail_pan_graph.s` emits 128 unsigned byte gains. The [AIL mixer](../src/ailss.s)
clamps pan position to 0–127, reads positions `p` and `127-p`, and shifts
the gain products right by seven. Lock/unlock calls specify 128 bytes;
the following debug symbol is `_entry`. The matching rule is `2*p` for
positions 0–62 and unity gain 128 for positions 63–127. Both mirrored
center positions have unity gain. This rule is inferred from the table
and its consumers; the historical generator is unestablished. Four
incoming LE operands per release target the table start, and none lie
inside it. Its shared SHA-256 is
`9ab6e5b404c2fbcbf56dae4a1ca2889d7521636aab4bcca2f0ffd23528ebbb02`.

`watcom_iomode.s` contains a dword count of 20, twenty dword handle modes,
and a dword pointer to its own mode array at span `+4`. Five standard
handles use flags 1, 2, 2, 3 and 2; the remaining fifteen are zero
initialized. The [consumers](../src/iomode.s) use a dword count and
four-byte indexing. Watcom debug symbols identify count, array, pointer
and the contribution end. The single LE operand is at `+84`, kind 7,
flags 0, Object 3. Its pages are 12, 12 and 13 for the three releases.
The initializer uses a local label difference, with no operand patching.
The pinned Open Watcom `iomode.c` corroborates these declarations;
upstream notices and license remain in [DOS-DGROUP-NOTICE.txt](DOS-DGROUP-NOTICE.txt)
and [SYBASE-OPEN-WATCOM.txt](../licenses/SYBASE-OPEN-WATCOM.txt).

`watcom_pow10.s` contains eight packed ten-byte records: a signed word
exponent at `+0` and a binary64 multiplier at `+2`. The
[scale consumer](../src/scale.s) advances by ten bytes. Exponents are
216, 108, 54, 27, 14, 8, 4 and 1. Multipliers are `10**exponent`, rounded
to binary64. Assembly uses exact decimal `.double` literals; the model
independently rounds exact integers to 53 significant bits, ties to even,
including carry adjustment. This is an inferred matching rule, not proven
original generator provenance. There are no internal LE relocations or
padding. The shared 80-byte SHA-256 is
`6387003cc27b73b7676f49b4892c606796268f52e101630f5cdcf390aa9790bd`.

| Release | Pan starts | Mode starts | Power starts |
| --- | ---: | ---: | ---: |
| US retail | `0xbe64` | `0xce74` | `0x64fc` |
| EU retail | `0xbcac` | `0xccbc` | `0x6418` |
| September 24 | `0xc050` | `0xd060` | `0x6728` |

Source checks pin every assembled span. Typed validation rejects missing
data classification, altered fields or placement, and any relocation
layout other than the one mode pointer. Rounding tests cover even/odd
ties and significand carry. Full builds compare all three complete
executables by size, CRC32, SHA-256 and byte identity. Unrestored content
still makes that full builder reference-assisted; C conversion has not begun.
