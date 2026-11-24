# Gradient filename pointers and tint state

The published [PCExhumed light.cpp](https://github.com/NBlood/NBlood/blob/497385d64b97f4fd13b6efb3929df0f2ab3adc87/source/exhumed/src/light.cpp)
declares twelve `GradList` pointers to seven gradient filenames, followed by
zero-initialized `rtint`, `gtint` and `btint` integers. The exact source Git blob
is `d0c23fff85fa4238d07028da0e0a289543c874f5`, with SHA-256
`eb8b92af92ddef452f2bb072795e90f37507f194526634c90fb1ed4a99e726a6`.
The original copyright and GPL version 2 notice are retained in
[LIGHT-PALETTE-NOTICE.txt](LIGHT-PALETTE-NOTICE.txt) and the assembly;
see [GPL](../licenses/GPL-2.0.txt).

All three originals contain the same filename order. Their seven ASCIIZ
targets are already covered completely by registered source spans. The final
five pointers alias the first five, preserving string pooling. DOS shifts the
index left by two, bounds it by twelve, and passes the selected pointer to the
file loader and error formatter. The following three tint symbols independently
bound dwords at offsets 48, 52 and 56. Each has an original dword store; the
published three integer declarations establish their complete zero defaults.
The 60-byte group equals the complete initialized light.c contribution.

| Release | Object 3 origin | Bytes | Incoming records | Outgoing records |
| --- | ---: | ---: | ---: | ---: |
| US | 26072 | 60 | 17 | 12 |
| EU | 25872 | 60 | 17 | 12 |
| September | 26624 | 60 | 17 | 12 |

Each outgoing record is kind 7, flags zero, Object 3, with the original named
string target and page. Source-span records use operand-site order; the
independent complete LE catalog preserves original loader record order.
Neither target aliases nor metadata order is changed.

| Release | Independent original 60-byte SHA-256 |
| --- | --- |
| US | `40fc355b4263b297213b61d9c2bfadac007980b272482375176909bf4e6f85e0` |
| EU | `92ecbc2d3ff8bea3a7d5cca97cf16b9c693f2fbd5d43034d065a760180cb5eaf` |
| September | `d0499f76a567094f49ca492dfcf1cc31c100889312b2af6c2cea5788f30f08e2` |

The packed little-endian three-origin SHA-256 is
`e2cc3b06ef5b480e0bf6bef8de77d91438e56f0b75c467875399219708479927`.
The pure model generates named pointers and signed tint dwords without original
files or catalogs. The `light_palette_fields` guard requires the whole typed
range, exact bindings and all six descriptor fields, including page translation.
Tests check all three GNU instances, aliases, tints, malformed fields and pages,
and independent generation. No padding, BSS or instruction credit is added.
