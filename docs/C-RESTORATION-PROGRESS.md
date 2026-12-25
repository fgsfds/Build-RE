# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
### Complete Build and Apogee sources

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 343,730 | 66.884% |
| Guarded replacements | 32,741 | 6.371% |
| Verified inline ASM | 14,844 | 2.888% |
| Assembly source | 8,742 | 1.701% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 113,863 | 22.156% |
| **Total** | **513,920** | **100%** |

### Watcom 11.0 Build only

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 278,318 | 54.156% |
| Guarded replacements | 32,741 | 6.371% |
| Verified inline ASM | 14,272 | 2.777% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 181,870 | 35.389% |
| **Total** | **513,920** | **100%** |

### Bundled compiler and CI

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 166,322 | 32.363% |
| Guarded replacements | 56,920 | 11.076% |
| Verified inline ASM | 3,870 | 0.753% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 280,089 | 54.501% |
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
