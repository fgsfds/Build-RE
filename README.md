# Lot7P-RE

Byte-identical reconstruction of Legend of the Seven Paladins 3D for DOS.
Both releases of `LAART000.DAT` (campaign), `LTART000.DAT` (prologue), and the
shared `75.EXE` launcher build entirely from tracked source.

## Restoration

**100% binary match.** All 1,436,064 bytes match across the four game images
and one shared launcher. C restoration continues on `main`. The original
reconstruction is on [`assembly`](https://github.com/fgsfds/Lot7P-RE/tree/assembly).

<!-- code-attribution:start -->

| Measure | Retail 1.00 | Update (1994-11-04) |
| --- | ---: | ---: |
| Restored C | **27.527%** `██████▋░░░░░░░░░░░░░░░░░` | **27.559%** `██████▋░░░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **69.250%** `████████████████▋░░░░░░░` | **69.213%** `████████████████▋░░░░░░░` |
| ASM to keep | **3.223%** `▊░░░░░░░░░░░░░░░░░░░░░░░` | **3.228%** `▊░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **15.360%** `███▋░░░░░░░░░░░░░░░░░░░░` | **15.388%** `███▊░░░░░░░░░░░░░░░░░░░░` |
| Precompiled code | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

Each column measures instruction bytes in that edition’s campaign, prologue
and shared `75.EXE` launcher. [ASM to keep](docs/RESTORATION-WORKFLOW.md#measured-coverage)
includes inline assembly. [WMAKE / WLINK](docs/RESTORATION-WORKFLOW.md#historical-linking)
measures the share also built with the independent linker. The goal is
maximum readable C with justified assembly and a historical build of all
five files without Python or precompiled code.
See the [November 1994 patch comparison](docs/PATCH-1994-11-04.md) for the
changes between releases.

## Build

Requires Python 3.10+ and NASM. Assembly mode needs no original binaries:

```text
python tools/build_game.py out --nasm <nasm>
```

For C mode, also supply the pinned Watcom 10.5, 9.01 and 9.5b tools and DOSBox
Staging 0.83.1. Each compiler must be named `wcc386.exe` under `binw`:

```text
python tools/build_game.py out --nasm <nasm> --wcc386 <watcom105>/binw/wcc386.exe --wcc386-901 <watcom901>/binw/wcc386.exe --wcc386-95b <watcom95b>/binw/wcc386.exe --dosbox <dosbox>
```

The builder checks tool identities and every complete output hash, then writes
`C-ATTRIBUTION.JSON`. Missing profiles or unsupported objects fail; C mode has
no silent assembly fallback. See [tool recovery](docs/TOOLCHAIN-RECOVERY.md).

## Verify and continue

The reference directory must contain `retail-1.00` and `patched-1994-11-04`:

```text
python tools/verify.py <references> --nasm <nasm>
python -m unittest discover -s tests
```

Set `LOT7P_TEST_NASM` to enable isolated assembly builds in the test suite.
For matching C, [configure the pinned paths](docs/RESTORATION-WORKFLOW.md#plan-a-batch)
then use `python tools/restore.py batch --finish`.

- [Restoration workflow, Ghidra and compiler profiles](docs/RESTORATION-WORKFLOW.md)
- [Executable layout, source references and porting pitfalls](docs/RECONSTRUCTION.md)
- [Unresolved compiler attempts](docs/C-RESTORATION-ATTEMPTS.md)
- [Focused probes and release checks](docs/RESTORATION-WORKFLOW.md#focused-attempts)
- [Historical source licenses](LICENSES/README.md)
