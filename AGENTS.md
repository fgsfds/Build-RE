# Deer-RE restoration

- Work in English on `main`. Keep `assembly` as the original reconstruction.
  Preserve existing work. Use the installed matching-decomp plugin on demand, starting
  with `match-binary` and `verify-reconstruction`.
- Use Python 3.12 and the pinned inputs. Start with
  `python tools/restore.py context <routine>`. Keep probes, reference images,
  disassembly and complete logs in ignored `work/`.
- Follow the [restoration workflow](docs/RESTORATION-WORKFLOW.md).
  Serialize this checkout's windowless DOSBox Staging launches. Confirm exit
  before the next launch. Leave other projects' processes alone. Skip gameplay smoke.
- [Plan a batch](docs/RESTORATION-WORKFLOW.md#plan-a-batch) across Deer and
  Build. Prefer whole units and plausible source over instruction patches.
  Use focused `restore.py batch <units> --reuse-checks` while iterating.
  Combine gains into a checkpoint, typically 500–1,000 compiler bytes, a
  coherent module or linker milestone, or 60–90 minutes of productive work.
  Stop earlier for risk, owner direction or a quota boundary.
- Freeze inputs and run `python tools/restore.py batch --finish` once with
  fresh checks. For a single exact check use `python tools/restore.py validate`.
  Require exact bytes, reachable entries and LE fixup sites, classes and
  targets. Report [inline assembly](docs/EXACT-BUILD.md#assembly-attribution)
  separately. Refresh the README from accepted measurements.
- Follow the [binary dependency policy](docs/EXACT-BUILD.md#binary-dependencies).
  Preserve supported original hand assembly, source credits and licenses.
  Give no C credit to extracts, pinned objects, guards or unverified spans.
- Spend roughly 80% of effort on source recovery and 20% on compiler and
  [conventional build work](docs/RESTORATION-WORKFLOW.md#historical-linking).
  [ENGINE and CACHE1D](docs/BUILD110.md) compile in full under Watcom
  11.0. For the [full source checkpoint](docs/CONVENTIONAL.md) include
  `--watcom110`, `--apogee` and `--mact`. Prioritize guarded Deer code. Treat
  the bundled and 11.0c variants separately.
  Keep the bundled build self-contained.
  Keep symbolic OMF fixups and the exact build as default. Independent WLINK
  trials must not read the reference or the placement inventories.
- Group transferable matching-decomp fixes separately from project changes.
  For authorized commits use `fgsfds <4870330+fgsfds@users.noreply.github.com>`
  and sign with `141D19E46490A9B1`. After an authorized push, follow the
  [exact commit's CI](docs/RESTORATION-AGENTS.md#ci-observation) alongside
  independent work. Resolve failures before publishing again.

## Documentation rules

Keep reproducible commands in the workflow, durable unresolved evidence in
[attempts](docs/C-REWRITE-ATTEMPTS.md) and current measurements in the
[README](README.md#restoration). Keep ABI details next to the code. Update
or remove stale advice when a blocker is resolved.

## Source code references

At each batch check the latest [Fate-RE](https://github.com/fgsfds/Fate-RE)
changes for reusable sources, ABI findings and compiler contexts. Use the
available local checkout read-only. Preserve provenance and independently
verify each candidate against Deer.

Consult the [pinned Rides Again and Build sources](docs/EXACT-BUILD.md#input-provenance)
for algorithms, types and compiler idioms. Check each proposed match against
Deer's own image and relocations. Other reference projects include
[vanilla Duke3D](https://github.com/fabiensanglard/vanilla_duke3D),
[Duke Nukem 3D](https://github.com/videogamepreservation/dukenukem3d),
[the released sources](https://github.com/commercial-game-sources/duke_nukem_3d)
and [Blood-RE](https://github.com/NBlood/Blood-RE).
