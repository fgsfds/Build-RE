# Lot7P-RE restoration

- Work in English on `main`. Keep `assembly` as the original reconstruction.
  Preserve existing work. Use the installed matching-decomp plugin on demand,
  starting with `match-binary` and `verify-reconstruction`.
- Use Python 3.12 and the pinned tools. Start with
  `python tools/restore.py context <routine>`. Keep originals, probes, disassembly,
  compiler outputs and logs in ignored `work/` or outside the checkout.
- Follow the [restoration workflow](docs/RESTORATION-WORKFLOW.md). Serialize
  this checkout's windowless DOSBox Staging launches. Wait for exit before the
  next launch. Leave other projects' processes alone. Skip gameplay smoke.
- [Plan a batch](docs/RESTORATION-WORKFLOW.md#plan-a-batch) across the game,
  Build and libraries. Try whole units and readable, defined C first. Use
  `restore.py batch <units> --reuse-checks` while iterating. Group gains into
  a checkpoint, typically 500–1,000 compiler bytes, a coherent module or a
  linker milestone, or 60–90 productive minutes. Stop earlier for risk, user
  direction or a quota boundary.
- Freeze inputs and run `python tools/restore.py batch --finish` once with
  fresh checks. For one exact check use `python tools/restore.py validate`.
  Require full bytes, reachable entries and LE sites, classes, targets and
  record widths in every affected edition. Preserve the isolated source-only
  build of all four games and the shared launcher.
- Refresh the README from [verified measurements](docs/RESTORATION-WORKFLOW.md#measured-coverage).
  Report remaining assembly including inline code and the launcher. Preserve
  supported original hand assembly. No C credit for precompiled objects,
  extracts, unverified spans, handwritten instructions or data.
- Spend roughly 80% of effort on source recovery and 20% on compiler and
  [conventional build work](docs/RESTORATION-WORKFLOW.md#historical-linking).
  Keep strict symbolic OMF fixups and the exact build as default. Never patch
  compiler output to match. Keep WLINK trials independent of the originals
  and placement inventories.
- Group transferable matching-decomp fixes separately. For authorized commits
  use `fgsfds <4870330+fgsfds@users.noreply.github.com>` and sign with
  `141D19E46490A9B1`. After an authorized push verify the remote and follow
  [the exact commit's CI](docs/RESTORATION-AGENTS.md#ci-observation-by-the-integrator)
  alongside independent work. Resolve failures before publishing again.

## Documentation rules

Keep commands in the workflow, ABI details next to code, current measurements
in the [README](README.md#restoration) and durable unresolved evidence in
[attempts](docs/C-RESTORATION-ATTEMPTS.md). Remove resolved blockers. Keep logs
and session chronology in scratch. Use [routing](docs/RESTORATION-AGENTS.md)
only for independent research or review.

## Source code references

At each checkpoint check [Deer-RE](https://github.com/fgsfds/Deer-RE) and
[Fate-RE](https://github.com/fgsfds/Fate-RE) read-only for reusable Build,
Watcom and audio code. Consult the [historical sources](docs/RECONSTRUCTION.md#historical-sources).
Preserve credits and licenses. Verify every candidate against Lot7P's own
instructions and fixups. See [guidance origins](docs/AGENT-GUIDANCE-ORIGIN.md).
