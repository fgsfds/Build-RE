# EPB-RE restoration

Work in English on `main` unless directed otherwise. Preserve `assembly`
and unrelated work. Setup or documentation never resumes a paused goal.

Load [matching-decomp@decomp-tools](docs/RESTORATION-WORKFLOW.md#matching-decomp)
on demand. Use `match-binary` for source, `verify-reconstruction` for checks.
Fix reusable gaps in the plugin with a game-agnostic test. Reinstall and retest separately.

## Final acceptance

Maximize readable, defined C in whole units. Document why retained assembly
is original or necessary. One failed probe is inconclusive. Aim for 80% source
work and 20% toolchain recovery.

Keep the exact build until [clean historical WMAKE/WLINK builds](docs/reconstruction.md#conventional-build-migration)
reproduce both `GAME.EXE` releases with native relocations.
Require zero precompiled code and no Python from staging through linking.
Verify bytes, reachable entries, LE bindings and regressions independently.

## Working loop

- Read [epb-exact-restoration](.agents/skills/epb-exact-restoration/SKILL.md)
  once per restoration task. [Plan across game, engine and runtime](docs/RESTORATION-WORKFLOW.md#plan-a-batch).
  Run `python tools/restore.py context <source-or-unit> --details`.
  Use [Ghidra](docs/RESTORATION-WORKFLOW.md#ghidra-tools) for missing or misleading source.
- Probe whole sections at both placements. Preserve ABI contracts and
  [provenance](docs/reconstruction.md#binary-dependencies). Freeze inputs and run
  `python tools/restore.py validate --build work/restoration-build` once.
  Add `--full` for tooling and periodic regressions. Preserve pinned LE
  sites, classes, targets and order.
- [Refresh coverage](docs/RESTORATION-WORKFLOW.md#working-loop) when attribution
  changes. Use `epb-compiler-research` for new ABI hypotheses.
- Use Python 3.12 and pinned tools. Keep private inputs and logs in ignored
  `work/`. Serialize this checkout's windowless DOSBox Staging runs.
  Confirm exit before relaunch. Leave other processes alone. Skip gameplay smoke.
- Report standalone, inline, total and retained assembly plus precompiled
  code as shares of each build's CODE. WLINK coverage overlaps them.

## Coordination

The optional low-cost [epb-helper](.codex/agents/epb-helper.toml) handles read-only checks.
Verify findings. The integrator owns edits, acceptance, metrics and publication.
[Route research and review](docs/RESTORATION-AGENTS.md) with
`epb-restoration-coordination`.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and [CI for that SHA](docs/RESTORATION-AGENTS.md#ci-observation).
Resolve failures before publishing again.

## Documentation policy

Keep only facts that guide future work, prevent a repeated failure or
enable reproduction. Update [measurements](docs/C-RESTORATION-PROGRESS.md)
in place. Put methods in the workflow, ABI contracts near code and
chronology, plans, handoffs and environment issues in ignored scratch.
Link existing evidence. Prefer executable checks. Keep schemas factual.

Limit [attempts](docs/C-RESTORATION-ATTEMPTS.md) to 2–4 sentences per
verified blocker. Record the target, unusual flags, first reproducible
mismatch, next distinct probe and one evidence path if needed. Merge
equivalent findings. Remove resolved notes in the same change.

Apply this to skills, generated text, comments, docstrings and reviews.
Ask for actionable evidence and accept clean results. Edit existing sections,
usually within 100 words per finding. Preserve commands, ABI constraints,
provenance and licenses. Review links and trim duplicates. Shrink prose
unless a missing action warrants more. Include rationale, validation and
remaining limits in commit messages.

## Historical source references

Use [source references](docs/BUILD-SOURCE-REFERENCES.md) for Build Engine
algorithms, types and compiler idioms. Check relevant changes in related projects
such as Deer-RE, Fate-RE, Blood-RE and Redneck-Rampage-RE for reusable work.
Preserve attribution and licenses, then prove both EPB placements independently.
