# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 395,417 | 76.941% |
| Guarded replacements | 10,557 | 2.054% |
| Verified inline ASM | 15,996 | 3.113% |
| Assembly source | 8,830 | 1.718% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 83,120 | 16.174% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 373,457 | 72.668% |
| Guarded replacements | 10,557 | 2.054% |
| Verified inline ASM | 15,757 | 3.066% |
| Assembly source | 8,737 | 1.700% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 105,412 | 20.511% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 308,045 | 59.940% |
| Guarded replacements | 10,557 | 2.054% |
| Verified inline ASM | 15,185 | 2.955% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 173,419 | 33.744% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 196,049 | 38.148% |
| Guarded replacements | 34,736 | 6.759% |
| Verified inline ASM | 4,783 | 0.931% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 271,638 | 52.856% |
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
