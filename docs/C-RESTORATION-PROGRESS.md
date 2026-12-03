# C restoration progress

- **Branch**: `c-restoration`
- **Assembly baseline**: 100.000% self-contained across all three releases
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`)
  via `tools/build_source_only.py` and `tools/verify_source.py`.
- **Compiler pin**: Watcom C/C++32 10.0 GA DOS `wcc386.exe`
  (`a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65`) +
  `w32run.exe` (`d9028582ce7d2d7b0990d677e1947c10e0b0deaefb32d78319fbd2cea603cfcf`)
  in windowless DOSBox (`dcfd46fa521f5ce89dce3bf026056f3a1d15533f80321ee887403e30d7949f5e`);
  verified flags `/5r /s /ox /bt=dos` (`random.c`) and `/5r /s /otexan /bt=dos`
  (`crc.c`).
- **C-restored modules** (2 units, 450 bytes, 100% byte-identical + relocation-exact
  across all three releases via `tools/c_restoration.py`):
  - `powerslave-us-retail`: `450 / 445,051` code bytes (`0.101%`)
  - `exhumed-eu-retail`: `450 / 449,309` code bytes (`0.100%`)
  - `powerslave-1996-09-24-modified`: `450 / 439,915` code bytes (`0.102%`)
