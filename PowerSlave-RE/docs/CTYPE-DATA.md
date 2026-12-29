# Watcom default-locale character flags

`src/ctype_table.asm` declares the table as runs of named classification flags.
`tools/ctype_data.py` independently generates those flags from ASCII ranges.
Neither generator reads an executable or a literal byte-table dump.

The layout is one zero EOF byte, 256 character entries and three bytes of
minimal four-byte alignment. Characters 0 through 31 and 127 are controls;
ASCII space and 9 through 13 are whitespace. Printable ASCII is 32 through
126. Letters, digits, hexadecimal digits and punctuation receive their named
Watcom masks. The 128 high-byte entries are zero in the default locale.

The masks, table and accessor agree with pinned Open Watcom commit
`ea9d6d3f47b163555dc12174dd367316c18a168b`:
[initializer](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/char/c/istable.c),
[mask definitions](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/hdr/watcom/ctype.mh), and
[accessor](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/char/h/istable.h).
Their Git blobs are `574927173e72ffd357d362069486749c0a0eb6b8`,
`53ca5c717f7c5919d506eb8b103d767ce01c16dd`, and
`45224daa3be85bcaa64ecc133af00dbecdbbc2ed`, respectively. The assembly preserves
the Sybase notice, [license](../licenses/SYBASE-OPEN-WATCOM.txt), and dated
modification notice.

| Release | Object-3 origin | Stored bytes | Incoming LE records |
| --- | --- | ---: | ---: |
| US retail | `0x6350` | 260 | 26 to table base |
| EU retail | `0x626c` | 260 | 26 to table base |
| September 24 | `0x65b8` | 260 | 24 to base, two to base + 1 |

All references were checked against the independently fingerprinted originals.
The September `isalpha` and `isdigit` consumers use the byte after EOF. `atoi`
increments its byte index before the base access. No relocation operand occupies
the data, and no incoming pointer targets the three alignment bytes.

The 257-byte table has SHA-256
`b82b50ac02333075690f9a8b85e8b817da47b71ca2b8dfb427e253dc9dc18523`;
the complete 260-byte stored span has SHA-256
`aa7c475e5906c860179043f51f1a7ff5272a28ed3526889b098ed8bcfafa41ce`.
The `watcom_ctype_table` data kind verifies the semantic bytes and rejects
relocation overlap. Alignment has its separate strict data range. These bytes
earn data coverage only.
