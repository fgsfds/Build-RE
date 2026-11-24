# Retail object function-local state

The pinned [PCExhumed object.cpp](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/object.cpp)
declares `DimLights::word_96786` as a zero-initialized static short and
`DoFinale::dword_96788` as a zero-initialized static int. The exact source Git
blob is `9fc9c403999f0a28c08c1c39eea618d1875d9e35`. The GPL version 2 notice and
copyrights are retained in the assembly and
[OBJECT-INITIAL-NOTICE.txt](OBJECT-INITIAL-NOTICE.txt).

The original retail code toggles the word between zero and one to update
shades on alternating calls. It increments the dword, compares it to 90, and
tests mask 2 for finale effects. The exact original operands at `SlideCount+4`
and `SlideCount+6` establish those widths and roles. These private names do not
appear in the original global debug list. The newer source's second finale
static is not included because no original stored field is proved for it here.

The word and adjacent packed dword exhaust the six remaining initialized-data
bytes of the retail object.c contribution. The dword's physical address is
DWORD-aligned despite its offset of two within this span. Five original incoming
LE operands per release identify the two fields, with no stored fixups.
September has neither routine; its separate two-byte tail and all string gaps
remain excluded.

| Release | Object 3 origin | Bytes |
| --- | ---: | ---: |
| US | 26702 | 6 |
| EU | 26502 | 6 |
| September | No registration | 0 |

The independent original six-byte SHA-256 is
`b0f66adc83641586656866813fd9dd0b8ebb63796075661ba45d1aa8089e1d44`.
The packed two-origin SHA-256 is
`b6bc29f37fa2b97b1e3b9da5a7af087e762c93c706e65473752359b965b1f45d`.
The source emits a named word and dword, while its isolated model packs those
typed defaults. The guard requires the exact retail placement and complete
typed range with no fixups. Tests verify both GNU instances and reject an
invented September registration. No instruction credit is added.
