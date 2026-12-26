# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 358,073 | 69.675% |
| Guarded replacements | 30,871 | 6.007% |
| Verified inline ASM | 15,054 | 2.929% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 101,180 | 19.688% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 346,961 | 67.513% |
| Guarded replacements | 30,871 | 6.007% |
| Verified inline ASM | 14,867 | 2.893% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 112,479 | 21.886% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 281,549 | 54.785% |
| Guarded replacements | 30,871 | 6.007% |
| Verified inline ASM | 14,295 | 2.782% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 180,486 | 35.119% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 169,553 | 32.992% |
| Guarded replacements | 55,050 | 10.712% |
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
