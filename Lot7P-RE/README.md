# Lot7P-RE

Byte-identical reconstruction of Legend of the Seven Paladins 3D for DOS.
Both releases of `LAART000.DAT` (campaign), `LTART000.DAT` (prologue), and the
shared `75.EXE` launcher build entirely from tracked source.

[Build-RE](../README.md) · [Workflow](docs/RESTORATION-WORKFLOW.md) · Assembly snapshot `Lot7P-RE/assembly`

## Restoration

<!-- code-attribution:start -->

| Measure | Retail 1.00 | Update (1994-11-04) |
| --- | ---: | ---: |
| Restored C | **31.722%** `███████▋░░░░░░░░░░░░░░░░` | **31.751%** `███████▋░░░░░░░░░░░░░░░░` |
| ASM to reconstruct | **64.513%** `███████████████▌░░░░░░░░` | **64.479%** `███████████████▌░░░░░░░░` |
| ASM to keep | **3.765%** `▉░░░░░░░░░░░░░░░░░░░░░░░` | **3.770%** `▉░░░░░░░░░░░░░░░░░░░░░░░` |
| WMAKE / WLINK | **20.681%** `█████░░░░░░░░░░░░░░░░░░░` | **20.712%** `█████░░░░░░░░░░░░░░░░░░░` |
| Precompiled code | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` | **0.000%** `░░░░░░░░░░░░░░░░░░░░░░░░` |

<!-- code-attribution:end -->

## Build

For the full Windows check, put each compiler and its companion files
under the corresponding local directory in this project. Use
`work/watcom105/binw`, `work/watcom901/binw` and `work/watcom95b/binw`.
Each directory must contain wcc386.exe. Place DOSBox Staging and its DLLs in
work/dosbox-staging. See [pinned tools](docs/TOOLCHAIN-RECOVERY.md).
The Windows [NASM 3.02 license](tools/inputs/nasm/LICENSE) accompanies the assembler.

Requires Python 3.10+ and NASM. Assembly mode needs no original binaries:

```text
python tools/build_game.py work/out --nasm tools/inputs/nasm/nasm.exe
```

For C mode, also supply the pinned Watcom 10.5, 9.01 and 9.5b tools and DOSBox
Staging 0.83.1. Each compiler must be named `wcc386.exe` under `binw`:

```text
python tools/build_game.py work/out --nasm tools/inputs/nasm/nasm.exe --wcc386 <watcom105>/binw/wcc386.exe --wcc386-901 <watcom901>/binw/wcc386.exe --wcc386-95b <watcom95b>/binw/wcc386.exe --dosbox <dosbox>
```

The builder checks tool identities and every complete output hash, then writes
`C-ATTRIBUTION.JSON`. Missing profiles or unsupported objects fail; C mode has
no silent assembly fallback. See [tool recovery](docs/TOOLCHAIN-RECOVERY.md).

## Verify and continue

The reference directory must contain `retail-1.00` and `patched-1994-11-04`:

```text
python tools/verify.py <references> --nasm tools/inputs/nasm/nasm.exe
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
