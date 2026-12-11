# Restoration status

Current checkpoint: 2026-12-11, Europe/Belgrade. Restoration is active.
`stereonextpage` now matches its 372-byte span with 285 compiler-generated
bytes, 77 guarded bytes and 10 verified inline bytes. The exact-image gate
passes.

## Measured coverage

| Category | Code-bearing bytes |
| --- | ---: |
| Compiler-generated C, lower bound | 165,183 |
| Guarded instruction replacements, upper bound | 56,952 |
| Verified inline assembly | 3,653 |
| Inline-containing code not yet classified | 56 |
| Assembly source, upper bound | 2,612 |
| Pinned engine/library code not yet attributed | 285,464 |
| Whole denominator | 513,920 |

Remaining assembly **<=67.8582%** including inline, guards, unclassified spans,
and unattributed pinned objects. Standalone registered spans: **<=27.6959%**.
The denominator excludes 2,229 verified C data bytes and can include embedded
data/alignment. See [EXACT-BUILD.md](EXACT-BUILD.md) for measurement scope.

## Resume points

- Continue ENGINE/A and pinned library restoration using the pinned
  NBlood/Redneck-Rampage-RE reference and Ghidra workflow.
- Reduce guards and inline primitives as well as adding C spans. High-cost
  candidates include the runtime interpreter, overhead map, player/actor
  movement, handle-tree deletion, cache transfers and allocation.
- Small shared-frame remnants need context-aware compilation:
  `mc_log_detail`, `mc_slow_active`, `mc_tree_first`.
- Collision helpers retain overflow, aliasing and native division faults;
  retry frame/register allocation. See research notes for probe evidence.

## Estimate checkpoints

Active goal seconds exclude requested pauses. The projection extrapolates the
cumulative measured rate over the remaining scope; irreducible assembly and
harder routines make it approximate.

| Checkpoint | Active seconds | Compiler bytes | Projected hours remaining |
| --- | ---: | ---: | ---: |
| Reaudited baseline | 134 | 1,993 | - |
| Redneck `setgamemode` C | 124,729 | 164,898 | 74.2 |
| ENGINE `stereonextpage` C | 133,074 | 165,183 | 78.9 |

Projection: `(513920 - C) * (seconds - 134) / (C - 1993) / 3600`.