"""Check the Build routines, rasterizer, cache and DOS port library profiles."""
from functools import partial
import json

from c_restoration import (
    INPUTS, RELEASE_DEFINES, link_code_section, load_manifest, loader_records, read_object, restored_debug,
)
from check_cache_link import check_cache
from check_scripts_link import PINS as SCRIPT_PINS
from wlink_coverage import verify_module
from wlink_program import check_alignment, check_archive, check_program, ordered_modules, read_test_image
from wlink_verification import compare_object, contributions, require, verify_object


def in_object_order(unit, blob):
    """Require a complete registered set before comparing a partial engine."""
    sections, publics = read_object(blob)
    code, = (i for i, sec in enumerate(sections) if sec and sec["cls"] == "CODE")
    entries = sorted((off, name) for seg, off, name in publics if seg == code)
    names = [name for _, name in entries]
    require(entries and entries[0][0] == 0 and len({off for off, _ in entries}) == len(entries)
            and sorted(names) == sorted(unit["functions"]), "Unexpected engine entries")
    return dict(unit, functions=names)


PINS = {name: SCRIPT_PINS[name] for name in ("H/dos.h", "H/i86.h")}

# WLINK extracts these members in engine reference order.
PORTS = {"outp": (14, 10), "inp": (8, 8), "outpw": (11, 11)}
SOURCES = ("engine.c", "build95.h", "buildaux.h", "engvideo.h", "cache1d.c", "cache1d.h",
           "grpslot.c", "grpslot.h", *(name + ".c" for name in PORTS))


def check(stage, *, european=False):
    target = "engine_e" if european else "engine"
    image, text, symbols = read_test_image(stage, target)
    check_archive(text, "rtport_e.lib" if european else "rtport.lib", PORTS)
    stems = {"outp": "outp_e", "outpw": "outpw_e"} if european else None
    ports = ordered_modules(stage, image, text, symbols, PORTS, stems=stems)
    check_cache(stage, image, text, symbols)
    raster = (stage / "raster.obj").read_bytes()
    assembly = contributions(text, "raster.asm", required={"_TEXT", "_DATA"})
    verify_object(image, symbols, assembly, raster)
    require(assembly["_TEXT"][2] == 3457 and assembly["_DATA"][2] == 0, "Wrong rasterizer size")
    drivers = ordered_modules(stage, image, text, symbols, ("rasttest", "btest"))
    check_alignment(image, contributions(text, "cache1d.c"), assembly, 1)
    check_alignment(image, assembly, drivers["rasttest"][1], 1)
    blob = (stage / "engine.obj").read_bytes()
    parts = contributions(text, "engine.c")
    verify_object(image, symbols, parts, blob)
    units = {u["name"]: u for u in load_manifest()["units"]}
    unit = in_object_order(units["engine"], blob)
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        info = {"loader": loader_records(release)}
        debug = restored_debug(release)
        # Count the fixed-stride store tails, excluding padding between them.
        coverage = verify_module(image, symbols, raster, assembly, {"name": "raster", "span": "a.s"},
                                 release, info, spans[release], debug)
        require(coverage == (3317, 225, 0, 225), "Unexpected rasterizer coverage")
        print(f"{release} rasterizer: {coverage[0]} instruction bytes, "
              f"{coverage[1]} WLINK LE relocations MATCH")
        for name, sizes in PORTS.items():
            result = verify_module(image, symbols, *ports[name], units[name], release, info,
                                   spans[release], debug)
            require(result == (sizes[european], 0, 0, 0), f"Unexpected {name} coverage")
        print(f"{release} ports: {sum(pair[european] for pair in PORTS.values())} bytes MATCH")
        # Verify every entry at its original position first. The native check
        # then covers the complete object in WCC order, including all calls.
        code, size = link_code_section(blob, unit, release, info, spans[release], debug)
        calls, records = compare_object(image, symbols, parts, code, blob)
        require((len(unit["functions"]), size, calls, records) == (73, 19067, 183, 766),
                "Unexpected engine coverage")
        print(f"{release} engine: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("engine", __doc__, SOURCES, check, tasm=True, pins=PINS,
                  extra_files=("raster.asm", "rasttest.c"),
                  variants={"engine_e": partial(check, european=True)})
