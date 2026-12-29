# Compiler buffer constraints

These findings concern the archived Watcom 10.0 GA DOS compiler, SHA-256
`a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65`.
They do not establish the exact compiler, flags or allocation history of any
target game or SDK object. Addresses below are RVAs in its CF load image.
Static decoding was checked directly against the pinned image. No C compiler
probe or game execution was used.

## Physical allocation and output limits

The segment constructor at `0x35e8e` allocates a 72-byte descriptor and stores
it through the segment handle. Its first embedded buffer receives element
size one, initial capacity 256 and growth 256. The initializer at `0x38119`
requests capacity times element size through `0x3356b`. The backing allocation
is therefore 256 bytes, not 192 bytes.

The second embedded descriptor, at offset 20, starts with capacity 20 and
growth 50. The segment-owned line buffer at offset 48 starts with capacity
256 and growth 200. The line writer at `0x37506` appends a two-byte line number
and four-byte code offset and flushes at 192 used bytes. This corresponds to
the 32-entry chunks in the typed line catalogs.

The normal data-record limit is separately 192 bytes, including its five-byte
header; its logical payload is 187 bytes. Existing literal-retention models
use this output limit correctly. Their accepted results do not depend on
claiming that the underlying allocation was 192 bytes.

The three direct calls to the segment constructor are at `0x357b3`, `0x35c01`
and `0x35d2e`, in segment-definition contexts. Individual segment handles own
their descriptors. A global active-writer pointer does not imply one shared
CONST/DATA allocation. Record flush resets used lengths; that fact alone
does not establish that a buffer is freed or transferred to another segment.

The normal raw allocator at `0x46819` rounds the client request plus seven
down to a multiple of four, with a minimum block size of sixteen. The returned
client begins four bytes past its header. A 256-byte client request therefore
has a rounded block request of 260 bytes; consuming an unsplittable free block
can use more. Do not use earlier calculations based on a 192-byte client
request as evidence of a source-buffer transfer.

## Source input uses its own buffer

The front-end allocation prefix at `0x1e65` requests a separate zeroed
48-byte file-control object and an uncleared 4098-byte source buffer. It
records a read capacity of 4096, sets the first buffer byte to NUL, and stores
separate base and cursor pointers.

The refill stream at `0x1a487` resets the cursor, passes the source buffer and
capacity to a descriptor-read bridge, records the returned count, and writes
one NUL after a successful read. EOF and error paths close the source. The
close prefix at `0x1a4fb` retrieves the source buffer and passes it to the
front-end free wrapper at `0x1215e`.

The allocation wrapper at `0x1211f` uses the bridge at `0x2f3c5`, which calls
the same raw allocator used by backend allocation. Its corresponding free
bridge at `0x2f3d3` calls the runtime free routine. Thus input and backend
buffers can reach the same raw heap. This does not identify which freed block
supplied any particular backend allocation.

The refill and close streams were absent from the initial entry-reachable
CFG. Their raw instruction bytes and file-control dataflow were independently
checked; complete entry reachability through indirect scanner calls remains
unresolved. Keep this distinction when extending the analysis.

The initial Open Watcom sources corroborate this design:

- [ccmain.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/cc/c/ccmain.c): file-control allocation and source close.
- [cgetch.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/cc/c/cgetch.c): descriptor reads and the end-of-read sentinel.
- [cmemmgr.c](https://github.com/open-watcom/open-watcom-v2/blob/6b9cb4438959d845a2b4dd4bf19f7908ecd608e9/bld/cc/c/cmemmgr.c): zeroed arena allocation versus raw front-end allocation/free.

These later sources are not byte-identical compiler evidence: their source
buffer has three extra bytes, whereas the pinned compiler requests two.
Ordinary stdio buffering is a separate allocator client and must not be used
as proof of the source-reader path.

## Header contents can survive a short read

The independently archived MACT keyboard header is 5686 bytes. Under the
pinned read capacity it produces reads of 4096 and 1590 bytes. The second
read overwrites only the prefix and writes its NUL at offset 1590. Bytes
1591 through 4095 retain the first read's contents.

The complete 806-byte alphabetic declaration group starts at source offset
2109, inside that retained interval. A source-only read simulation preserves
the entire independently reproduced macro group, not just the observed
constraint cells. This offers a possible preceding owner for the
[identified header residue](KEYBOARD-HEADER-RETENTION.md).

The exact allocation/free order, intervening writes and transfer into a
target record buffer remain unproved. This simulation adds no restoration
credit and does not justify filling other initial buffers from selected
source windows. Source offsets and allocation counts must not be fitted to
target tail values.
