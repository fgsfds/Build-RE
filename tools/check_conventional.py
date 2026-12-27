"""Stage and verify the independent DOS numeric subsystem. Never run the linked image."""
import argparse
import json
from pathlib import Path
import re
import shutil
from struct import unpack_from

from build_powerslave import TARGETS
from c_restoration import (
    C_SRC, DEFAULT_DOSBOX, DEFAULT_WATCOM, INPUTS, ROOT, compiler_slot, digest,
    link_code_section, load_manifest, loader_records, module_records, read_object,
    restored_debug, run_dosbox_batch, verify_toolchain,
)
from fixed_tables import packed_crc16
from le import PAGE, read_image, target_operand

PLAN = ROOT / "experiments" / "conventional"
SEEDS = ("_randA", "_randB", "_randC")
OPTIONS = ("_CONTROL_GamePadPresent", "_CONTROL_MouseEnabled",
           "_CONTROL_JoystickEnabled", "_CONTROL_JoystickPort")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def build(stage, watcom, dosbox):
    """Only copy sources and qualified tools. No link-time reference inputs."""
    _, _, runner = verify_toolchain(watcom, dosbox, load_manifest())
    pins = json.loads((PLAN / "tools.json").read_text())
    require(stage.parent == (ROOT / "work").resolve() and re.fullmatch(r"[\w-]+", stage.name),
            "Expected a fresh directory directly under work/")
    stage.mkdir()
    (stage / "BINB").mkdir()
    for item, pin in pins.items():
        path = watcom / item
        require(digest(path) == pin, f"Unexpected tool {item}")
        dest = stage / ("BINB" if path.name.lower() == "wlsystem.lnk" else "")
        shutil.copyfile(path, dest / path.name)
    for name in ("random.c", "crc.c", "ctstate.c", "crc16.c"):
        shutil.copyfile(C_SRC / name, stage / name)
    for name in ("makefile", "numbers.lnk"):
        shutil.copyfile(PLAN / name, stage / name)
    commands = [
        "@echo off", "set WATCOM=C:\\", "set PATH=C:\\;Z:\\", "echo MAKE>active.txt",
        "wmake -h >make.log", "if errorlevel 1 goto failed",
        "if not exist numerics.exe goto failed", "echo PASS>done.txt", "goto done",
        ":failed", "echo FAIL>done.txt", ":done",
    ]
    (stage / "compile.bat").write_text("\n".join(commands) + "\n", encoding="ascii", newline="\r\n")
    with compiler_slot():
        run_dosbox_batch(runner, stage)
    log = (stage / "make.log").read_text()
    require(log.count("0 warnings, 0 errors") == 4 and "WATCOM Linker Version 10.0" in log,
            "Expected four clean compiles and Watcom WLINK 10.0")
    require(re.findall(r"Warning\((\d+)\)", log) == ["1014", "1023"],
            "Expected only missing stack and entry warnings for a non-runnable subsystem")


def map_symbols(text):
    """Use the actual linker map to locate every public and the seed block."""
    symbols = {}
    for obj, offset, name in re.findall(r"^([0-9a-f]{4}):([0-9a-f]{8})[+* ]\s+(\w+)\s*$",
                                         text, re.MULTILINE | re.IGNORECASE):
        require(name not in symbols, f"Duplicate public {name}")
        symbols[name] = int(obj, 16), int(offset, 16)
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
    for i, name in enumerate(OPTIONS):
        require(symbols[name] == (2, i * 4), f"Controller storage moved: {name}")
    require(symbols["_crc16tab"] == (2, 16), "Expected CRC after the four controller fields")
    require(image.payload[data_start:] == bytes(16) + packed_crc16(), "Controller or CRC data differs")
    require(seeds == 16 + 512 and image.objects[1][0] == seeds + 12, "Incorrect seed storage")
    native = {}
    for page, records in enumerate(image.fixup_pages):
        for kind, flags, offset, obj in records:
            site = PAGE * page + offset
            require((kind, flags, obj) == (7, 0, 2), "Expected short-target offset32 references to DGROUP")
            require(site not in native, "Unexpected duplicate native site")
            native[site] = target_operand(image.payload, site)
    return image, symbols, seeds, native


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
    image, syms, seeds, native = read_native(stage)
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
        for name in ("random", "crc"):
            unit = units[name]
            blob = (stage / (name + ".obj")).read_bytes()
            secs, pubs = read_object(blob)
            code, size = link_code_section(blob, unit, release, info, spans[release], debug)
            if name == "random":
                origin = spans[release][unit["span"]][0]
                old_base, new_base = debug.symbol("random.c", "_randA", 3), seeds
            else:
                row = next(s for s in spans[release]["extra_sources"] if s["source"] == unit["span"])
                origin = row["offset"]
                old_base, new_base = row["bindings"]["_crc16tab"], syms["_crc16tab"][1]
            entries = {sym: off for sec, off, sym in pubs if secs[sec]["cls"] == "CODE"}
            target = {n.decode(): a - origin for a, sel, _, _, n in debug.globals
                      if sel == 1 and origin <= a < origin + size}
            require(entries == target, f"{name}: release entries differ")
            addresses = {syms[sym][1] - off for sym, off in entries.items() if syms[sym][0] == 1}
            require(len(addresses) == 1, f"{name}: noncontiguous map entries")
            placed, = addresses
            require(all(syms[sym] == (1, placed + off) for sym, off in entries.items()),
                    f"{name}: public is outside CODE")
            require(0 <= placed <= image.objects[0][0] - size and not sites.intersection(range(placed, placed + size)),
                    "Overlapping or invalid placements")
            sites.update(range(placed, placed + size))
            records = module_records(loader, origin, size)
            expected.update(compare_code(image.payload, code, origin, placed, records, old_base, new_base))
        require(expected == native, f"{release}: missing, extra or mistargeted native relocation")
        print(f"{release}: {len(sites)} bytes, {len(native)} WLINK LE relocations MATCH")
    actual = digest(stage / "numerics.exe")
    require(actual == "16d0f600904ccc26694e53ffcbb54ef222ae18697054643f09d096e5b9b76a90",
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
