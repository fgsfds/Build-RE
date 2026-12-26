# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 361,556 | 70.353% |
| Guarded replacements | 29,555 | 5.751% |
| Verified inline ASM | 15,091 | 2.936% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 98,976 | 19.259% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 348,277 | 67.769% |
| Guarded replacements | 29,555 | 5.751% |
| Verified inline ASM | 14,867 | 2.893% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 112,479 | 21.886% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 282,865 | 55.041% |
| Guarded replacements | 29,555 | 5.751% |
| Verified inline ASM | 14,295 | 2.782% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 180,486 | 35.119% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 170,869 | 33.248% |
| Guarded replacements | 53,734 | 10.456% |
| Verified inline ASM | 3,893 | 0.758% |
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
