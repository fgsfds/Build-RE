# Lot7P-RE restoration

Work in English on `main` unless directed otherwise. Preserve `assembly`
and unrelated work. Setup or documentation never resumes a paused goal.

Load [matching-decomp@decomp-tools](docs/RESTORATION-WORKFLOW.md#matching-decomp)
on demand. Use `match-binary` for source, `verify-reconstruction` for checks.
Fix reusable gaps in the plugin with a game-agnostic test. Reinstall and retest separately.

## Final acceptance

Maximize readable, defined C in whole units. Document why retained assembly
is original or necessary. One failed probe is inconclusive. Aim for 80% source
work and 20% toolchain recovery.

Keep the exact build until [clean historical WMAKE/WLINK builds](docs/RESTORATION-WORKFLOW.md#historical-linking)
reproduce both editions of both games and the shared `75.EXE` with native relocations.
Require zero precompiled code and no Python from staging through linking.
Verify bytes, reachable entries, LE and MZ bindings and regressions independently.

## Working loop

- [Plan across game, Build and libraries](docs/RESTORATION-WORKFLOW.md#plan-a-batch).
  Run `python tools/restore.py context <routine>`. Check
  [profiles](docs/RESTORATION-WORKFLOW.md#pinned-compiler-profiles)
  and both original launcher copies.
- Use `restore.py batch <units> --reuse-checks`. Freeze inputs and run
  [acceptance](docs/RESTORATION-WORKFLOW.md#acceptance) once with `batch --finish`.
  Use `validate` for one exact check. Build all five outputs in isolation.
  Verify LE sites, classes, widths and targets per edition.
- [Count the launcher once](docs/RESTORATION-WORKFLOW.md#measured-coverage)
  in combined totals. Unverified spans, data, extracts and handwritten
  instructions earn no C credit.
- Use Python 3.12 and pinned tools. Keep private inputs and logs in ignored
  `work/`. Serialize this checkout's windowless DOSBox Staging runs.
  Confirm exit before relaunch. Leave other processes alone. Skip gameplay smoke.
- Report standalone, inline, total and retained assembly plus precompiled
  code as shares of each build's CODE. WLINK coverage overlaps them.

## Coordination

The optional low-cost [lot7p-helper](.codex/agents/lot7p-helper.toml) handles read-only checks.
Verify findings. The integrator owns edits, acceptance, metrics and publication.
[Route research and review](docs/RESTORATION-AGENTS.md) with
`lot7p-restoration-coordination`.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and [CI for that SHA](docs/RESTORATION-AGENTS.md#ci-observation-by-the-integrator).
Resolve failures before publishing again.

## Documentation rules

Keep commands in the workflow, ABI details next to code, current measurements
in the [README](README.md#restoration) and durable unresolved evidence in
[attempts](docs/C-RESTORATION-ATTEMPTS.md). Remove resolved blockers. Keep logs
and session chronology in scratch.

## Source code references

At each checkpoint check [Deer-RE](https://github.com/fgsfds/Deer-RE) and
[Fate-RE](https://github.com/fgsfds/Fate-RE) read-only for reusable Build,
Watcom and audio code. Consult the [historical sources](docs/RECONSTRUCTION.md#historical-sources).
Preserve credits and licenses. Verify every candidate against Lot7P's own
instructions and fixups. See [guidance origins](docs/AGENT-GUIDANCE-ORIGIN.md).
