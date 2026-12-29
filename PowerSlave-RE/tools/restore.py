"""Look up C registrations and probe each selected unit in its verified releases."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

import c_restoration as cr

ROOT = cr.ROOT


class ContextIndex:
    def __init__(self):
        self.manifest = cr.load_manifest()
        self.spans = json.loads((cr.INPUTS / "source-spans.json").read_bytes())
        self.aliases = {}
        self.publics = None
        for unit in self.manifest["units"]:
            names = {unit["name"], unit["source"], "src/c/" + unit["source"]}
            for release in cr.unit_releases(unit):
                names.add(cr.resolve_span_name(unit, release))
            for name in names:
                self.aliases.setdefault(name, []).append(unit)

    def _public_index(self):
        """Include whole-module publics without decoding debug data on path lookups."""
        by_name = {}
        for release, *_ in cr.TARGETS:
            debug = cr.restored_debug(release)
            for unit in self.manifest["units"]:
                if release not in cr.unit_releases(unit):
                    continue
                names = cr.resolve_functions_for_release(unit, release)
                if names is None:
                    span = cr.code_span(unit, release, self.spans[release])
                    names = (name for _, name in cr.code_entries(debug, span["offset"], span["size"]))
                for name in names:
                    by_name.setdefault(name, {})[unit["name"]] = unit
        return by_name

    def resolve(self, key):
        matches = self.aliases.get(key)
        if matches is None:
            if self.publics is None:
                self.publics = self._public_index()
            matches = list(self.publics.get(key, {}).values())
        if len(matches) != 1:
            raise ValueError(f"Expected one registered C unit for {key!r}, got {len(matches)}")
        return matches[0]

    def context(self, key):
        unit = self.resolve(key)
        targets = {}
        for release in cr.unit_releases(unit):
            try:
                span = cr.code_span(unit, release, self.spans[release])
            except StopIteration as exc:
                raise ValueError(f"Missing span for {unit['name']} in {release}") from exc
            targets[release] = dict(span=span, functions=cr.resolve_functions_for_release(unit, release))
        return dict(source="src/c/" + unit["source"], unit=unit,
                    objects=cr.compile_targets_for_unit(unit), targets=targets)


def brief_context(row):
    parts = [row["source"], row["unit"]["flags"]]
    for release, target in row["targets"].items():
        span, functions = target["span"], target["functions"]
        tag, macro = cr.RELEASE_DEFINES[release]
        selection = "whole" if functions is None else f"{len(functions)} functions"
        flags = f" /d{macro}" if row["unit"].get("per_release") else ""
        compiler, extra = cr.compiler_profile(row["unit"], release)
        if extra:
            flags = f" {compiler} {extra}{flags}"
        parts.append(f"{tag}{flags} {span['source']} offset={span['offset']:#x} "
                     f"span={span['size']} {selection}")
    return " | ".join(parts)


def display_context(args, index):
    lookup = index.context
    if args.rekit:
        from runpy import run_path
        api = args.rekit.resolve(strict=True).with_name("attempt_reports.py")
        if args.rekit.name != "rekit.py" or not api.is_file():
            raise ValueError("Use trusted matching-decomp 2.5.248 or newer scripts/rekit.py")
        report = run_path(str(api))["print_context"]
        raise SystemExit(report(args.units, lookup, brief_context, ROOT / "work/contexts"))
    rows = {key: lookup(key) for key in dict.fromkeys(args.units)}
    print(json.dumps(rows[args.units[0]] if len(args.units) == 1 else rows, indent=2))


def probe(args, index):
    if args.jobs < 1:
        raise ValueError("Expected at least one assembler worker")
    if args.build.resolve() == (ROOT / "work/c-build").resolve():
        raise ValueError("Use a separate probe directory under work/")
    selected = {}
    for key in args.units:
        unit = index.resolve(key)
        selected[unit["name"]] = unit
    units = list(selected.values())
    if not units:
        raise ValueError("Select at least one C unit")
    nasm = cr.select_nasm()
    objects = cr.compile_units(units, args.build, args.watcom, args.dosbox, index.manifest)
    with tempfile.TemporaryDirectory(dir=args.build, prefix="references-") as tmp:
        for release, *_ in cr.TARGETS:
            for unit, obj, _, ranges in cr.linked_units(
                    units, objects, release, index.spans[release], nasm, Path(tmp), args.jobs):
                print(f"{release} {unit['name']} {obj.name} checked ranges={len(ranges)}")
    print("Focused checks only. Run the complete C verifier and all release gates before acceptance.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    context = commands.add_parser("context")
    context.add_argument("units", nargs="+")
    context.add_argument("--rekit", type=Path, help="Use trusted matching-decomp rekit.py for a brief view and full local JSON")
    check = commands.add_parser("probe")
    check.add_argument("units", nargs="+")
    check.add_argument("--build", type=Path, default=ROOT / "work/c-probes")
    check.add_argument("--watcom", type=Path, default=cr.DEFAULT_WATCOM)
    check.add_argument("--dosbox", type=Path, default=cr.DEFAULT_DOSBOX)
    check.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    try:
        index = ContextIndex()
        if args.command == "context":
            display_context(args, index)
        else:
            probe(args, index)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
