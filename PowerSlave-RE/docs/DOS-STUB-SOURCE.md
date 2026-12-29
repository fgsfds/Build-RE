# Symbolic DOS-stub source

`src/dos_begtext.s` restores the first eight load bytes: INT3, a short jump
back to the trap, four NOP instructions retaining the BEGTEXT marker at CS:3,
and one zero byte of word alignment. The pinned Watcom `cstrt086.asm` declares
this trap and marker. Startup stores a reference to the marker to keep the
segment linked. The independently checked span SHA-256 is
`1e8c03b3a7ba44220ba920d2bf347d76f3c4f45c2844e474f20072bfc6e6f966`.
Source-family notices and license are linked from [DGROUP source](DOS-DGROUP.md).

`src/dos_launcher.s` reconstructs the 774-byte DOS load-image range
`[0x0008,0x030e)`, file offsets `[0x0068,0x036e)`. It contains 362 instructions
for loader lookup, argument preparation, environment and path search, command-tail
copying, output/error helpers, and exit hooks. All bytes are assembled from
symbolic `.code16` instructions. There are no instruction-byte directives,
binary inclusions or instruction patches.

The small-model ABI uses near pointers and calls. External code targets and
DGROUP fields have names and standalone bindings. A future whole-stub assembly
can supply the same names from its own labels. GNU register-direction selectors,
word-immediate constraints and an explicit near branch preserve the original
encodings. The SHA-256 of the independently fingerprinted reference span is
`423026cb9a9c5c64c1842555663ea249f80fba1fb65be088f0b238065d59dea6`.

The [pinned Open Watcom launcher](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wstub/wstub.c)
is a source-family comparison. The historical code searches two paths for
`dos4gw.exe`; the published source additionally searches for `dos4g.exe` and
has a different fallback string. Source similarity is not used as byte proof.

`src/dos_startup.s` additionally restores load `[0x030e,0x09bb)`: 1,709 bytes,
comprising 1,506 unique instruction bytes and 203 named data bytes. The data
contains the historical runtime notice and diagnostics, console name and a
BEGTEXT near pointer. The code initializes DGROUP, stack, PSP/environment and
BSS, supports string/path/stdio operations, and traverses near/far init and fini
records. Its SHA-256 is
`4caecc8a824eb07474963040adc31614f89947cc12ef59bc17e3d365e7f1c9bb`.

Four alternate entry points share bytes inside genuine TEST immediates. Symbolic
aliases preserve these entry points without emitting opcode data. A scoped
AT&T `lcall` preserves the 16:16 indirect callback; the superficially similar
Intel spelling emitted a near call. Exact whole-span comparison detects the
resulting displacement changes even before that call site.

All six MZ relocation operands now come from this startup source. They are word
immediates with initial value `0x0262` for DGROUP, except the code-segment word
at load `0x0551`, which starts at zero. Their load sites are `0x057e`, `0x0551`,
`0x052d`, `0x04e0`, `0x046a`, and `0x03de`, in original header order. DOS adds
the actual load segment to each word at runtime. No build step patches a word
to satisfy a relocation descriptor.

`src/dos_runtime.s` restores load `[0x09bd,0x2620)`, another 7,267 bytes
with SHA-256 `1d8b5c335672a22134b76c3ff6083a7f6483cefdac2b4870f18c4de99db7ca03`.
Its 7,088 instruction bytes cover allocation, EXEC, strings, files, arithmetic,
stack checking and interrupt wrappers. A shared macro assembles the two EXEC
templates, preserving their identical 125-byte prefixes. At runtime the program
copies its own assembled templates into a temporary execution segment. The
179 data/alignment bytes comprise the stack diagnostic, two copies of the DOS
EXEC diagnostics, a typed SS/SP/CS/IP transfer record and three minimal zero
alignments. No MZ relocation lies in this span.

The interrupt bank emits 256 actual instruction thunks. Ordinary slots contain
INT and RET; vector 3 contains INT3, NOP and RET. Vectors `0x25` and `0x26`
use near jumps to handlers that remove the extra flags word pushed by DOS.
The code and target checks cover every slot. The immediate paragraph count
`0x0281` in the memory-shrink path is a numeric count, not a DGROUP pointer.

`tools/inputs/stub-spans.json` records the load offset, independent size/hash,
bindings, instruction count and MZ relocation descriptors. All six MZ fixup
sites lie outside the launcher and inside startup. Named `data_ranges` validate
the named data declarations and their exclusion from instruction credit.
`tools/dos_stub_sources.py` checks span
bounds, non-overlap, initial segment words and actual MZ fixup sites. It rejects
an empty or malformed registry. Source-only verification assembles the span
and checks its pin without reading the raw stub or a game executable.

## Generated MZ header

The 96-byte header now serializes from named MZ fields and the source-defined
relocation sites. Page counts derive from the DOS file length, paragraph counts
from the header size, and the LE pointer from the shared stub size. The typed
allocation, initial stack and entry fields retain their observed values. Reserved
fields serialize as zeros. The six records remain in descending load-site order,
matching the pinned header; this is the observed order for this stub, not a claim
about all Watcom executables.

The independently checked header SHA-256 is
`cd44e1b6cefa494f694a616a4c86c1f4f4676b1cb468f4fd990f55f6fb3e4abf`.
An isolated test reproduces it using only the serializer and source catalog.
The header generator emits metadata only and never writes an instruction operand.

The full builder still reads the 10,832-byte bundled stub as an input, checks its
complete hash, verifies the MZ sites, and replaces the header and accepted spans
with source output after exact comparisons. Empty assembly cannot inherit old
bytes. The complete source-assisted stub remains identical to its original pin,
`b852ae395b9ad04503fc907ad03fa28ea6a17bf5f6c2be045bf96f7177592699`.

Nine [DGROUP data modules](DOS-DGROUP.md) additionally restore 974 bytes through
169 named fields, including paths, errno strings and pointers, FILE records,
heap fields, DOS error indices, handle modes and XI/YI records. Their source
contains no instructions or MZ operands. The complete stored DGROUP is covered.

The two zero bytes after the stored DOS image are generated as minimal padding
to the next 16-byte boundary, where the LE header starts. This generator derives
the fill from the DOS length and checks its endpoint against the shared stub size.
The full builder compares and replaces the fill, rejecting changed reference bytes.

**10,832 stub bytes** receive source credit: 10,734 assembled load-image bytes,
96 header bytes and two alignment bytes before LE. The load-image sources contain
9,376 instruction bytes and 1,358 data/alignment bytes. The last six bytes are
established by [historical Watcom member and declaration evidence](DOS-RUNTIME-95-PROVENANCE.md).
`dos_dosseg.s` emits minimal word alignment followed by the actual `__DOSseg__`
near return at load `09bc`; named DGROUP words restore the argv reserved segment
and overlay mode. A regression check constructs the complete stub from source
and compares its whole hash without reading the raw stub. The legacy full
builder retains its reference comparison input; the independent constructor
needs no stub binary. The game build remains incomplete.
These figures are reported separately from the three game objects. No C
conversion has begun.
