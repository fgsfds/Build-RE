# PowerSlave-RE restoration

Work in English on `main` unless directed otherwise. Preserve `assembly`, `restoration/assembly`
and unrelated work. Setup or documentation never resumes a paused goal.

Load [matching-decomp@decomp-tools](docs/RESTORATION-WORKFLOW.md#matching-decomp)
on demand. Use `match-binary` for source, `verify-reconstruction` for checks.
Fix reusable gaps in the plugin with a game-agnostic test. Reinstall and retest separately.

## Final acceptance

Maximize readable, defined C in whole units. Document why retained assembly
is original or necessary. One failed probe is inconclusive. Aim for 80% source
work and 20% toolchain recovery.

Keep the exact build until [clean historical WMAKE/WLINK builds](docs/RESTORATION-WORKFLOW.md#historical-linking)
reproduce PowerSlave US, Exhumed EU and PowerSlave September with native relocations.
Require zero precompiled code and no Python from staging through linking.
Verify bytes, reachable entries, LE bindings and regressions independently.

## Working loop

- [Plan across game, Build and libraries](docs/RESTORATION-WORKFLOW.md#plan-a-batch)
  from [c-units.json](tools/inputs/c-units.json). Check release selections and
  [qualify the runner](docs/RESTORATION-WORKFLOW.md#compiler-environment).
- [Iterate](docs/RESTORATION-WORKFLOW.md#match-and-iterate), then freeze inputs
  for [acceptance](docs/RESTORATION-WORKFLOW.md#acceptance) starting with
  `tools/c_restoration.py`. Verify LE sites, classes, widths and targets in all
  three self-contained builds. Never patch output or insert original payloads.
- Refresh [README](README.md#restoration) when [measurements](docs/C-RESTORATION-PROGRESS.md#measured-coverage)
  change. Data, extracts and unverified matches earn no C credit.
- Use Python 3.12 and pinned tools. Keep private inputs and logs in ignored
  `work/`. Serialize this checkout's windowless DOSBox Staging runs.
  Confirm exit before relaunch. Leave other processes alone. Skip gameplay smoke.
- Report standalone, inline, total and retained assembly plus precompiled
  code as shares of each build's CODE. WLINK coverage overlaps them.

## Coordination

The optional low-cost [powerslave-helper](.codex/agents/powerslave-helper.toml) handles read-only checks.
Verify findings. The integrator owns edits, acceptance, metrics and publication.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and [CI for that SHA](docs/RESTORATION-WORKFLOW.md#publishing-and-ci).
Resolve failures before publishing again.

## Source references

At checkpoints check [Fate-RE](https://github.com/fgsfds/Fate-RE),
[Deer-RE](https://github.com/fgsfds/Deer-RE) and
[Lot7P-RE](https://github.com/fgsfds/Lot7P-RE) read-only for reusable Build,
audio, Watcom and linker work. Consult [historical ports](docs/HISTORICAL-PORT-REVIEW.md)
where useful. Preserve attribution and licenses. Test each candidate against
PowerSlave and Exhumed's own binaries and fixups.

## Documentation rules

Keep commands in the workflow, ABI evidence near code and current measurements
in [progress](docs/C-RESTORATION-PROGRESS.md). Keep [attempts](docs/C-RESTORATION-ATTEMPTS.md)
only while they change a future probe. Replace snapshots, remove resolved notes
and check links. Keep session history and outputs private.
