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
    link_code_section, load_manifest, loader_records,
    restored_debug, run_dosbox_batch, verify_toolchain,
)
from fixed_tables import packed_crc16, packed_fixed_sine
from le import read_image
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
                      ("random.c", "trigdat.c", "trigdat.h", "ctstate.c", "control.h",
                       "crc.c", "crc.h", "abs.c", "crc16.c"),
                      ("numbers.lnk",))
    require(log.count("0 warnings, 0 errors") == 6 and "WATCOM Linker Version 10.0" in log,
            "Expected six clean compiles and Watcom WLINK 10.0")
    require(re.findall(r"Warning\((\d+)\)", log) == ["1014", "1023"],
            "Expected only missing stack and entry warnings for a non-runnable subsystem")


def numeric_fields():
    """All initialized fields in linker order, including those with zero defaults."""
    yield from zip(SEEDS, (pack("<I", v) for v in (0, 0x11111111, 0x01010101)), strict=True)
    yield "_MySinTable", packed_fixed_sine()
    yield "_AngTable", pack("<2048h", *angle_table())
    for name in OPTIONS:
        yield name, bytes(4)
    yield "_crc16tab", packed_crc16()


def verify_data(image, symbols):
    start = image.object_offset(2)
    offset = 0
    for name, value in numeric_fields():
        require(symbols.get(name) == (2, offset), f"Wrong numeric layout at {name}")
        pos = start + offset
        require(image.payload[pos:pos + len(value)] == value, f"Initial value differs at {name}")
        offset += len(value)
    require(offset == image.objects[1][0] == len(image.payload) - start == 12828,
            "Incorrect extent of numeric data")


def read_native(stage):
    data = (stage / "numerics.exe").read_bytes()
    start = unpack_from("<I", data, 60)[0]
    image = read_image(data, data[:start], object_count=2)
    text = (stage / "numerics.map").read_text()
    require("Module: tables.lib(" in text, "Missing WLIB member")
    symbols = map_publics(text)
    verify_data(image, symbols)
    return image, symbols, text


def check(stage):
    image, syms, text = read_native(stage)
    modules = {}
    for name in ("random", "trigdat", "ctstate", "crc", "abs", "crc16"):
        obj = (stage / (name + ".obj")).read_bytes()
        parts = contributions(text, name + ".c")
        verify_object(image, syms, parts, obj)
        modules[name] = obj, parts
    units = {row["name"]: row for row in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    counts = {"random": (13, 19), "trigdat": (2, 8), "crc": (0, 2), "abs": (0, 0)}
    total = sum(len(page) for page in image.fixup_pages)
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        info = dict(loader=loader_records(release))
        for group in (SEEDS, ("_MySinTable", "_AngTable"), OPTIONS + ("_crc16tab",)):
            previous = None
            for symbol in group:
                offsets = [a for a, sel, _, _, n in debug.globals
                           if sel == 3 and n.decode() == symbol]
                require(len(offsets) == 1, f"{release}: expected one data public {symbol}")
                delta = offsets[0] - syms[symbol][1]
                require(previous in (None, delta), f"{release}: data order differs at {symbol}")
                previous = delta
        records = 0
        sites = set()
        for name, expected in counts.items():
            blob, parts = modules[name]
            code, size = link_code_section(blob, units[name], release, info, spans[release], debug)
            _, placed, extent = parts["_TEXT"]
            require(extent == size and not sites.intersection(range(placed, placed + size)),
                    "Overlapping or invalid placements")
            sites.update(range(placed, placed + size))
            result = compare_object(image, syms, parts, code, blob)
            require(result == expected, f"{release}: unexpected references in {name}")
            records += result[1]
        require(len(sites) == 975 and total == records == 29, "Unexpected numeric coverage")
        print(f"{release}: {len(sites)} bytes, {total} WLINK LE relocations MATCH")
    actual = digest(stage / "numerics.exe")
    require(actual == "8b79fc38eb2adb4a63b58b53a7717709ee3780379320db20dcf5cccf228e3c5d",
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
