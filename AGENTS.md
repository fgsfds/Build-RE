# Matching restoration

Work in English on `main` unless directed otherwise. Preserve assembly
branches and unrelated changes. Maintenance leaves paused goals paused.

Use matching-decomp@decomp-tools on demand. Use `match-binary` for source and `verify-reconstruction` for
checks. Load other skills only for the current question. Fix reusable
gaps in the plugin with game-agnostic tests. Reinstall and verify the
tested release when authorized.

## Working in Build-RE

Select a single game directory from [the index](README.md). Use its workflow guide for checks,
probes, CI triage and publication instructions.

[Deer](Deer-RE/docs/RESTORATION-WORKFLOW.md) · [EPB](EPB-RE/docs/RESTORATION-WORKFLOW.md) · [Fate](Fate-RE/docs/RESTORATION-WORKFLOW.md) · [Lot7P](Lot7P-RE/docs/RESTORATION-WORKFLOW.md) · [PowerSlave](PowerSlave-RE/docs/RESTORATION-WORKFLOW.md)

Run game commands from that directory. Use the root verify.py for a full
project check. Keep private tools, references and generated files local
to the game. Never assume other games are checked out. Treat namespaced
import branches as historical snapshots. Update the root progress table
with python progress.py after changing measured coverage. Check it in a
complete checkout before committing. Publish authorized changes to fgsfds/Build-RE only.

## Final acceptance

Maximize readable, defined C in whole units. Document original or necessary
assembly. One failed probe is inconclusive. Aim for 80% source work and
20% toolchain recovery.

Keep the exact build until clean historical WMAKE/WLINK builds reproduce
every target with native relocations, zero precompiled code and no Python
from staging through linking. Verify bytes, reachable entries, ordered
bindings and regressions independently.

## Working loop

- Follow project checks and plan a batch. Check sibling
  work read-only and preserve licenses and attribution.
- Batch context lookups and probes.
  Use short diagnostics first. Keep full evidence in ignored `work/`.
  Run small families together. Sample large ones only when an early
  match can end the search. Keep unvisited candidates explicit.
- Use Python 3.12 and pinned tools. Serialize windowless DOSBox runs per
  checkout. Confirm exit before relaunch, including on timeout or pause.
  Leave unrelated processes alone. Skip gameplay smoke.
- Use focused checks while editing. Freeze inputs for one complete gate
  per accepted batch. Report standalone, inline, total and retained assembly
  and precompiled code separately as shares of CODE. WLINK coverage overlaps.

## Coordination

Use scripts for CI status, links, counts, hashes, matches and fixups.
For ambiguous failures, use the global ci_reader
when delegation is authorized. Verify its findings. The integrator owns
edits, compilers, acceptance, metrics and publication.

Sign authorized commits as `fgsfds <4870330+fgsfds@users.noreply.github.com>`
with `141D19E46490A9B1`. Verify signatures. After authorized pushes check
the remote tip and CI for that SHA.
Resolve failures before publishing again.

## Documentation rules

Keep commands in the workflow, ABI evidence near source and measurements
in existing reports. Keep one brief unresolved note per blocker only
when it changes the next experiment. Remove stale advice. Keep session
history private.
