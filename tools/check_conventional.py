"""Stage and verify independent Watcom builds. The numeric image has no startup."""
import argparse
import json
from pathlib import Path
import re
import shutil
from struct import pack, unpack_from

from angle_table import angle_table
from build_powerslave import TARGETS
from c_restoration import (
    C_SRC, DEFAULT_DOSBOX, DEFAULT_WATCOM, INPUTS, ROOT, compiler_slot, digest,
    link_code_section, load_manifest, loader_records, module_records,
    restored_debug, run_dosbox_batch, verify_toolchain,
)
from fixed_tables import packed_crc16
from le import PAGE, read_image, target_operand
from wlink_verification import compare_object, contributions, map_publics, require, verify_object

PLAN = ROOT / "experiments" / "conventional"
SEEDS = ("_randA", "_randB", "_randC")
OPTIONS = ("_CONTROL_GamePadPresent", "_CONTROL_MouseEnabled",
           "_CONTROL_JoystickEnabled", "_CONTROL_JoystickPort")


def stage_build(stage, watcom, dosbox, name, sources, plan_files, libraries=None):
    """Only copy sources and qualified tools. No link-time reference inputs."""
    _, _, runner = verify_toolchain(watcom, dosbox, load_manifest())
    pins = json.loads((PLAN / "tools.json").read_text())
    pins.update(libraries or {})
    require(stage.parent == (ROOT / "work").resolve() and re.fullmatch(r"[\w-]+", stage.name),
            "Expected a fresh directory directly under work/")
    stage.mkdir()
    (stage / "BINB").mkdir()
    for item, pin in pins.items():
        path = watcom / item
        require(digest(path) == pin, f"Unexpected tool {item}")
        dest = stage / ("BINB" if path.name.lower() == "wlsystem.lnk" else "")
        shutil.copyfile(path, dest / path.name)
    for source in sources:
        shutil.copyfile(C_SRC / source, stage / source)
    for source in ("makefile", *plan_files):
        shutil.copyfile(PLAN / source, stage / source)
    commands = [
        "@echo off", "set WATCOM=C:\\", "set PATH=C:\\;Z:\\", "echo MAKE>active.txt",
        f"wmake -h {name}.exe >make.log", "if errorlevel 1 goto failed",
        f"if not exist {name}.exe goto failed", "echo PASS>done.txt", "goto done",
        ":failed", "echo FAIL>done.txt", ":done",
    ]
    (stage / "compile.bat").write_text("\n".join(commands) + "\n", encoding="ascii", newline="\r\n")
    with compiler_slot():
        run_dosbox_batch(runner, stage)
    return (stage / "make.log").read_text()


def build(stage, watcom, dosbox):
    log = stage_build(stage, watcom, dosbox, "numerics",
                      ("random.c", "trigdat.c", "trigdat.h", "ctstate.c", "crc.c", "abs.c", "crc16.c"),
                      ("numbers.lnk",))
    require(log.count("0 warnings, 0 errors") == 6 and "WATCOM Linker Version 10.0" in log,
            "Expected six clean compiles and Watcom WLINK 10.0")
    require(re.findall(r"Warning\((\d+)\)", log) == ["1014", "1023"],
            "Expected only missing stack and entry warnings for a non-runnable subsystem")


def map_symbols(text):
    symbols = map_publics(text)
    bss = re.findall(r"^_BSS\s+BSS\s+DGROUP\s+0002:([0-9a-f]+)\s+([0-9a-f]+)\s*$",
                     text, re.MULTILINE | re.IGNORECASE)
    require(len(bss) == 1 and int(bss[0][1], 16) == 12, "Expected only three random seeds in BSS")
    seeds = int(bss[0][0], 16)
    for i, name in enumerate(SEEDS):
        require(symbols[name] == (2, seeds + 4 * i), f"Wrong seed order at {name}")
    return symbols, seeds


def read_native(stage):
    data = (stage / "numerics.exe").read_bytes()
    start = unpack_from("<I", data, 60)[0]
    image = read_image(data, data[:start], object_count=2)
    text = (stage / "numerics.map").read_text()
    require("Module: tables.lib(" in text, "Missing WLIB member")
    symbols, seeds = map_symbols(text)
    data_start = image.object_offset(2)
    angles = pack("<2048h", *angle_table())
    require(symbols["_AngTable"] == (2, 0), "Expected first-octant table at DGROUP start")
    for i, name in enumerate(OPTIONS):
        require(symbols[name] == (2, len(angles) + i * 4), f"Controller storage moved: {name}")
    require(symbols["_crc16tab"] == (2, len(angles) + 16), "Expected CRC after the controller fields")
    expected = angles + bytes(16) + packed_crc16()
    require(image.payload[data_start:] == expected, "Angle, controller or CRC data differs")
    require(seeds == len(expected) and image.objects[1][0] == seeds + 12, "Incorrect seed storage")
    native = {}
    for page, records in enumerate(image.fixup_pages):
        for kind, flags, offset, obj in records:
            site = PAGE * page + offset
            require((kind, flags, obj) == (7, 0, 2), "Expected short-target offset32 references to DGROUP")
            require(site not in native, "Unexpected duplicate native site")
            native[site] = target_operand(image.payload, site)
    return image, symbols, seeds, native, text


def compare_code(native, reference, origin, placed, records, source_base, native_base):
    """Compare immutable intervals between fixups and require each exact symbol addend."""
    require(0 <= placed <= len(native) - len(reference), "Code exceeds the linked image")
    pos = 0
    expected = {}
    for off, kind, flags, obj, target, page in records:
        require((kind, flags, obj) == (7, 0, 3) and page == (origin + off) // PAGE,
                "Unexpected release relocation class, width, object or page")
        require(pos <= off <= len(reference) - 4, "Invalid release site")
        require(native[placed + pos:placed + off] == reference[pos:off], "Instruction mismatch")
        require(target_operand(reference, off) == target, "Release target mismatch")
        address = native_base + (target - source_base)
        require(target_operand(native, placed + off) == address, "Native target mismatch")
        expected[placed + off] = address
        pos = off + 4
    require(native[placed + pos:placed + len(reference)] == reference[pos:], "Code tail mismatch")
    return expected


def check(stage):
    image, syms, seeds, native, text = read_native(stage)
    modules = {}
    for name in ("random", "trigdat", "ctstate", "crc", "abs", "crc16"):
        obj = (stage / (name + ".obj")).read_bytes()
        parts = contributions(text, name + ".c")
        verify_object(image, syms, parts, obj)
        modules[name] = obj, parts
    units = {row["name"]: row for row in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        loader = loader_records(release)
        info = dict(loader=loader)
        for group in (SEEDS, OPTIONS + ("_crc16tab",)):
            previous = None
            for symbol in group:
                offsets = [a for a, sel, _, _, n in debug.globals
                           if sel == 3 and n.decode() == symbol]
                require(len(offsets) == 1, f"{release}: expected one data public {symbol}")
                delta = offsets[0] - syms[symbol][1]
                require(previous in (None, delta), f"{release}: data order differs at {symbol}")
                previous = delta
        expected = {}
        sites = set()
        for name in ("random", "trigdat", "crc", "abs"):
            unit = units[name]
            blob, parts = modules[name]
            code, size = link_code_section(blob, unit, release, info, spans[release], debug)
            _, placed, extent = parts["_TEXT"]
            require(extent == size and not sites.intersection(range(placed, placed + size)),
                    "Overlapping or invalid placements")
            sites.update(range(placed, placed + size))
            if name == "random":
                origin = spans[release][unit["span"]][0]
                old_base, new_base = debug.symbol("random.c", "_randA", 3), seeds
            else:
                span = next(s for s in spans[release]["extra_sources"] if s["source"] == unit["span"])
                origin = span["offset"]
            records = module_records(loader, origin, size)
            if name in ("trigdat", "abs"):
                # AngleDelta calls the separately placed abs object. Compare
                # signed displacements against both maps, never zero them.
                count = compare_object(image, syms, parts, code, blob)
                require(count == ((2, 8) if name == "trigdat" else (0, 0)), "Unexpected angle references")
                for off, _, _, _, target, _ in records:
                    require(target == debug.symbol("trigdat.c", "_AngTable", 3), "Wrong angle lookup")
                    expected[placed + off] = syms["_AngTable"][1]
            else:
                if name == "crc":
                    old_base, new_base = span["bindings"]["_crc16tab"], syms["_crc16tab"][1]
                expected.update(compare_code(image.payload, code, origin, placed, records, old_base, new_base))
        require(len(sites) == 975 and len(expected) == 29, "Unexpected numeric coverage")
        require(expected == native, f"{release}: missing, extra or mistargeted native relocation")
        print(f"{release}: {len(sites)} bytes, {len(native)} WLINK LE relocations MATCH")
    actual = digest(stage / "numerics.exe")
    require(actual == "ff3571be7edb8e4268e50cb7155982726e95ee866ff68370a8989a8d521d564f",
            "Unexpected complete numerical subsystem image")
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--watcom", type=Path, default=DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=DEFAULT_DOSBOX)
    args = parser.parse_args()
    stage = args.build.resolve()
    build(stage, args.watcom, args.dosbox)
    print(f"Subsystem SHA-256 {check(stage)}")


if __name__ == "__main__":
    main()
