# Stored DOS runtime state

Two Watcom contributions add 138 named data bytes and six alignment bytes per
release. Their source notice and modification date are retained in the assembly
and [DOS-RUNTIME-STATE-NOTICE.txt](DOS-RUNTIME-STATE-NOTICE.txt). The applicable
license is the [Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).

The historical Watcom 10.0 GA OMF members establish `crwd386`'s 65-byte DATA
extent and `dosinite`'s 73-byte extent. The archived members reproduce their
one-byte and 603-byte code contributions in all three releases after resolving
the named OMF targets. All 36 absolute dosinite sites match original LE records;
the other four OMF operands are relative. These matches corroborate historical
field layouts, without making the libraries build dependencies or establishing
a compiler pin for C conversion. The media fingerprint and linker mechanism
are documented in [runtime alignment](WATCOM-DATA-ALIGNMENT.md).

The GA `LIB386/math387r.lib` SHA-256 is
`ccc96d4aa29c2c798da9c57a085e02614e88739b46cd1c47609fd39c5c8647c9`.
The `crwd386` member SHA-256 is
`fbb1dd0af540344544d8993a94ed31ddde7a69baeff51827c380b54a9d27d2cb`;
the `dosinite` member is
`9526291b4f19a333ca901af8b5d6cc193f3b0db7b06115423d33b0fd6abcc50e`.

## Named startup globals

| Offset | Field | Stored width |
| --- | --- | --- |
| 0, 4, 8, 12 | Dynamic end, usable-memory end, command line, program name | Four dwords |
| 16 | PSP selector and explicitly paired zero word | Two words |
| 20, 24, 28, 32 | Stack limits, alternate stack size and pointer | Four dwords |
| 36, 40, 44 | Two console character states and child-process state | Three dwords |
| 48 | `__no87` | Word |
| 50, 51, 52 | Extender, subtype, X-32VM | Three bytes |
| 53, 57 | Environment offset and selector | Dword and word |
| 59, 60 | DOS major and minor version | Two bytes |
| 61 | Floating-point exception callback | Near code pointer dword |

All scalar defaults are zero. `__STACKLOW` aliases `__x386_stacklow` and
`__FPE_handler` aliases `___FPE_handler`. The original `cstrt386` stores the full
BP word into `__no87`; the independently named extender byte begins at +50.
The later published source's byte declaration is therefore not applied to DOS.
The published PSP declaration explicitly contains two words. The original
environment-pointer stores independently preserve its offset and selector.

The callback targets the debug-named `__null_FPE_rtn`, which is a single RET in
each release. Its exact descriptor is `[61, 7, 16, 1, target, page]`:

| Release | crwd386 origin | dosinite origin | Callback target | Object 3 page |
| --- | ---: | ---: | ---: | ---: |
| US | 52756 | 52960 | 414068 | 12 |
| EU | 52316 | 52520 | 415032 | 12 |
| September | 53248 | 53452 | 408932 | 13 |

## Saved emulator state

The published `dosinite` implementation and historical assembler fixture
explicitly declare fourteen zero dwords for `sysregs`: twelve needed slots and
two additional slots. They then declare two dwords of `oldidt`, the saved
interrupt-seven offset dword, selector word, machine-status word and hook byte.
The 73-byte historical SEGDEF and resolved original operands confirm those
extents. `oldidt` remains explicitly declared storage even though the linked
DOS paths use a local stack descriptor instead. This is not an inferred reserve.

Following `abort` and `environ` OMF pieces are PUBLIC, DWORD-aligned DATA
contributions. Their original boundaries establish exactly three fill bytes
after each named state group. No symbol, relocation operand or target intersects
either fill. GNU source generates the minimum alignment from the field end.

## Provenance and validation

The source family is pinned to Open Watcom commit
`ea9d6d3f47b163555dc12174dd367316c18a168b`.

| Source | Git blob SHA-1 |
| --- | --- |
| [crwd386.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/crwd386.asm) | `378b6a19d2c2af0617f00748a96462244c476836` |
| [cstrt386.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/a/cstrt386.asm) | `0557fda39402dd5bdcccbacc1b03074c220c616a` |
| [dosinite.asm](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/fpu/a/dosinite.asm) | `9a87d0af5aa6b71478366c538154bf6d7c912498` |
| [assembler fixture](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/wasmtest/test1/dosinite.asm) | `d71e0ff07c95ca9dfc8e0e648400c812418efe30` |

The pure Python model packs each named field and computes alignment. Independent
original aggregate/origin hashes guard its shape, defaults and placement.
`watcom_dos_runtime_fields` requires the complete named range followed by its
exact alignment range, correct bindings and all six relocation fields, including
the physical page adjustment. Tests verify all six GNU instances, DOS widths,
rejected changes, page translation and generation without original files.
