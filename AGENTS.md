# Fate-RE restoration

Work in English on `main` unless directed otherwise. Preserve `assembly`
and unrelated work. Setup or documentation never resumes a paused goal.

Load [matching-decomp@decomp-tools](docs/RESTORATION-WORKFLOW.md#matching-decomp)
on demand. Use `match-binary` for source, `verify-reconstruction` for checks.
Fix reusable gaps in the plugin with a game-agnostic test. Reinstall and retest separately.

## Final acceptance

Maximize readable, defined C in whole units. Document why retained assembly
is original or necessary. One failed probe is inconclusive. Aim for 80% source
work and 20% toolchain recovery.

Keep the exact build until [clean historical WMAKE/WLINK builds](docs/HISTORICAL-LINKING.md#default-build-acceptance)
reproduce the Fate demo with native relocations.
Require zero precompiled code and no Python from staging through linking.
Verify bytes, reachable entries, LE bindings and regressions independently.

## Working loop

- [Plan across Fate and Build](docs/RESTORATION-WORKFLOW.md#plan-a-batch).
  Start with `python tools/restore.py context <routine>` and
  [pinned wheels](docs/RESTORATION-WORKFLOW.md#discover-and-probe).
  Compare bundled 10.5 and mixed 10.5/10.0a when available.
- [Batch](docs/RESTORATION-WORKFLOW.md#check-several-changes-together)
  with `restore.py batch <units> --reuse-checks`. Freeze inputs, run
  `batch --finish` once and check freshness. For one exact check use
  `python tools/restore.py validate --build work/<batch>`.
- Check [ownership](docs/BINARY-DEPENDENCIES.md) and
  [inline evidence](docs/RECONSTRUCTION.md#inline-assembly-audit).
  Review Deer-RE changes read-only each batch. Verify reused work against
  Fate and preserve attribution and licenses.
- Use Python 3.12 and pinned tools. Keep private inputs and logs in ignored
  `work/`. Serialize this checkout's windowless DOSBox runs.
  Confirm exit before relaunch. Leave other processes alone. Skip gameplay smoke.
- Report standalone, inline, total and retained assembly plus precompiled
  code as shares of each build's CODE. WLINK coverage overlaps them.

## Coordination

The optional low-cost [fate-helper](.codex/agents/fate-helper.toml) handles read-only checks.
Verify findings. The integrator owns edits, acceptance, metrics and publication.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and [CI for that SHA](docs/RESTORATION-WORKFLOW.md#publication).
Resolve failures before publishing again.

## Documentation rules

Keep commands in the workflow, ABI contracts beside source and measurements
in the generated README sections. Retain only [unresolved evidence](docs/C-RESTORATION-ATTEMPTS.md)
that changes the next probe. Replace stale notes and keep session history private.
