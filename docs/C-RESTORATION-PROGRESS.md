# C restoration progress

## Measured coverage

The [README](../README.md#restoration) measures the share of identified
instructions with a matching source implementation. Each release contributes
its own bytes, including shared code. The percentages use the totals below.

| Release | Instruction bytes | C | ASM to reconstruct | ASM to keep |
| --- | ---: | ---: | ---: | ---: |
| PowerSlave US retail | 446,883 | 44,995 | 387,592 | 14,296 |
| Exhumed EU retail | 451,137 | 44,785 | 392,056 | 14,296 |
| September 24 modified | 441,724 | 41,367 | 386,061 | 14,296 |
| **Total** | **1,339,744** | **131,147** | **1,165,709** | **42,888** |

**90.211% remains in assembly** including inline code. The current C units
contain zero inline instructions. The [independent build](INDEPENDENT-BUILD.md)
uses assembly throughout and consumes no precompiled game code. WMAKE / WLINK
measures a separate, overlapping share. No independent Watcom link has yet
qualified for credit.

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
| PowerSlave US retail | 45,623 | 445,051 | 44,995 |
| Exhumed EU retail | 45,413 | 449,309 | 44,785 |
| September 24 modified | 41,995 | 439,915 | 41,367 |

The verifier reports matched bytes over the primary CODE object. The current
matches include 628 bytes of tables and alignment per release. The README
excludes these bytes and includes instructions outside that object. Recompute
the intersections when registrations change. Keep compiler hashes and per-unit
flags in the [manifest](../tools/inputs/c-units.json).
