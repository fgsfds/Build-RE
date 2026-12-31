"""Deer-RE restoration entry point. Focused checks never qualify a release."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import animlib_layout
import code_attribution
import conventional
import engine11
import engine110
import link_enginera as engine
from rdh import Image, ROOT, TARGET
from restoration_coverage import update
import verify_control as control
from verify_ci_build import build_verified, verify_inputs


WORK = ROOT / "work"
TOOLS = ROOT / "tools"
STAGING = WORK / "dosbox-staging/dosbox.exe"
ORIGINAL = WORK / "reference.exe"
REGISTERED = {name: (address, size, sites) for name, address, size, sites in control.CODE}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def scratch(path):
    path = path.resolve()
    if WORK.resolve() not in path.parents:
        raise ValueError("Choose a build directory under work/")
    return path


def inputs():
    """Include discovery of added sources, verifier changes and every pinned input."""
    paths = set(TOOLS.glob("*.py")) | {TOOLS / "inputs.sha256"}
    paths.update((TOOLS / "data").glob("*.json"))
    paths.update(p for p in (ROOT / "src").rglob("*") if p.is_file())
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def flags(name):
    if name in control.ALIGNMENTS:
        return []
    if name == "mc_handlers":
        return list(control.memcheck_layout.ASM_FLAGS)
    return control.compiler_flags(name)


def registered(name):
    name = Path(name).stem.casefold()
    matches = [k for k in REGISTERED if k.casefold() == name]
    if not matches and name.endswith("_"):
        matches = [k for k in REGISTERED if k.casefold() == name[:-1]]
    if len(matches) != 1:
        raise ValueError(f"Unknown unit {name}. For unregistered symbols use MODULE:public_")
    return matches[0]


@dataclass(frozen=True)
class Public:
    module: str
    name: str
    address: int
    size: int

    @property
    def selector(self):
        return self.module + ":" + self.name


def publics(only=None):
    """Report search bounds, including any private code before the next public."""
    for module in engine.MODULES:
        if only is not None and module.name != only:
            continue
        _, _, names, _ = engine.read_module(control.INPUTS / "rides-again/enginera", module)
        stops = sorted({offset for offset, _ in names} | {module.size})
        ends = dict(zip(stops, stops[1:]))
        for offset, name in sorted(names):
            if offset < module.size:
                yield Public(module.name, name, module.base + offset, ends[offset] - offset)


def find_public(selector, modules=None):
    module, name = selector.split(":", 1)
    module = module.upper()
    if modules is None:
        modules = {}
    if module not in modules:
        modules[module] = list(publics(module))
    matches = [p for p in modules[module] if p.name.casefold() == name.casefold()]
    if len(matches) != 1:
        raise ValueError(f"Expected one pinned public for {selector}")
    return matches[0]


def overlap(public):
    return [name for name, (a, n, _) in REGISTERED.items()
            if a < public.address + public.size and public.address < a + n]


def ref_fields(image, address, size):
    end = address + size
    fields = {}
    for site, value in image.fixups.items():
        if site < end and address < site + 4:
            if not address <= site <= end - 4:
                raise ValueError(f"Range splits LE field at {site:#x}")
            fields[site] = (value.kind, value.flags, value.target_object, value.target_offset)
    return fields


def attempt_notes():
    notes = ROOT / "docs/C-REWRITE-ATTEMPTS.md"
    return notes.read_text(encoding="utf-8").casefold().splitlines()


def context(selector, image, *, modules=None, notes=None):
    if ":" in selector:
        pub = find_public(selector, modules)
        name, address, size = pub.name.rstrip("_"), pub.address, pub.size
        fields = ref_fields(image, address, size)
        result = {"public": pub.selector, "overlapping_units": overlap(pub),
                  "search_extent_only": True}
    else:
        name = registered(selector)
        address, size, sites = REGISTERED[name]
        fields = ref_fields(image, address, size)
        if fields != sites:
            raise ValueError(f"LE declarations differ for {name}")
        source = ROOT / "src" / (name + ".c")
        if name in control.ALIGNMENTS:
            source = ROOT / "tools/verify_control.py"
        elif not source.exists():
            source = source.with_suffix(".asm")
        result = {"source": source.relative_to(ROOT).as_posix(),
                  "includes": control.C_COMPILE_INCLUDE_FILES.get(name, ()),
                  "bindings": (control.memcheck_layout.ASM_IMPORTS if name == "mc_handlers"
                               else control.C_SYMBOL_BINDINGS.get(name, {})),
                  "guards": (len(control.C_CODE_PATCHES.get(name, ()))
                             + len(control.C_ASM_GUARDS.get(name, ()))),
                  "frame_slot_instructions": sum(
                      count for _, _, count in control.C_FRAME_SLOT_PATCHES.get(name, ()))}
        if name in control.ALIGNMENTS:
            align = control.ALIGNMENTS[name]
            result.update(alignment=align.boundary, fill="Watcom NOP" if align.compiler else "zero")
    if notes is None:
        notes = attempt_notes()
    attempts = [i for i, line in enumerate(notes, 1) if name.casefold() in line or hex(address) in line]
    result.update(unit=name, address=hex(address), bytes=size,
                  file_offset=hex(image.file_offset(address)), flags=flags(name),
                  le_count=len(fields), le_fields={hex(k): v for k, v in fields.items()},
                  attempt_lines=attempts)
    return result


def brief_context(row):
    if row.get("search_extent_only"):
        owner = f"search extent only, overlaps={len(row['overlapping_units'])}"
    else:
        owner = (f"{row['source']} guards={row['guards']} "
                 f"frame changes={row['frame_slot_instructions']}")
    return (f"{owner} | {row['address']} bytes={row['bytes']} file={row['file_offset']} "
            f"LE={row['le_count']} | {' '.join(row['flags'])} | notes={row['attempt_lines'][:6]}")


def display_context(args):
    image = Image(args.reference.read_bytes())
    notes, modules = attempt_notes(), {}

    def lookup(key):
        return context(key, image, modules=modules, notes=notes)

    if args.rekit:
        from runpy import run_path
        api = args.rekit.resolve(strict=True).with_name("attempt_reports.py")
        if args.rekit.name != "rekit.py" or not api.is_file():
            raise ValueError("Use trusted matching-decomp 2.5.248 or newer scripts/rekit.py")
        report = run_path(str(api))["print_context"]
        raise SystemExit(report(args.units, lookup, brief_context, ROOT / "work/contexts"))
    rows = {key: lookup(key) for key in dict.fromkeys(args.units)}
    print(json.dumps(rows[args.units[0]] if len(args.units) == 1 else rows, indent=2))


def plan(reference, limit, *, bundled=False):
    data = code_attribution.report(reference)
    if not bundled:
        data = engine110.coverage(data, engine110.read_ledger())
    rows = []
    for row in data["c_spans"]:
        guarded = row["patch_bytes_upper_bound"]
        uncertain = row["inline_containing_bytes_unattributed"]
        if guarded or uncertain:
            rows.append((guarded + uncertain, row["span"], guarded, uncertain))
    print("Registered C     guarded   unclassified")
    for _, name, guards, mixed in sorted(rows, reverse=True)[:limit]:
        print(f"{name:28} {guards:6} {mixed:6}")
    if not bundled:
        return
    # Do not suggest original hand assembly from A.OBJ as a mechanical C conversion.
    candidates = [p for p in publics("ENGINE") if not overlap(p)]
    print("Unclaimed ENGINE public ranges (check private entries and data before use)")
    for p in sorted(candidates, key=lambda p: (p.size, p.address))[:limit]:
        print(f"{p.selector:36} {p.address:#08x} {p.size:6} B")


def rekit_image(rekit, path, image):
    conventional.check_le(rekit, path, image)


def check_runner(path):
    verify_inputs()
    if not path.is_file():
        raise ValueError(f"Missing DOSBox runner {path}. See docs/EXACT-BUILD.md")
    return digest(path)


def fingerprint(name, runner):
    """Reuse raw CODE only. Symbol and patch checks always run on the current metadata."""
    paths = [ROOT / "src" / (name + ".c"), control.DEFAULT_C_COMPILER, control.DEFAULT_C_RUNNER,
             Path(control.__file__), Path(__file__)]
    includes = control.C_COMPILE_INCLUDE_FILES.get(name, ())
    if name in control.PREMAP_UNITS[:-1]:
        # A focused batch can reuse the wait loop's full level setup object.
        paths.append(ROOT / "src" / "wait_for_everybody.c")
        includes = tuple(dict.fromkeys((*includes, *control.PREMAP_INCLUDES)))
    paths += [ROOT / "src" / src for src, _ in includes]
    return sha256(json.dumps([name, flags(name), includes, runner,
                              [digest(path) for path in paths]]).encode()).hexdigest()


def compile_units(names, args, runner):
    cache = args.build / "objects"
    cache.mkdir(parents=True, exist_ok=True)
    pending, blobs, keys = [], {}, {}
    for name in names:
        source = ROOT / "src" / (name + ".c")
        if not source.exists() or source.with_suffix(".asm").exists():
            raise ValueError(f"Expected one registered C source for {name}")
        keys[name] = fingerprint(name, runner)
        path, meta = cache / (name + ".obj"), cache / (name + ".json")
        if (args.reuse_checks and meta.is_file() and path.is_file()
                and read(meta) == {"inputs": keys[name], "object": digest(path)}):
            blobs[name] = path.read_bytes()
        else:
            pending.append(source)
    new = control.compile_c_objects(pending, control.DEFAULT_C_COMPILER,
                                    control.DEFAULT_C_RUNNER, args.dosbox)
    for name, blob in new.items():
        if fingerprint(name, runner) != keys[name]:
            raise ValueError(f"Changed compiler inputs for {name}")
        (cache / (name + ".obj")).write_bytes(blob)
        save(cache / (name + ".json"), {"inputs": keys[name], "object": sha256(blob).hexdigest()})
    compiled = len({id(blob) for blob in new.values()})
    print(f"Compiled {compiled} objects for {len(new)} entries, reused {len(blobs)} cached entries")
    return {**blobs, **new}


def focused(args):
    runner = check_runner(args.dosbox)
    image = Image(args.reference.read_bytes())
    state = args.build / "units.json"
    previous = read(state) if state.exists() else []
    names = list(dict.fromkeys(registered(n) for n in [*previous, *args.units]))
    # Compile shared data with its consumers. Only CODE belongs in the saved unit list.
    shared = []
    if set(names).intersection(control.CONFIG_TEXT_UNITS):
        shared.append("config_text")
    if set(names).intersection(("action_lookup", "action_name", "setup_game_buttons")):
        shared.extend(("action_names", "default_bindings"))
    if any(name.startswith("mc_tree_") or name == "mc_make_tree_filename" for name in names):
        shared.extend(("mc_tree_messages", "mc_tree_formats", "mc_tree_defaults"))
    for unit in ("mc_state", "mc_message_state", *control.MC_TEXT_TABLES, "menu_defaults",
                 "menu_state", "weapon_defaults", "fog_defaults", "text_screen", "dpmi_state",
                 "level_entry_text", "level_state", "mc_unknown_error", "mc_line_text",
                 "mc_heap_text", "mc_log_text", "mc_exception_text", "mc_options_text", "mc_version_text"):
        address, size, _ = control.GAME_STATE_LAYOUTS[unit]
        if any(obj == 3 and address <= control.OBJECTS[2].base + offset < address + size
               for name in names for obj, offset in control.C_SYMBOL_BINDINGS.get(name, {}).values()):
            shared.append(unit)
    for unit, layout in control.BSS_UNITS.items():
        if (unit.startswith("mc_") or unit in ("game_bss", "level_bss")) and any(
                layout.keys() & control.C_SYMBOL_BINDINGS.get(name, {}).keys() for name in names):
            shared.append(unit)
    for unit, key in (("mc_guard_pattern", "_mc_guard_pattern"), ("mc_environment", "_mc_environment"),
                      ("mc_log_default", "_mc_log_filename")):
        if any(key in control.C_SYMBOL_BINDINGS.get(name, {}) for name in names):
            shared.append(unit)
    if "mc_error_name" in names:
        shared.append("mc_error_names")
    if "handle_noop" in names:
        shared.append("mc_callbacks")
    if set(names).intersection(control.MMULTI_UNITS):
        shared.extend(control.MMULTI_STATE)
    raw = compile_units(names + shared, args, runner)
    for unit in shared:
        compiled = control.parse_c_object(unit, raw[unit])
        if unit == "config_text":
            engine.verify_span(image, *control.config_text_span(compiled))
        elif unit == "mc_guard_pattern":
            engine.verify_span(image, *control.guard_pattern_span(compiled))
        elif unit in control.BSS_UNITS:
            control.game_bss_size(compiled, unit)
        elif unit in control.GAME_STATE_LAYOUTS:
            engine.verify_span(image, *control.game_state_span(unit, compiled))
        else:
            for span in control.string_table_spans(unit, compiled):
                engine.verify_span(image, *span)
    totals = []
    checked_animation = set()
    for name in names:
        address, size, fields = REGISTERED[name]
        compiled = control.parse_c_object(name, raw[name])
        if name in control.ANIMLIB_UNITS and raw[name] not in checked_animation:
            checked_animation.add(raw[name])
            for span in animlib_layout.data_spans(compiled):
                engine.verify_span(image, *span)
        code = control.linked_c_payload(name, address, fields, compiled)
        if len(code) != size:
            raise ValueError(f"Wrong compiled length for {name}: {len(code)}, expected {size}")
        engine.verify_span(image, name, address, code, fields)
        totals.append((name, size, len(fields)))
    save(state, names)
    print(f"Focused only: {len(names)} units, {sum(r[1] for r in totals)} bytes, "
          f"{sum(r[2] for r in totals)} LE sites. Run batch --finish before publishing.")


def probe(args):
    check_runner(args.dosbox)
    image = Image(args.reference.read_bytes())
    if args.source.suffix.lower() != ".c" or WORK.resolve() not in args.source.resolve().parents:
        raise ValueError("Use a scratch C source under work/")
    if ":" in args.unit:
        pub = find_public(args.unit)
        name, address, size = pub.name.rstrip("_"), pub.address, pub.size
        bindings = read(TOOLS / "data/enginera-bindings.json")[pub.module]
        fields = ref_fields(image, address, size)
    else:
        name = registered(args.unit)
        address, size, fields = REGISTERED[name]
        bindings = control.C_SYMBOL_BINDINGS.get(name, {})
    stem = args.source.stem
    args.build.mkdir(parents=True, exist_ok=True)
    output = args.build / (stem + ".obj")
    if output.exists():
        raise ValueError("Use a fresh probe directory")
    raw = control.compile_c_objects([args.source], control.DEFAULT_C_COMPILER, control.DEFAULT_C_RUNNER,
                                    args.dosbox, aliases={stem: name})[stem]
    output.write_bytes(raw)
    code, fixes, externals, sections, symbols = control.parse_c_object(name, raw)
    info = {"unit": args.unit, "address": hex(address), "flags": flags(name),
            "reference": TARGET, "object": digest(output), "source": digest(args.source),
            "expected_bytes": size, "code_bytes": len(code), "omf_fields": len(fixes),
            "le_sites": len(fields), "publics": symbols}
    save(args.build / "probe.json", info)
    print(json.dumps(info))
    if ":" in args.unit and (1, 0, pub.name) not in symbols:
        raise ValueError("Candidate public is missing or moved")
    linked = control.link_c_span(name, address, code, fixes, externals, fields, bindings=bindings)
    start = image.file_offset(address)
    expected = image.blob[start:start + size]
    if linked != expected:
        first = next((i for i, (a, b) in enumerate(zip(linked, expected)) if a != b),
                     min(len(linked), size))
        raise ValueError(f"First difference at {address + first:#x}, CODE+{first:#x}")
    engine.verify_span(image, name, address, linked, fields)
    print("Exact raw probe with resolved bindings. Check integration separately.")


def doctor(args):
    runner = check_runner(args.dosbox)
    image = Image(args.reference.read_bytes())
    rekit_image(args.rekit, args.reference, image)
    print(f"Verified RDH 1.06, {len(REGISTERED)} registered spans, DOSBox SHA-256 {runner}")
    if args.build:
        receipt = read(args.build / "validation.json")
        artifact = args.build / "RDH.EXE"
        if (receipt["inputs"] != inputs() or receipt["runner"] != runner
                or receipt["target"] != TARGET or digest(artifact) != TARGET
                or receipt["coverage"] != digest(args.build / "coverage.json")):
            raise ValueError("Validation is stale or an artifact has changed")
        update(code_attribution.report(artifact))
        print("Current full build and coverage verified")


def finish(args):
    runner = check_runner(args.dosbox)
    snapshot = inputs()
    reference = Image(args.reference.read_bytes())
    rekit_image(args.rekit, args.reference, reference)
    args.build.mkdir(parents=True, exist_ok=True)
    receipt = args.build / "validation.json"
    receipt.unlink(missing_ok=True)
    print("Checking tooling and rebuilding all units from pinned inputs", flush=True)
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tools",
                    "-p", "test_*.py"], check=True, cwd=ROOT)
    units = ()
    build_objects = audio_objects = runtime_objects = mact_objects = game_objects = None
    if args.apogee:
        ledger = engine110.read_ledger()
        native = conventional.build(args.watcom110, args.apogee, reference, args.dosbox,
                                    args.rekit, mact=args.mact)
        build_objects, audio_objects = native.engine, native.audio
        runtime_objects, mact_objects = native.runtime, native.mact
        game_objects = native.game
    elif args.watcom110:
        build_objects, ledger = engine110.compile_sources(args.watcom110, args.dosbox)
        print("Compiled ENGINE and CACHE1D with Watcom 11.0", flush=True)
    elif args.watcom11:
        units = engine11.compile_units(args.watcom11, control.INPUTS / "rides-again/enginera")
        print(f"Verified {len(units)} Watcom 11.0c units and diagnostic objects", flush=True)
    blob = build_verified(args.dosbox, engine_units=units, build_objects=build_objects,
                          audio_objects=audio_objects, runtime_objects=runtime_objects,
                          mact_objects=mact_objects, game_objects=game_objects)
    if blob != reference.blob:
        raise ValueError("Whole image differs from the independent original")
    artifact = args.build / "RDH.EXE"
    artifact.write_bytes(blob)
    image = Image(artifact.read_bytes())
    if image.records != reference.records:
        raise ValueError("Ordered LE records differ from the independent original")
    data = code_attribution.report(artifact)
    if snapshot != inputs() or runner != check_runner(args.dosbox):
        raise ValueError("Build inputs changed during acceptance")
    update(data, write=True)
    coverage = args.build / "coverage.json"
    if build_objects:
        profile = engine110.coverage(data, ledger)
        data["watcom110"] = {k: v for k, v in profile.items() if k != "c_spans"}
        print(f'Watcom 11.0 build: {profile["compiler_bytes_lower_bound"]:,} compiler bytes, '
              f'{profile["verified_inline_bytes"]:,} inline bytes, '
              f'{profile["whole_assembly_percent_upper_bound"]:.3f}% assembly upper bound.')
        if audio_objects:
            profile = conventional.coverage(profile, native.audio_counts)
            data["apogee"] = {k: v for k, v in profile.items() if k != "c_spans"}
            if mact_objects:
                profile = conventional.coverage(profile, native.mact_counts, mact=True)
                data["mact"] = {k: v for k, v in profile.items() if k != "c_spans"}
            data["wlink"] = native.trial
            print(f'Full source profile: {profile["compiler_bytes_lower_bound"]:,} compiler bytes, '
                  f'{profile["verified_inline_bytes"]:,} inline bytes, '
                  f'{profile["whole_assembly_percent_upper_bound"]:.3f}% assembly upper bound.')
    elif units:
        engine11.check_kit(args.watcom11)
        profile = engine11.coverage(units, data)
        data["watcom11"] = profile
        print(f'Watcom 11.0c build: {profile["extra_source_bytes"]:,} additional source bytes, '
              f'{profile["removed_guard_bytes"]:,} guard bytes replaced, '
              f'{profile["compiler_bytes_lower_bound"]:,} total compiler bytes, '
              f'{profile["whole_assembly_percent_upper_bound"]:.3f}% assembly upper bound.')
    save(coverage, data)
    save(receipt, {"inputs": snapshot, "runner": runner, "target": TARGET,
                   "records": len(image.records), "sites": len(image.fixups),
                   "coverage": digest(coverage), "smoke": "skipped"})
    print(f"PASS: {len(blob)} bytes, {len(image.records)} LE records, SHA-256 {TARGET}")
    print(f"Bundled build C lower bound {data['compiler_bytes_lower_bound']:,} bytes, "
          f"assembly upper bound {data['whole_assembly_percent_upper_bound']:.3f}%. "
          "Gameplay smoke skipped.")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("doctor", "context", "plan", "probe", "batch", "validate"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--reference", type=Path, default=ORIGINAL)
        if action not in ("context", "plan"):
            cmd.add_argument("--dosbox", type=Path, default=STAGING)
            cmd.add_argument("--build", type=Path, default=None if action == "doctor" else WORK / "batch",
                             required=action == "probe")
        if action in ("doctor", "batch", "validate"):
            cmd.add_argument("--rekit", type=Path, help="Installed matching-decomp scripts/rekit.py")
        if action in ("batch", "validate"):
            cmd.add_argument("--mact", type=Path, help="Compile MACT with Watcom 10.0 GA")
            cmd.add_argument("--apogee", type=Path,
                             help="Compile the Apogee 1.1 drivers and run WMAKE and WLINK")
            engine_compiler = cmd.add_mutually_exclusive_group()
            engine_compiler.add_argument("--watcom110", type=Path,
                                         help="Use this Watcom 11.0 root for complete Build sources")
            engine_compiler.add_argument("--watcom11", type=Path,
                                         help="Use this Watcom 11.0c root for partial engine sources")
        if action == "context":
            cmd.add_argument("units", nargs="+")
            cmd.add_argument("--rekit", type=Path, help="Use trusted matching-decomp rekit.py for a brief view and full local JSON")
        if action == "probe":
            cmd.add_argument("unit")
            cmd.add_argument("source", type=Path)
        if action == "plan":
            cmd.add_argument("--limit", type=int, default=8)
            cmd.add_argument("--bundled", action="store_true",
                             help="Include engine and cache work specific to Watcom 10.5")
        if action == "batch":
            cmd.add_argument("units", nargs="*")
            cmd.add_argument("--finish", action="store_true")
            cmd.add_argument("--reuse-checks", action="store_true")
    args = parser.parse_args(argv)
    if getattr(args, "build", None):
        args.build = scratch(args.build)
        if args.reference.resolve() == (args.build / "RDH.EXE").resolve():
            parser.error("Reference and output must be separate")
    if getattr(args, "mact", None) and not args.apogee:
        parser.error("--mact requires --apogee for the conventional link")
    if getattr(args, "apogee", None) and not args.watcom110:
        parser.error("--apogee requires --watcom110 for the WMAKE and WLINK tools")
    if args.command == "batch":
        if (args.watcom110 or args.watcom11) and not args.finish:
            parser.error("Selecting an engine compiler requires batch --finish or validate")
        if args.finish and (args.units or args.reuse_checks):
            parser.error("--finish is a full rebuild. Omit units and --reuse-checks")
        if not args.finish and (not args.units or args.rekit):
            parser.error("Select C units for a focused batch. Use --rekit with --finish")
    if args.command == "plan" and args.limit <= 0:
        parser.error("Use a positive limit")
    return args


def main():
    args = parse_args()
    if args.command == "context":
        display_context(args)
    elif args.command == "plan":
        plan(args.reference, args.limit, bundled=args.bundled)
    elif args.command == "doctor":
        doctor(args)
    elif args.command == "probe":
        probe(args)
    elif args.command == "batch" and not args.finish:
        focused(args)
    else:
        finish(args)


if __name__ == "__main__":
    main()
