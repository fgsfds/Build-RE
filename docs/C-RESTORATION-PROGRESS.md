# C restoration progress

## Measured coverage

The [README](../README.md#restoration) measures the share of identified
instructions with a matching source implementation. Each release contributes
its own bytes, including shared code. The percentages use the totals below.

| Release | Instruction bytes | C | ASM to reconstruct | ASM to keep |
| --- | ---: | ---: | ---: | ---: |
| PowerSlave US retail | 446,883 | 46,846 | 385,741 | 14,296 |
| Exhumed EU retail | 451,137 | 46,636 | 390,205 | 14,296 |
| September 24 modified | 441,724 | 43,218 | 384,210 | 14,296 |
| **Total** | **1,339,744** | **136,700** | **1,160,156** | **42,888** |

**89.797% remains in assembly** including inline code. The current C units
contain zero inline instructions. The [independent build](INDEPENDENT-BUILD.md)
uses assembly throughout and consumes no precompiled game code. WMAKE / WLINK
measures a separate, overlapping share. The [numeric subsystem](../experiments/conventional/README.md)
links 450 matching instruction bytes with 21 native relocations per release.
Its 1,350 bytes overlap the C total. The three complete builds still use the
assembly versions.

### What counts

- Sum the instruction counts from [assembly coverage](../tools/restoration_coverage.py)
  for the primary LE object, the real-mode handler in object 2 (140 bytes) and
  the DOS stub (9,376 bytes) in each file. Object 3 contributes only data.
  Exclude embedded data, declared alignment, loader records and debug metadata.
- For C, resolve each [registered unit](../tools/inputs/c-units.json) by
  release. Use the full span for a whole unit and the selected public symbol
  through the next public or module end for a function. Take the union within
  each file, remove [module data ranges](../tools/source_modules.py) and count
  only verified instructions. Count aliases once. Inline instructions stay
  in assembly. Precompiled code stays in the denominator and earns no C credit.
- The current retention plan covers the six original `.asm` modules in the
  [Watcom debug records](../tools/inputs/debug-metadata.json) (`a`, `aila`,
  `ailssa`, `bimo`, `joystick`, `netasm`, 13,541 primary-object instruction
  bytes), the real-mode `bimo` handler (140), Watcom `cstrt386` and BEGTEXT
  (607), and the DOS BEGTEXT and DOSSEG markers (8). Treat the remaining
  assembly as candidates until evidence supports keeping another range.
- Count [conventional linking](RESTORATION-WORKFLOW.md#historical-linking)
  only for placements verified from a real WLINK output. The optional library
  comparison and the Python OMF verifier give no WLINK credit.

### Comparing the C verifier

The [C verifier](../tools/c_restoration.py) checks 73 units. Eight use whole
modules in every release. `aistuff` also uses a whole module in both retail
releases. The other selections depend on the release.

| Release | Matched span bytes | Primary CODE object | Matched instructions |
| --- | ---: | ---: | ---: |
| PowerSlave US retail | 47,474 | 445,051 | 46,846 |
| Exhumed EU retail | 47,264 | 449,309 | 46,636 |
| September 24 modified | 43,846 | 439,915 | 43,218 |

The verifier reports the union of C instruction sites and the matched
span bytes over the primary CODE object. The current
matches include 628 bytes of tables and alignment per release. The README
excludes these bytes and includes instructions outside that object. Recompute
the intersections when registrations change. Keep compiler hashes and per-unit
flags in the [manifest](../tools/inputs/c-units.json).

## C data references

The [literal resolver](../tools/c_literals.py) uses the actual OMF
`CONST` bytes including each terminating NUL. It requires one identical
string in the calling module's DGROUP contributions. This distinguishes
identical messages in different drivers. It also preserves the September
disc filename and the single-byte DOS indentation character. Alignment
residue after strings is outside this measure.

The C sources now supply the save names, network options, diagnostics
and driver strings previously masked by 323 manual offset entries.
The numeric build also replaces the seed placement override with public
symbols. These checks apply to the selected C code. Unregistered functions
in the same files may still contain provisional data or code.

## Build geometry

The engine profile `/4r /s /or /bt=dos` preserves the ten previously
matched entries. It also reproduces the clipping, ordering, sector search
and sprite positioning routines in [engine.c](../src/c/engine.c).
The [1995 structures](../src/c/build95.h) have unsigned sector wall ranges.
A wall has the adjacent sector at +10 and the opposite wall at +12.
`BuildNear` follows the sector, while `dragpoint` follows the opposite wall.

The adaptations use [Fate's engine](https://github.com/fgsfds/Fate-RE/tree/57e5fffad69795465934406c68d52e551720e010/src/engine)
and [Deer's engine](https://github.com/fgsfds/Deer-RE/blob/7258d93ae6fc1aadf2d365bdbf64a8419ff59380/src/build/engine.c)
under [BUILDLIC.TXT](../BUILDLIC.TXT). Lot7P uses a different ray crossing
test. [PowerSlaveEX](https://github.com/svkaiser/PowerslaveEX) implements
the console game with its own collision system.
