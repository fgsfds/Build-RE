"""Check the standalone DOS cache test after WMAKE and WLINK finish."""
import argparse
import json
from pathlib import Path
import re
import shutil
from struct import unpack_from

from c_restoration import (
    DEFAULT_DOSBOX, DEFAULT_WATCOM, INPUTS, TARGETS, compiler_slot, digest,
    link_code_section, load_manifest, loader_records,
    read_object, restored_debug, run_dosbox_batch, verify_toolchain,
)
from check_conventional import PLAN, stage_build
from le import read_image
from remaining_state_data import DECLARATIONS, fields
from wlink_verification import compare_object, contributions, map_publics, require, verify_object


LIBRARIES = {
    "LIB386/DOS/clib3r.lib": "6f250d0e791ba05c6857d57de1ac5e65b6a5db7cb390a7e8f48035e5a4bd4363",
}
TEST_SHA256 = "b3af743c577992975cc0732267dc7205eceafa4898b7b86f0117a4bf72c161ed"


def verify_state(release, debug, sections, symbols, slots, cache):
    """Check relative layout independently of the subsystem's DGROUP base."""
    kind = "named_scalar_default_fields"
    records = fields(release, kind)
    state = b"".join(records[i].body for i, (label, _, _) in enumerate(DECLARATIONS[kind])
                     if label.startswith("cache1d.c::"))
    require(len(state) == 24 and sections["_DATA"] == state, "Cache initial values differ")
    require(slots["_BSS"][1] + slots["_BSS"][2] == cache["_BSS"][1], "Noncontiguous cache BSS")
    for first, last, size in (("_cachestart", "_groupfil", 24), ("_filehandle", "_fileoffs", 49680)):
        origin = debug.symbol("cache1d.c", first, 3)
        require(debug.symbol("cache1d.c", last, 3) + 4 == origin + size, "Unexpected cache bounds")
        base = symbols[first][1]
        for addr, selector, _, _, name in debug.globals:
            if selector == 3 and origin <= addr < origin + size:
                label = name.decode("ascii")
                require(symbols.get(label) == (2, base + addr - origin), f"Wrong cache layout at {label}")


def check(stage):
    data = (stage / "cache.exe").read_bytes()
    start = unpack_from("<I", data, 60)[0]
    image = read_image(data, data[:start], object_count=2)
    text = (stage / "cache.map").read_text()
    symbols = map_publics(text)
    require("Module: clib3r.lib(cstrt386)" in text, "Missing Watcom startup")
    entry, ip, stack, sp = unpack_from("<IIII", data, start + 24)
    require((entry, ip) == symbols["_cstart_"] and entry == 1, "Wrong startup entry")
    require(stack == 2 and sp == image.objects[1][0], "Wrong stack pointer")
    stacks = re.findall(r"^STACK\s+STACK\s+DGROUP\s+0002:([0-9a-f]+)\s+([0-9a-f]+)\s*$", text, re.M)
    require(len(stacks) == 1 and int(stacks[0][1], 16) == 4096
            and int(stacks[0][0], 16) + 4096 == sp, "Wrong stack allocation")
    slots = contributions(text, "grpslot.c")
    cache = contributions(text, "cache1d.c")
    blob = (stage / "cache1d.obj").read_bytes()
    verify_object(image, symbols, slots, (stage / "grpslot.obj").read_bytes())
    verify_object(image, symbols, cache, blob)
    secs, _ = read_object(blob)
    sections = {s["name"]: bytes(s["data"]) for s in secs if s}
    unit = next(u for u in load_manifest()["units"] if u["name"] == "cache1d")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        verify_state(release, debug, sections, symbols, slots, cache)
        code, size = link_code_section(blob, unit, release, {"loader": loader_records(release)},
                                       spans[release], debug)
        calls, records = compare_object(image, symbols, cache, code, blob)
        require((size, calls, records) == (1951, 30, 134), "Unexpected cache coverage")
        print(f"{release}: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")
    require(digest(stage / "cache.exe") == TEST_SHA256, "Unexpected complete cache test image")


def run_test(stage, dosbox):
    """Run only the reviewed test image and pinned DOS extender, with a fresh log."""
    run = stage / "test"
    run.mkdir()
    extender = json.loads((PLAN / "tools.json").read_bytes())["BIN/dos4gw.exe"]
    for name, pin in (("cache.exe", TEST_SHA256), ("dos4gw.exe", extender)):
        shutil.copyfile(stage / name, run / name)
        require(digest(run / name) == pin, f"Unexpected {name}")
    (run / "compile.bat").write_text(
        "@echo off\necho CTEST>active.txt\ncache.exe >ctest.log\nif errorlevel 1 goto failed\n"
        "echo PASS>done.txt\ngoto done\n:failed\necho FAIL>done.txt\n:done\n",
        encoding="ascii", newline="\r\n",
    )
    with compiler_slot():
        run_dosbox_batch(dosbox, run)
    require((run / "ctest.log").read_text().strip() == "Cache wrap and locks passed",
            "Missing cache test completion message")
    print("Cache wrap and locks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--watcom", type=Path, default=DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=DEFAULT_DOSBOX)
    parser.add_argument("--run-test", action="store_true", help="Run the cache-only allocation test")
    args = parser.parse_args()
    stage = args.build.resolve()
    log = stage_build(stage, args.watcom, args.dosbox, "cache",
                      ("cache1d.c", "cache1d.h", "grpslot.c", "grpslot.h"), ("ctest.c", "cache.lnk"), LIBRARIES)
    require(log.count("0 warnings, 0 errors") == 3 and "WATCOM Linker Version 10.0" in log
            and "Warning(" not in log, "Expected three clean compiles and a clean Watcom 10.0 link")
    check(stage)
    print(f"Cache test SHA-256 {TEST_SHA256}")
    if args.run_test:
        _, _, runner = verify_toolchain(args.watcom, args.dosbox, load_manifest())
        run_test(stage, runner)


if __name__ == "__main__":
    main()
