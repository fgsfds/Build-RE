# Restoration status

Current checkpoint: 2026-12-11, Europe/Belgrade. Restoration is active.

`ExitVBEBuf` has 45 compiler bytes and 42 verified inline bytes;
`uninstallbistereohandlers` has 79 compiler bytes and 38 guarded bytes.
`mc_log_detail` shares `mc_log_indent`'s compiled tail; `mc_tree_first` and
`mc_slow_active` use shared MemCheck compilation contexts. `code_5aedd` now
matches 16 bytes as C against the pinned Watcom `flush` and `flushall` routines;
the adjacent five-byte jump thunk and three alignment bytes remain separate.
The exact image gate passes: 833,363 bytes, SHA-256
`6b72d5979d5fb308079f79707ffb3c3a59f43615fd875f6ed8b3bc4b8e462298`.

## Measured coverage

| Category | Code-bearing bytes |
| --- | ---: |
| Compiler-generated C, lower bound | 165,569 |
| Guarded instruction replacements, upper bound | 57,035 |
| Verified inline assembly | 3,695 |
| Inline-containing code not yet classified | 56 |
| Assembly source, upper bound | 2,530 |
| Pinned engine/library code not yet attributed | 285,035 |
| Whole denominator | 513,920 |

Remaining assembly **<=67.7831%** including inline, guards, unclassified spans,
and unattributed pinned objects. Standalone registered spans: **<=27.6628%**.
The denominator excludes 2,229 verified C data bytes and can include embedded
data/alignment. See [EXACT-BUILD.md](EXACT-BUILD.md) for measurement scope.

## Resume points

- Continue ENGINE/A and pinned library restoration using the pinned
  NBlood/Redneck-Rampage-RE reference and Ghidra workflow.
- Reduce guards and inline primitives as well as adding C spans. High-cost
  candidates include the runtime interpreter, overhead map, player/actor
  movement, handle-tree deletion, cache transfers and allocation.
- Keep using context-aware compilation for remaining split entries and shared
  returns.
- Collision helpers retain overflow, aliasing and native division faults;
  retry frame/register allocation. See research notes for probe evidence.

## Estimate checkpoints

Active goal seconds exclude requested pauses. The projection extrapolates the
cumulative measured rate over the remaining scope; irreducible assembly and
harder routines make it approximate.

| Checkpoint | Active seconds | Compiler bytes | Projected hours remaining |
| --- | ---: | ---: | ---: |
| Reaudited baseline | 134 | 1,993 | - |
| MemCheck `mc_slow_active` C | 147,077 | 165,508 | 87.0 |
| Watcom flush wrapper `code_5aedd` C | 149,373 | 165,524 | 88.3 |
| Opcode 48 selector C | 152,466 | 165,569 | 90.1 |

Projection: `(513920 - C) * (seconds - 134) / (C - 1993) / 3600`.
