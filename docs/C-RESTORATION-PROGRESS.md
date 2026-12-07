# Current restoration state

The restoration goal is paused. Coverage below is from the last verified production build.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 16,298 | 16,295 |
| Authored inline assembly bytes | 722 | 724 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 313,241 | 313,241 |
| Assembly including inline /source-owned instructions | 95.121659% | 94.958402% |
| All unconverted instructions including opaque | 97.482273% | 97.439713% |

135 registered units; 131/132 active placements; 271/272 compiled CODE definitions. Historical sections:97/98. Mixed placements:31/32. Total restored C:32,593 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): unresolved mismatches and evidenced next probes.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): source references and qualification evidence; unregistered research earns no C credit.

[Timing history](C-RESTORATION-HISTORY.json) retains the measurements and pauses used for remaining-time estimates.
