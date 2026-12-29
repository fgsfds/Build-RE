# Stored engine and network state

These sources reconstruct named initialized fields from all three pinned
original executables, their Watcom symbols, complete-width consumers and
original LE records. They add 91 / 91 / 81 data bytes for US / EU / September,
without instruction or BSS credit. No published initializer is incorporated.

## Engine scalars and cache locks

`engine_scalar_fields.s` selects seventeen separately bounded globals totaling
55 bytes per release. `_moustat`, `_tablesloaded` and `_translucloaded` have
byte accesses; `_capturecount` and `_editstatus` have word accesses. The other
twelve fields have dword accesses: `_chainnumpages`, `_stereofps`,
`_curbrightness`, `_pic`, `_artsize`, `_cachesize`, `_xdimen`, `_screen`,
`_qsetmode`, `_transluc`, `_artfil` and `_setviewcnt`.
The stored `_xdimen` and `_artfil` initializers are -1; the other initializers
are zero. Each width has a complete original operand, not merely a distance
to the next symbol. There are 223 / 223 / 224 incoming LE descriptors and no
outgoing fixups. `_tsengdriver` and the two bytes after `_setviewcnt` remain
excluded. See [engine consumers](../src/engine.s).

`engine_cache_lock_fields.s` adds the separately proved `_zerochar` and
`_onechar` bytes, initialized to zero and one. The engine passes either address
in EBX to `allocache_`. The allocator saves that argument at ESP, later reloads
it and inserts it in `_cachelock[old_end]`. Its encoded store uses an incremented
index and `_filepos+252`; the bindings establish `_filepos+256 == _cachelock`.
The cache scans load a lock pointer and compare its pointed-to byte with zero.
This receiver establishes a single byte at each address. Each byte has one
incoming LE record and no outgoing fixup. See [cache receiver](../src/cache1d.s).

## Named network and serial fields

`network_scalar_fields.s` preserves a fixed selector for fifteen retail fields;
September has only nine of them. Full-width original loads, stores and signed
reads establish fourteen word representations and the dword `_chpush` slot.

| Fields | Stored initializer | September |
| --- | ---: | --- |
| `_bDone`, `_bNetInitted` | 0 | Present |
| `_nNodes` | 2 | Present |
| `_nLastNode`, `_ser_start` | -1 | Present |
| `_char_ready`, `_lowmem_seg`, `_bSlowPort` | 0 | Present |
| `_chpush` (dword) | -1 | Present |
| `_nHostNode`, `_nNetMoveFrames`, `_nPacketProbs`, `_bPortOpened`, `_bSendBye` | 0 | Absent |
| `_bFirstNetMove` | 1 | Absent |

The completion flag is set on a recording marker; the network initialization
flag guards shutdown. Synchronization code consumes node/frame state. Serial
input uses a signed receive cursor and pending-character count, stores the DPMI
segment, and uses the dword -1 pushback sentinel. The open and goodbye flags
guard their respective paths. The accepted spans total 32 / 32 / 20 bytes and
have 81 / 81 / 30 incoming descriptors. The biased `_chpush+2` table displacement
remains an incoming descriptor; it supplies no evidence for the pushback width.
See [network](../src/net.s), [serial](../src/serial.s) and
[September serial](../src/serial_early.s).

The net-local `_socket`, `_temp` and `_Moves` lack width-proving consumers.
The `_socket` used by `ruins.c` is a distinct symbol and address. The protected
`_com_id`, `_com_int` and `_com_port` also remain excluded; the handler patch
operand is a separate location. No array or alignment is inferred around them.

## Retry words

`serial_net_counters.s` adds a separate two-byte no-response counter per release,
at the original `_nComPorts+8` operands. Retail retains its conditional zero
store. September increments the word, sign-extends it, times out above fifty,
and resets it on the data path. A second word, present only in September at
`_nLastNode+2`, counts network receive retries, tests against five and resets
on an accepted header. Descriptive labels record these roles because original
local names are unavailable. These spans add 2 / 2 / 4 bytes, with 1 / 1 / 7
incoming LE records and no outgoing fixups. The four COM base-address words
are now separately established: explicit configuration cases prove COM1/COM3,
and the [original setup producer](SERIAL-SETUP-FIELDS.md) proves COM2/COM4 inputs.
No maximum table allocation is inferred from the biased lookup.

## Generation and checks

`tools/engine_network_data.py` packs typed scalar initializers, pins each group's
original concatenation and ordered origins, and preserves sparse release
membership. It needs no executable, assembly file or ignored catalog. The
source guards require the exact source, selector, release, origin, bindings,
single full-span data classification and absence of outgoing fixups. Tests
assemble all 100 original spans, verify their hashes, reject appended neighbors
and invalid mappings, preserve retail-only membership, and run the models in
isolation. Complete EXE reconstruction still uses the remaining reference gaps.

The accompanying [keyboard CONST alignment](KEYBOARD-CONST-ALIGNMENT.md) adds
two separately classified linker-fill bytes per release. It is excluded from
the scalar totals and the 100 scalar spans above.
