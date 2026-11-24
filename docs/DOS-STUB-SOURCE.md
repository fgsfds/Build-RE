# Symbolic DOS-stub launcher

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

`tools/inputs/stub-spans.json` records the load offset, independent size/hash,
bindings, instruction count and MZ relocation descriptors. All six MZ fixup
sites lie outside this first span. `tools/dos_stub_sources.py` checks span
bounds, non-overlap, initial segment words and actual MZ fixup sites. It rejects
an empty or malformed registry. Source-only verification assembles the span
and checks its pin without reading the raw stub or a game executable.

The full builder still reads the 10,832-byte bundled stub as an input, checks its
complete hash, verifies the MZ sites, and replaces the accepted span with freshly
assembled code after an exact comparison. Empty assembly cannot inherit old
bytes. The complete source-assisted stub remains identical to its original pin,
`b852ae395b9ad04503fc907ad03fa28ea6a17bf5f6c2be045bf96f7177592699`.

Only **774 stub bytes** receive source credit. The remaining **10,058 bytes are
still raw input**, so the complete stub and game build are not self-contained.
This is the first source-restored DOS-stub instruction contribution, reported
separately from the three game objects. No C conversion has begun.
