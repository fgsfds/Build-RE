# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 372,177 | 72.419% |
| Guarded replacements | 20,596 | 4.008% |
| Verified inline ASM | 15,796 | 3.074% |
| Assembly source | 8,835 | 1.719% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 96,516 | 18.780% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 356,531 | 69.375% |
| Guarded replacements | 20,596 | 4.008% |
| Verified inline ASM | 15,572 | 3.030% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 112,479 | 21.886% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 291,119 | 56.647% |
| Guarded replacements | 20,596 | 4.008% |
| Verified inline ASM | 15,000 | 2.919% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 180,486 | 35.119% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 179,123 | 34.854% |
| Guarded replacements | 44,775 | 8.712% |
| Verified inline ASM | 4,598 | 0.895% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 278,705 | 54.231% |
| **Total** | **513,920** | **100%** |
<!-- code-attribution:end -->

## Resume points

- Run the [batch planner](RESTORATION-WORKFLOW.md#plan-a-batch) with the
  independent original. Prioritize guarded game and library routines.
- The [engine and cache](BUILD110.md) compile completely under Watcom
  11.0. The [rasterizer](EXACT-BUILD.md#build-rasterizer) builds from source.
  Keep measurements for the fallback compiler separate.
- Work on whole compiler contexts for shared returns, the runtime interpreter,
  overhead map and movement. Check register lifetimes, overflow, aliasing
  and division faults before replacing existing guarded instructions.
- Keep verified inline helpers in the assembly total. Test original compiler
  idioms and symbolic bindings before adding constraints. See the
  [research notes](C-REWRITE-ATTEMPTS.md) for specific failed approaches.
