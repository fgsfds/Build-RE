# Deer-RE restoration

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
reproduce Deer 1.06 with native relocations.
Require zero precompiled code and no Python from staging through linking.
Verify bytes, reachable entries, LE bindings and regressions independently.

## Working loop

- [Plan across Deer and Build](docs/RESTORATION-WORKFLOW.md#plan-a-batch).
  Run `python tools/restore.py context <unit>`. Prioritize guarded Deer code.
  Distinguish [11.0 ENGINE and CACHE1D](docs/BUILD110.md), partial 11.0c
  replacements and the bundled build.
- [Batch](docs/RESTORATION-WORKFLOW.md#check-several-changes-together)
  with `restore.py batch <units> --reuse-checks`. Freeze inputs and run
  `batch --finish` once. The [full checkpoint](docs/CONVENTIONAL.md#run-a-full-checkpoint)
  needs `--watcom110`, `--apogee` and `--mact`. Use `validate` for one exact check.
- Check [providers](docs/EXACT-BUILD.md#binary-dependencies) and
  [assembly](docs/EXACT-BUILD.md#assembly-attribution). Guards, extracts and
  unverified spans earn no C credit.
- Use Python 3.12 and pinned tools. Keep private inputs and logs in ignored
  `work/`. Serialize this checkout's windowless DOSBox Staging runs.
  Confirm exit before relaunch. Leave other processes alone. Skip gameplay smoke.
- Report standalone, inline, total and retained assembly plus precompiled
  code as shares of each build's CODE. WLINK coverage overlaps them.

## Coordination

The optional low-cost [deer-helper](.codex/agents/deer-helper.toml) handles read-only checks.
Verify findings. The integrator owns edits, acceptance, metrics and publication.
[Route research and review](docs/RESTORATION-AGENTS.md) with
`deer-restoration-coordination`.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and [CI for that SHA](docs/RESTORATION-AGENTS.md#ci-observation).
Resolve failures before publishing again.

## Documentation rules

Keep reproducible commands in the workflow, durable unresolved evidence in
[attempts](docs/C-REWRITE-ATTEMPTS.md) and current measurements in the
[README](README.md#restoration). Keep ABI details next to the code. Update
or remove stale advice when a blocker is resolved.

## Source code references

At each batch check [Fate-RE](https://github.com/fgsfds/Fate-RE) changes
read-only. Verify sources and ABI against Deer. Preserve licenses and
attribution. Use [pinned Rides Again and Build sources](docs/EXACT-BUILD.md#input-provenance)
to identify algorithms, types and compiler idioms. Additional references include
[vanilla Duke3D](https://github.com/fabiensanglard/vanilla_duke3D),
[Duke Nukem 3D](https://github.com/videogamepreservation/dukenukem3d),
[the released sources](https://github.com/commercial-game-sources/duke_nukem_3d)
and [Blood-RE](https://github.com/NBlood/Blood-RE).
