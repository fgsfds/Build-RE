# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee with restored MACT

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 394,774 | 76.816% |
| Guarded replacements | 10,632 | 2.069% |
| Verified inline ASM | 15,938 | 3.101% |
| Assembly source | 8,830 | 1.718% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 83,746 | 16.296% |
| **Total** | **513,920** | **100%** |

### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 372,814 | 72.543% |
| Guarded replacements | 10,632 | 2.069% |
| Verified inline ASM | 15,699 | 3.055% |
| Assembly source | 8,737 | 1.700% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 106,038 | 20.633% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 307,402 | 59.815% |
| Guarded replacements | 10,632 | 2.069% |
| Verified inline ASM | 15,127 | 2.943% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 174,045 | 33.866% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 195,406 | 38.023% |
| Guarded replacements | 34,811 | 6.774% |
| Verified inline ASM | 4,725 | 0.919% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 272,264 | 52.978% |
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
