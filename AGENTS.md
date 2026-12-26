# PowerSlave-RE restoration

- Work in English on `main`. Preserve `assembly` as the original reconstruction.
  Leave `restoration/assembly` and unrelated work alone. A setup or documentation
  request leaves restoration paused. Work as the primary assistant without
  subagents.
- Use the installed **matching-decomp** plugin on demand. Start with
  `match-binary` and `verify-reconstruction`. Follow the
  [PowerSlave workflow](docs/RESTORATION-WORKFLOW.md) with Python 3.12 and
  the [local tool pins](tools/inputs/c-units.json).
- [Plan a batch](docs/RESTORATION-WORKFLOW.md#plan-a-batch) across game,
  Build and library code. Prefer whole units and readable, defined C. Use
  focused checks and reuse unchanged inputs while iterating. Aim for 500–1,000
  new compiler bytes, a coherent module or linker milestone, or 60–90 productive
  minutes per checkpoint. Stop earlier for risk, user direction or quota limits.
- Budget roughly 80% of restoration time for source recovery and 20% for
  compiler research and [conventional linking](docs/RESTORATION-WORKFLOW.md#historical-linking).
  Keep reusable matching-decomp fixes separate from game changes.
- Use windowless DOSBox Staging for authorized compiler work after
  [qualifying the runner](docs/RESTORATION-WORKFLOW.md#compiler-environment).
  Serialize this checkout's launches and confirm termination before the next.
  Leave other projects' processes alone. Skip gameplay smoke tests.
- Freeze inputs and run [acceptance](docs/RESTORATION-WORKFLOW.md#acceptance)
  once per batch. Preserve all three self-contained builds. Require exact
  bytes, reachable entries and LE relocation sites, classes, widths and targets
  in every release. Never patch compiler output or use original payloads to
  fill gaps.
- Refresh the [README](README.md#restoration) when [measurements](docs/C-RESTORATION-PROGRESS.md#measured-coverage)
  change. Report remaining assembly including inline code. Keep evidenced
  original assembly. Give no C credit for hand assembly, precompiled code,
  data, extracts or unverified matches.
- For authorized commits use `fgsfds <4870330+fgsfds@users.noreply.github.com>`
  and sign with `141D19E46490A9B1`. Verify the signature and remote tip.
  Follow [CI for the exact pushed commit](docs/RESTORATION-WORKFLOW.md#publishing-and-ci)
  and resolve failures before publishing again.

## Source references

At checkpoints check [Fate-RE](https://github.com/fgsfds/Fate-RE),
[Deer-RE](https://github.com/fgsfds/Deer-RE) and
[Lot7P-RE](https://github.com/fgsfds/Lot7P-RE) read-only for reusable Build,
audio, Watcom and linker work. Consult [historical ports](docs/HISTORICAL-PORT-REVIEW.md)
where useful. Preserve attribution and licenses. Test each candidate against
PowerSlave and Exhumed's own binaries and fixups.

## Documentation rules

Keep commands in the workflow, contracts near code and measurements in
[progress](docs/C-RESTORATION-PROGRESS.md). Keep only unresolved evidence
that changes a future probe in [attempts](docs/C-RESTORATION-ATTEMPTS.md).
Remove resolved notes. Replace snapshots and link to existing evidence.
Keep originals, experiments, disassembly, logs, build outputs and session
history in ignored `work/` or outside the checkout. Review affected links
and avoid unrelated documentation churn.
