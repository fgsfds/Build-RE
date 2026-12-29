# Keyboard literal-record alignment

Three archive-omitted gaps establish seven alignment bytes per release.
`keyboard_record_alignment.s` emits minimal DWORD fill using CODE_ORG. It
requires no historical object, library or executable. A separate
[retention generator](KEYBOARD-RECORD-RETENTION.md) establishes 37 more bytes.
The remaining 134 interior bytes and separate two-byte Pause tail stay excluded.

## Independent producer evidence

The [MACT archive provenance](KEYBOARD-CONST-ALIGNMENT.md) pins STUP1122.ZIP
and MACT386.LIB. The library SHA-256 is
`2439913cdab4d20f67c622ddde8843c8f958863467d2c9d8abae9d7ee02574ab`;
the keyboard member SHA-256 is
`baff394e699e26c38a4f74ae292ca4e88d05a2fa21455de4aefe1f75e38be276`.
Its DWORD-aligned PUBLIC USE32 CONST contribution declares 594 bytes.

Four LEDATA32 records explicitly cover `[0,170)`, `[172,346)`, `[348,521)`
and `[524,594)`, relative to CONST. They store 587 bytes. The seven omitted
bytes are the minimal DWORD gaps after the complete `L`, `KPad8` and `PgDn`
literals, before `;`, `Kpad9` and `RAlt` respectively.

All 103 literal fields, including startup, and all 106 ordered pointer-bank
destinations match the archive at the same relative offsets in all three
originals. Each proposed gap has zero original contents, is unregistered
before this addition, and has no outgoing LE operand or incoming target.
The archive's differing keyboard code and DATA order do not establish
whole-member identity. The 129 archive/target CONST differences remain within
the 134 still-unproved explicit interior bytes; none is reproduced here.

## Zero-fill mechanism

At Open Watcom commit `ea9d6d3f47b163555dc12174dd367316c18a168b`,
[DoAllocateSegment](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/objpass1.c)
allocates the initialized piece's declared length. [AllocStg](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/virtmem.c)
obtains storage through ordinary or virtual-memory allocation. The normal
in-memory paths use [MemAlloc/MemAllocSafe](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/wlmem.c),
which clear their requested storage; small permanent allocations use
[PermAlloc/GetNewBlock](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/symmem.c)
backed by MemAlloc. [GetObject](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wl/c/objomf.c)
overlays only each record's declared bytes. The omitted positions retain zero
in this checked mechanism, agreeing with the original target bytes. This is
not a universal claim about all linker versions, options or spill paths.

Complete primary-source Git blobs were checked:

| Source | Git blob |
| --- | --- |
| objpass1.c | `f0f1dd90c2274117aef3b10e5fb624886f3b936c` |
| objomf.c | `9f6a44cdd2efb0eb482e9532325cec0f5d2f8023` |
| virtmem.c | `a2995d37b971c878caccbb78bacb7f8092dc41d6` |
| wlmem.c | `92c4533642257b6abf47d62925f62f4d4b67d3d0` |
| symmem.c | `6e2501bbe3405403c932ae8a6de32d0a331c129b` |

## Target intervals and validation

| Gap after | US retail | EU retail | September 24 |
| --- | --- | --- | --- |
| L | `480a..480c` | `461e..4620` | `4a36..4a38` |
| KPad8 | `48ba..48bc` | `46ce..46d0` | `4ae6..4ae8` |
| PgDn | `4969..496c` | `477d..4780` | `4b95..4b98` |

Offsets are hexadecimal Object 3 addresses. Two-byte and three-byte fill pins
are `96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7`
and `709e80c88487a2411e1ee4dfb9f22a861492d20c4765150c0c794abd70f8147c`.
The strict validator permits only these three record ends per release,
requires exact bindings and classification, and rejects changed fill, extra
extent, fixups and invalid physical-page context. Isolated tests need no
original binaries or ignored research files. These seven bytes receive
alignment credit only. The independent whole-game build remains incomplete.
