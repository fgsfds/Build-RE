# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 376,188 | 73.200% |
| Guarded replacements | 18,015 | 3.505% |
| Verified inline ASM | 15,822 | 3.079% |
| Assembly source | 8,830 | 1.718% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 95,065 | 18.498% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 360,542 | 70.155% |
| Guarded replacements | 18,015 | 3.505% |
| Verified inline ASM | 15,598 | 3.035% |
| Assembly source | 8,737 | 1.700% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 111,028 | 21.604% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 295,130 | 57.427% |
| Guarded replacements | 18,015 | 3.505% |
| Verified inline ASM | 15,026 | 2.924% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 179,035 | 34.837% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 183,134 | 35.635% |
| Guarded replacements | 42,194 | 8.210% |
| Verified inline ASM | 4,624 | 0.900% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 277,254 | 53.949% |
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
