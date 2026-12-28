"""Plan, qualify and publish measurements for an exact Lot7P source build."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import build_c
from build_game import MANIFEST, ROOT
from le import parse
from qualify_c import qualify
from restoration_coverage import measure, readme_text
from verify import TARGETS


WORK = ROOT / "work"
TOOLS = ("wcc386", "wcc386_901", "wcc386_95b", "dosbox")
NASM_SHA256 = "04ec2385879f7e1c45dbe76c4020970555de48eeb97c23f59620ede061328f51"
PRODUCTION = ("build_game.py", "game_build_manifest.json", "build_game_prefix.py",
              "build_dos_stub.py", "build_le_loader.py", "build_c.py", "omf_leaf.py")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def source_index(manifest):
    sources = {row["source"] for row in manifest["assemblies"]}
    aliases = {}
    for source in sources:
        aliases.setdefault(Path(source).stem, set()).add(source)
    for source, entry in build_c.REPLACEMENTS.items():
        for name in (Path(entry["source"]).stem, entry["symbol"]):
            aliases.setdefault(name, set()).add(source)
    return sources, aliases


def matches(unit, manifest, index=None):
    sources, aliases = index or source_index(manifest)
    # One C translation unit can supply distinct campaign and prologue spans.
    # Honor an explicit manifest path before searching shared C aliases.
    path = Path(unit).as_posix()
    if path in sources:
        return path
    found = aliases.get(Path(unit).stem, set())
    if len(found) != 1:
        raise ValueError(f"Expected one source for {unit!r}, got {sorted(found)}")
    return next(iter(found))


def context_lookup():
    manifest = load(MANIFEST)
    index = source_index(manifest)
    placements = {}
    for image in manifest["images"]:
        for piece in image["pieces"]:
            entry = manifest["assemblies"][piece["assembly"]]
            placements.setdefault(entry["source"], []).append(dict(
                version=image["version"], program=image["program"], file_offset=piece["offset"],
                source_offset=piece["start"], size=piece["size"], defines=entry["defines"]))

    def lookup(unit):
        source = matches(unit, manifest, index)
        return dict(assembly=source, replacement=build_c.REPLACEMENTS.get(source),
                    placements=placements.get(source, []))

    return lookup


def context(unit):
    return context_lookup()(unit)


def brief_context(row):
    parts = [row["assembly"]]
    entry = row["replacement"]
    if entry:
        parts.append(f"{entry['source']} {entry['symbol']} {entry.get('profile', 'default')}")
    for item in row["placements"]:
        parts.append(f"{item['version']}/{item['program']} file={item['file_offset']:#x} "
                     f"source={item['source_offset']:#x} bytes={item['size']}")
    return " | ".join(parts)


def configuration(path):
    config = load(path)
    keys = ("references", "nasm", *TOOLS)
    if "native" in config:
        keys += ("native",)
    return {k: (ROOT / config[k]).resolve(strict=True) for k in keys}


def doctor(config, rekit=None):
    if sha(config["nasm"].read_bytes()) != NASM_SHA256:
        raise ValueError("Expected the pinned NASM 3.02")
    if sha(config["dosbox"].read_bytes()) != build_c.TOOL_HASHES["dosbox.exe"]:
        raise ValueError("Unqualified DOSBox Staging")
    profiles = {}
    for entry in build_c.REPLACEMENTS.values():
        profile = entry.get("profile", "watcom-10.5")
        if profile not in profiles:
            _, flags, hashes = build_c.compiler_profile(
                profile, config["wcc386"], config["wcc386_95b"], config["wcc386_901"])
            profiles[profile] = (list(flags), dict(hashes, **{"dosbox.exe": build_c.TOOL_HASHES["dosbox.exe"]}))
    for (edition, name), digest in TARGETS.items():
        path = config["references"] / edition / name
        blob = path.read_bytes()
        if sha(blob) != digest:
            raise ValueError(f"Unpinned reference {path}")
        if rekit and name.endswith(".DAT"):
            layout, pages, start = parse(blob)
            report = json.loads(subprocess.check_output([sys.executable, str(rekit), "le-summary", str(path)]))
            sites = [4096 * i + site for i, page in enumerate(pages) for site, *_ in page]
            widths = Counter(str(width) for page in pages for *_, width in page)
            expected = dict(sha256=digest, pages=len(pages), objects=2, records=len(sites),
                            unique_sites=len(set(sites)), target_widths=dict(widths), issues=[])
            if (any(report[k] != value for k, value in expected.items()) or
                    report["layout"]["data_pages_offset"] != start or
                    report["layout"]["resident_module"] != layout.module_name.decode("ascii")):
                raise ValueError(f"matching-decomp LE disagreement for {path}")
            print(f"{edition}/{name}   {len(sites)} records   {len(set(sites))} sites")
    return profiles


def snapshot():
    return {path.relative_to(ROOT).as_posix(): sha(path.read_bytes())
            for name in ("src", "tools", "tests") for path in sorted((ROOT / name).rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"}


def focused_signature(source, inputs):
    """An iteration may reuse checks only for unchanged compiler and verifier inputs."""
    entry = build_c.REPLACEMENTS[source]
    names = {entry["source"], *entry.get("headers", [])}
    used = {k: v for k, v in inputs.items() if not k.startswith("src/c/") or k in names}
    return sha(json.dumps([source, entry, used], sort_keys=True).encode())


def focused(config, units, build, inputs, reuse):
    manifest = load(MANIFEST)
    index = source_index(manifest)
    sources = list(dict.fromkeys(matches(unit, manifest, index) for unit in units))
    cache = WORK / "restore" / "checks"
    signatures, selected = {}, {}
    for source in sources:
        if source not in build_c.REPLACEMENTS:
            raise ValueError(f"No registered replacement for {source}. Use probe_c.py for candidates.")
        key = focused_signature(source, inputs)
        signatures[source] = key
        receipt = cache / (key + ".json")
        if reuse and receipt.is_file() and load(receipt) == dict(source=source, signature=key):
            print(f"Reusing focused check for {source}")
        else:
            selected[source] = build_c.REPLACEMENTS[source]
    if selected:
        compiled = build_c.compile_replacements(**{k: config[k] for k in TOOLS}, work=build, entries=selected)
        rows = qualify(config["references"], compiled)
        check_placements(manifest, compiled, rows)
        save(build / "qualification.json", rows)
        if inputs != snapshot():
            raise ValueError("Inputs changed during qualification")
        cache.mkdir(parents=True, exist_ok=True)
        for source in selected:
            key = signatures[source]
            save(cache / (key + ".json"), dict(source=source, signature=key))
        print(f"Qualified {len(selected)} units at {len(rows)} placements")
    print("Focused check only. Full acceptance and README update require batch --finish.")


def check_placements(manifest, compiled, rows):
    expected = set()
    for image in manifest["images"]:
        for piece in image["pieces"]:
            src = manifest["assemblies"][piece["assembly"]]["source"]
            if src in compiled and piece["size"]:
                expected.add((src, image["version"], image["program"], piece["offset"], piece["size"]))
    actual = {(r["source"], r["version"], r["program"], r["file_offset"], r["size"]) for r in rows}
    if actual != expected or len(actual) != len(rows):
        raise ValueError(f"Incomplete qualification {sorted(actual ^ expected)[:3]}")


def retained_objects(audit, profiles):
    """Reopen only this isolated build's verified objects for independent qualification."""
    compiled = {}
    for i, (source, entry) in enumerate(build_c.REPLACEMENTS.items()):
        job = audit / f"c{i:03}"
        build_c.require_compile_success(job)
        evidence = load(job / "EVIDENCE.JSON")
        profile = entry.get("profile", "watcom-10.5")
        flags, tools = profiles[profile]
        code = (ROOT / entry["source"]).read_bytes()
        obj = (job / "LEAF.OBJ").read_bytes()
        headers = build_c.header_inputs(entry)
        build_c.validate_inline_assembly(entry, code, [data for _, _, data in headers])
        if any((job / name).read_bytes() != data for name, _, data in headers):
            raise ValueError(f"Changed staged header for {source}")
        expected = dict(entry, assembly=source, profile=profile, flags=flags, tools=tools,
                        source_sha256=sha(code), object_sha256=sha(obj),
                        header_sha256=[dict(source=path, name=name, sha256=sha(data))
                                       for name, path, data in headers])
        if (job / "LEAF.C").read_bytes() != code or any(evidence[k] != v for k, v in expected.items()):
            raise ValueError(f"Compiler evidence mismatch for {source}")
        compiled[source] = build_c.extract_compiled(obj, entry)
    return compiled


def logged(command, log, *, cwd, env=None):
    print(f"Running {log.name} ...", flush=True)
    with log.open("wb") as stream:
        result = subprocess.run([sys.executable, "-B", *command], cwd=cwd, env=env,
                                stdout=stream, stderr=subprocess.STDOUT)
    tail = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if result.returncode:
        raise ValueError(f"{log} failed\n" + "\n".join(tail[-20:]))
    print("\n".join(tail[-3:]), flush=True)


def isolated(config, build, profiles):
    isolated = build / "isolated"
    (isolated / "tools").mkdir(parents=True)
    shutil.copytree(ROOT / "src", isolated / "src")
    for name in PRODUCTION:
        shutil.copy2(ROOT / "tools" / name, isolated / "tools" / name)
    audit, images = build / "audit", build / "images"
    args = ["tools/build_game.py", str(images), "--audit", str(audit)]
    for name in ("nasm", *TOOLS):
        args.extend(["--" + name.replace("_", "-"), str(config[name])])
    # A standalone Python script needs its own adjacent build modules on sys.path.
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    logged(args, build / "source-build.log", cwd=isolated, env=env)
    compiled = retained_objects(audit, profiles)
    manifest = load(MANIFEST)
    if load(images / "C-ATTRIBUTION.JSON") != build_c.c_attribution(manifest, compiled):
        raise ValueError("Source-build attribution mismatch")
    rows = qualify(config["references"], compiled)
    check_placements(manifest, compiled, rows)
    save(build / "qualification.json", rows)
    native = {}
    if "native" in config:
        import build_native
        import verify_native
        directory = build / "native"
        build_native.link(directory, config)
        native = verify_native.verify(directory, compiled)
        save(directory / "linked.json", {
            s: dict(offset=span.offset, size=len(span.code), sha256=sha(span.code), operands=span.operands)
            for s, span in native.items()})
    result = measure(manifest, compiled, audit, images, native)
    save(build / "coverage.json", result)
    print(f"Qualified {len(compiled)} units at {len(rows)} placements")
    return result


def validate(config, build, inputs, profiles, finish):
    if finish:
        env = {k: v for k, v in os.environ.items() if not k.startswith("LOT7P_TEST_")}
        temp = build / "temp"
        temp.mkdir()
        env.update(LOT7P_TEST_NASM=str(config["nasm"]), TEMP=str(temp), TMP=str(temp))
        logged(["-m", "unittest", "discover", "-s", "tests"], build / "tests.log", cwd=ROOT, env=env)
    report = isolated(config, build, profiles)
    counts = report["totals"]
    if snapshot() != inputs or doctor(config) != profiles:
        raise ValueError("Inputs changed during acceptance")
    total, inline = counts["code"], counts["inline"]
    assembly = counts["asm"] + counts["hand"] + inline
    print(f"{counts['c']:,} C instruction bytes, {counts['c_data']:,} C data bytes")
    print(f"Remaining assembly {assembly:,}/{total:,} ({assembly / total:.6%}), "
          f"including {inline:,} inline ({inline / total:.6%})")
    print(f"WMAKE / WLINK {counts['wlink']:,} instruction bytes ({counts['wlink'] / total:.6%})")
    if finish:
        readme = ROOT / "README.md"
        before = readme.read_text(encoding="utf-8")
        after = readme_text(before, report)
        if after != before:
            readme.write_text(after, encoding="utf-8", newline="\n")
    save(build / "result.json", dict(finished=finish, inputs=sha((build / "inputs.json").read_bytes()),
                                     totals=counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    context_cmd = sub.add_parser("context")
    context_cmd.add_argument("units", nargs="+")
    context_cmd.add_argument("--rekit", type=Path, help="Use trusted matching-decomp rekit.py for a brief view and full local JSON")
    for command in ("doctor", "validate", "batch"):
        p = sub.add_parser(command)
        p.add_argument("--config", type=Path, default=WORK / "restore.json")
        if command == "doctor":
            p.add_argument("--rekit", type=Path, help="cross-check the four LE images using matching-decomp")
        else:
            p.add_argument("--build", type=Path)
        if command == "batch":
            p.add_argument("units", nargs="*")
            p.add_argument("--reuse-checks", action="store_true")
            p.add_argument("--finish", action="store_true")
    args = parser.parse_args()
    if args.command == "context":
        lookup = context_lookup()
        if args.rekit:
            from runpy import run_path
            api = args.rekit.resolve(strict=True).with_name("attempt_reports.py")
            if args.rekit.name != "rekit.py" or not api.is_file():
                raise ValueError("Use trusted matching-decomp 2.5.248 or newer scripts/rekit.py")
            report = run_path(str(api))["print_context"]
            raise SystemExit(report(args.units, lookup, brief_context, ROOT / "work/contexts"))
        rows = {key: lookup(key) for key in dict.fromkeys(args.units)}
        print(json.dumps(rows[args.units[0]] if len(args.units) == 1 else rows, indent=2))
        return
    if args.command == "batch":
        if args.finish and (args.units or args.reuse_checks):
            parser.error("--finish requires fresh checks of all registered units")
        if not args.finish and not args.units:
            parser.error("specify registered units or --finish")
    config = configuration(args.config)
    profiles = doctor(config, getattr(args, "rekit", None))
    if args.command == "doctor":
        print(f"Verified {len(profiles)} profiles, DOSBox, NASM and {len(TARGETS)} originals")
        return
    build = (args.build or WORK / "restore" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")).resolve()
    if not build.is_relative_to(WORK.resolve()):
        parser.error("keep evidence under work/")
    build.mkdir(parents=True, exist_ok=False)
    print(f"Evidence {build}", flush=True)
    inputs = snapshot()
    save(build / "inputs.json", inputs)
    if args.command == "batch" and not args.finish:
        focused(config, args.units, build, inputs, args.reuse_checks)
    else:
        validate(config, build, inputs, profiles, args.command == "batch")


if __name__ == "__main__":
    main()
