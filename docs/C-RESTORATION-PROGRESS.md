# C restoration progress

- **Branch**: `c-restoration`
- **Assembly baseline**: 100.000% self-contained across all three releases
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`)
  via `tools/build_source_only.py` and `tools/verify_source.py`.
- **Compiler pin**: Watcom C/C++32 10.0 GA DOS `wcc386.exe`
  (`a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65`) +
  `w32run.exe` (`d9028582ce7d2d7b0990d677e1947c10e0b0deaefb32d78319fbd2cea603cfcf`)
  in windowless DOSBox (`dcfd46fa521f5ce89dce3bf026056f3a1d15533f80321ee887403e30d7949f5e`);
  verified flags `/5r /s /ox /bt=dos` (`random.c`, `timer.c`, `cdrom.c`) and
  `/5r /s /otexan /bt=dos` (`crc.c`).
- **C-restored modules** (4 units, 100% byte-identical + relocation-exact across
  all three releases via `tools/c_restoration.py`, 0 inline-asm bytes):
  - `powerslave-us-retail`: native C `688 / 445,051` (`0.155%`), remaining
    assembly (incl. inline) `444,363 / 445,051` (`99.845%`)
  - `exhumed-eu-retail`: native C `688 / 449,309` (`0.153%`), remaining
    assembly (incl. inline) `448,621 / 449,309` (`99.847%`)
  - `powerslave-1996-09-24-modified`: native C `689 / 439,915` (`0.157%`),
    remaining assembly (incl. inline) `439,226 / 439,915` (`99.843%`)
