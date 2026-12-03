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
  `/5r /s /otexan /bt=dos` (`crc.c`), and `/4r /s /ox /bt=dos` (`save.c`).
- **C-restored modules** (5 units, 100% byte-identical + relocation-exact across
  all three releases via `tools/c_restoration.py`, 0 inline-asm bytes):
  - `powerslave-us-retail`: native C `1,767 / 445,051` (`0.397%`), remaining
    assembly (incl. inline) `443,284 / 445,051` (`99.603%`)
  - `exhumed-eu-retail`: native C `1,767 / 449,309` (`0.393%`), remaining
    assembly (incl. inline) `447,542 / 449,309` (`99.607%`)
  - `powerslave-1996-09-24-modified`: native C `1,768 / 439,915` (`0.402%`),
    remaining assembly (incl. inline) `438,147 / 439,915` (`99.598%`)
