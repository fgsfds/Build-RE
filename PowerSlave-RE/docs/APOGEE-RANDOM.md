# Published Apogee random table

Apogee's Rise of the Triad v1.3 source release publishes the matching
`unsigned char RandomTable[2048]` initializer in `_rt_rand.h`. Its companion
`rt_rand.c` declares `static int sndindex = 0`. The original files are preserved
under `tools/inputs/apogee-random/`, with their Apogee copyright and
GPL-2.0-or-later notices. See the bundled [GPL text](../licenses/GPL-2.0.txt).

The pinned mirror commit is
[`9906a9da85a19ec1486fce72fe1a6bc9483b4804`](https://github.com/dos-games/vanilla-rott/tree/9906a9da85a19ec1486fce72fe1a6bc9483b4804).
[Source release readme](https://github.com/dos-games/vanilla-rott/blob/9906a9da85a19ec1486fce72fe1a6bc9483b4804/readme.txt),
[table declaration](https://github.com/dos-games/vanilla-rott/blob/9906a9da85a19ec1486fce72fe1a6bc9483b4804/rott/_rt_rand.h), and
[sound index declaration](https://github.com/dos-games/vanilla-rott/blob/9906a9da85a19ec1486fce72fe1a6bc9483b4804/rott/rt_rand.c)
establish the data provenance. These files are build-time declaration inputs;
none of their C functions is compiled or credited as a production C replacement.

| Original file | Git blob SHA-1 | SHA-256 |
| --- | --- | --- |
| `_rt_rand.h` | `9e28d334c06e7dd440bc9e17143aeaad586cc936` | `2c148310adb7d153d70aa9162f63538ccacb5d5e4e870e6cb963101670711c41` |
| `rt_rand.c` | `e826dcb4b3e665586a35d16ea183af538a89596d` | `71739617bde7787c3c178312c20e43c1893c822d8f48b369c7615b41dddf2d04` |

`tools/audio_random_data.py` verifies the complete source hashes, then parses
only those two named declarations. It emits a temporary NASM include for
`src/mact_random_data.asm`. No game executable or binary data dump is read to
generate the table. The resulting data matches all three pinned references:

| Declared fields | Bytes | SHA-256 |
| --- | ---: | --- |
| `_RandomTable` | 2,048 | `cc4bd438000908b1499c193d10e6ee157918ad40fda23bf919f2de5aaad985f7` |
| Table and `_sndindex` dword | 2,052 | `51f23b9ebbd896e76f1c0e69b8dcfbe0afb042e50fe0d571ac727ae54b016f63` |

The [C module](../src/c/mactrand.c) includes the pinned header as published.
The verifier checks the digest before using a cached object or staging a
new compilation. Watcom 10.0 GA inlines two calls to the seed routine with
the MACT flags. It emits the complete 2,052-byte initialized contribution
and a separate four-byte BSS cursor. The verifier checks the retail suffix
against its [own field model](../tools/mact_random_tail_data.py).

The MACT consumers in `src/mact_random.s` increment separate game and sound
cursors, mask with `0x7ff`, and read table elements as bytes. They access the
sound cursor as a dword; the game cursor is in unstored BSS. All five incoming
references per release agree with the corresponding source data addresses.
There are no fixup operands in the restored data.

The 2,052-byte spans begin at object-3 `0xb09c` / `0xaeec` / `0xb294` for
US / EU / September. They exclude the following 12 US and four EU zero bytes,
whose declaration is unproven. September has no trailing bytes in this debug
contribution. No extra padding is invented. These bytes earn data coverage only.
