# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 385,326 | 74.978% |
| Guarded replacements | 15,930 | 3.100% |
| Verified inline ASM | 15,878 | 3.090% |
| Assembly source | 8,830 | 1.718% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 87,956 | 17.115% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 363,366 | 70.705% |
| Guarded replacements | 15,930 | 3.100% |
| Verified inline ASM | 15,639 | 3.043% |
| Assembly source | 8,737 | 1.700% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 110,248 | 21.452% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 297,954 | 57.977% |
| Guarded replacements | 15,930 | 3.100% |
| Verified inline ASM | 15,067 | 2.932% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 178,255 | 34.685% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 185,958 | 36.184% |
| Guarded replacements | 40,109 | 7.805% |
| Verified inline ASM | 4,665 | 0.908% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 276,474 | 53.797% |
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
