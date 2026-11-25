# Retained typed initializers

The beta and January executables contain game-module local-symbol and type
records that are absent from the three later target executables. Those records
establish 34 retained declarations totaling 166 bytes per target: 26 short HUD
scalars, two additional subsystem shorts, four eight-element short lookup tables,
a seven-by-three short selection table, and the four-byte modem-player integer.

`retained_typed_fields.s` emits those named integer initializers. It does not
include the neighboring two unexplained status padding bytes or the unproved
network-sync field. It changes no game instructions or calling conventions.

## Original declaration evidence

| Original | Size | CRC32 | SHA-256 |
| --- | ---: | --- | --- |
| Beta 0.90 | 774614 | 934A9E23 | bf0bdf29cf45c7c7f03342470c29c6a0a878e30edecacda8723cbc372b9d18da |
| January 5, 1996 | 839528 | 97FDB8F3 | 44c76f522456b7eae988b2efe5d502af0bdc4f21c5bf467969c344d6a3c09851 |

The original module-variable records give each declaration's source name,
address, selector and type index. Type resolution follows the
[Watcom debugger's index traversal](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/c/wattype.c#L323):
cue-table records and structure/enum members do not consume independent type
indices. Scalar lengths and array bounds follow the
[pinned type definitions](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/dip/watcom/h/wattype.h).
Each of the 34 declaration records and all ten referenced type records per
edition round-trip exactly through the decoded schema.

Both editions describe `ItemLookup`, `ItemPopin`, `ItemPopout` and `DropLookup`
as eight-element arrays of signed two-byte shorts. `Select` is seven rows of
three such shorts. Its rows contain the corresponding pop-in, lookup and
pop-out entries. The remaining status declarations are individual shorts,
including `lifepages = 4`, `gundelay = 6` and `guntimer = 90`.
`nModemPlayer` is explicitly a four-byte signed integer initialized to -1. `bTintPal` and `active_song` are explicit shorts initialized
to 1 and -1. The already restored `BubbleCount` short does not include its
following unexplained gap, which remains excluded.

All 34 initializers match between both older originals and all three target
originals. The later debug globals preserve their names and source-module
ownership. Each complete field lies within an uncovered initialized interval
and within the owning `status.c`, `input.c`, `ruins.c` or `sound.c` contribution. There are no current
incoming targets or outgoing relocation operands in these fields. These are
retained initializers; no claim is made that later game code still consumes them.

## Configuration-selected serial cells

Two additional word cells are established by explicit configuration cases.
The original code reads `ComPort` into `_nCommPort` and singles out 1 and 3
to select IRQ 4. The serial lookup reads a word at
`_nComPorts + 2*(port-1)`, passes it to `Open_Serial_`, and stores it as the
hardware I/O base in `_Open_Port`. This establishes the cells at table offsets
0 and 4. They contain 0x3f8 and 0x3e8 respectively.

The source uses descriptive `serial_com_port_1_io_base` and
`serial_com_port_3_io_base` labels. Two more individual words, COM2/COM4 at
offsets 2/6 with values 0x2f8/0x2e8, follow from [original setup producer
evidence](SERIAL-SETUP-FIELDS.md). All four cells are independently registered.
The maximum original table extent remains unproved. All original lookup
instructions and LE operands remain unchanged, including their normalized
displacement before the table.

## Independent construction and acceptance

`tools/retained_typed_data.py` constructs the named signed integer fields using
explicit widths. It pins their concatenated body and ordered origins separately
for each release. The verifier rejects wrong selectors, origins, bindings,
extents, classifications, releases, fixups and changed values.

Tests assemble all 114 release/field combinations against their original hashes,
check complete lookup dimensions and selection rows, reject extra neighbors,
and run the models without original binaries, assembly files or research packets.

The batch adds 174 source bytes per release, including 71 nonzero bytes. It adds
no instruction coverage. Whole independent reconstruction remains incomplete;
unproved padding and other remaining fields receive no credit.
