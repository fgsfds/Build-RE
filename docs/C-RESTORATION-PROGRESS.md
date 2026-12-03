# C restoration progress

- **Branch**: `c-restoration`
- **Assembly baseline**: 100.000% self-contained across all three releases
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`)
  via `tools/build_source_only.py` and `tools/verify_source.py`.
- **Compiler pin**: Watcom C/C++32 10.0 GA DOS `wcc386.exe`
  (`a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65`) +
  `w32run.exe` (`d9028582ce7d2d7b0990d677e1947c10e0b0deaefb32d78319fbd2cea603cfcf`)
  in windowless DOSBox (`dcfd46fa521f5ce89dce3bf026056f3a1d15533f80321ee887403e30d7949f5e`);
  verified flags `/5r /s /ox /bt=dos` (`random.c`, `timer.c`, `cdrom.c`),
  `/5r /s /otexan /bt=dos` (`crc.c`), `/4r /s /ox /bt=dos` (`save.c`,
  `light.c`, `bubbles.c`, `items.c`, `anims.c`, `input.c`), and
  `/4r /s /or /bt=dos` (`record.c`, `trigdat.c`, `mono.c`, `aistuff.c`).
- **C-restored modules** (14 units — 5 whole modules + 9 per-function/per-release
  modules, 100% byte-identical + relocation-exact across all three releases via
  `tools/c_restoration.py`, 0 inline-asm bytes):
  - `powerslave-us-retail`: native C `4,922 / 445,051` (`1.106%`), remaining
    assembly (incl. inline) `440,129 / 445,051` (`98.894%`)
  - `exhumed-eu-retail`: native C `4,922 / 449,309` (`1.095%`), remaining
    assembly (incl. inline) `444,387 / 449,309` (`98.905%`)
  - `powerslave-1996-09-24-modified`: native C `4,380 / 439,915` (`0.996%`),
    remaining assembly (incl. inline) `435,535 / 439,915` (`99.004%`)
