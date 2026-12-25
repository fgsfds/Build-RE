# Restoration status

See the [restoration chart](../README.md#restoration) for the full image and
the [measurement rules](EXACT-BUILD.md#assembly-attribution) for what counts as C.

## Measured coverage

<!-- code-attribution:start -->
| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 165,629 | 32.229% |
| Guarded replacements | 57,035 | 11.098% |
| Verified inline ASM | 3,729 | 0.726% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 56 | 0.011% |
| Precompiled code | 280,752 | 54.630% |
| **Total** | **513,920** | **100%** |
<!-- code-attribution:end -->

## Resume points

- Run the [batch planner](RESTORATION-WORKFLOW.md#plan-a-batch) with the
  independent original. Compare the Build public list against the existing
  register of C spans before taking a whole public as a unit.
- The [rasterizer](EXACT-BUILD.md#build-rasterizer) builds from source.
  Prioritize the remaining ENGINE publics and existing guarded C spans.
- Work on whole compiler contexts for shared returns, the runtime interpreter,
  overhead map and movement. Check register lifetimes, overflow, aliasing
  and division faults before replacing existing guarded instructions.
- Keep verified inline helpers in the assembly total. Test original compiler
  idioms and symbolic bindings before adding constraints. See the
  [research notes](C-REWRITE-ATTEMPTS.md) for specific failed approaches.
