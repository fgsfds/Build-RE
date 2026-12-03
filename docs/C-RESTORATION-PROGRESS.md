# C restoration progress

- **Branch**: `c-restoration`
- **Assembly baseline**: 100.000% self-contained across all three releases
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`)
  via `tools/build_source_only.py` and `tools/verify_source.py`.
- **Compiler pin**: Watcom C/C++32 10.0 GA DOS `wcc386.exe`
  (`a4f4da1b8b2cd4e38b2b041975fc6b1d131255ae5eb575828b02f927fbf9bf65`) +
  `w32run.exe` (`d9028582ce7d2d7b0990d677e1947c10e0b0deaefb32d78319fbd2cea603cfcf`)
  in windowless DOSBox (`dcfd46fa521f5ce89dce3bf026056f3a1d15533f80321ee887403e30d7949f5e`);
  verified flags `/5r /s /ox /bt=dos` (`random.c`, `timer.c`, `cdrom.c`, `cdaudio.c`),
  `/5r /s /otexan /bt=dos` (`crc.c`), `/4r /s /ox /bt=dos` (`save.c`,
  `light.c`, `bubbles.c`, `items.c`, `anims.c`, `input.c`, `lighting.c`,
  `view.c`, `map.c`, `runlist.c`, `sequence.c`, `sound.c`, `status.c`,
  `switch.c`, `move.c`, `gun.c`, `object.c`, `player.c`, `init.c`, `ruins.c`,
  `paul.c`, `net.c`, `config.c`, `serial.c`, `engine.c`, `queen.c`, `bullet.c`,
  `snake.c`, `grenade.c`, `roach.c`, `rat.c`, `wasp.c`, `spider.c`, `anubis.c`,
  `mummy.c`, `rex.c`, `scorp.c`, `lavadude.c`, `fish.c`, `lion.c`, `set.c`),
  and `/4r /s /or /bt=dos` (`record.c`, `trigdat.c`, `mono.c`, `aistuff.c`).
- **C-restored modules** (50 units — 5 whole modules + 45 per-function/per-release
  modules, 100% byte-identical + relocation-exact across all three releases via
  `tools/c_restoration.py`, 0 inline-asm bytes):
  - `powerslave-us-retail`: native C `10,256 / 445,051` (`2.304%`), remaining
    assembly (incl. inline) `434,795 / 445,051` (`97.696%`)
  - `exhumed-eu-retail`: native C `10,256 / 449,309` (`2.283%`), remaining
    assembly (incl. inline) `439,053 / 449,309` (`97.717%`)
  - `powerslave-1996-09-24-modified`: native C `8,821 / 439,915` (`2.005%`),
    remaining assembly (incl. inline) `431,094 / 439,915` (`97.995%`)
