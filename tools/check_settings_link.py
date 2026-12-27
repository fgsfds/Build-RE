"""Verify the retail and September settings readers with their MACT dependencies."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from check_controls_link import EXPECTED as INPUT_MODULES, SOURCES as INPUT_SOURCES
from check_scripts_link import EXPECTED as SCRIPT_MODULES, PINS as SCRIPT_PINS
from wlink_coverage import verify_module
from wlink_program import STDIO, check_alignment, check_program, ordered_modules, read_test_image
from wlink_verification import contributions, require, verify_object


SOURCES = ("config.c", "config.h", "util_lib.c", "scriplib.c", "scriplib.h",
           "file_lib.c", "file_lib.h", *INPUT_SOURCES)
PINS = {
    **STDIO,
    **{key: SCRIPT_PINS[key] for key in ("H/dos.h", "H/i86.h", "H/conio.h", "H/string.h",
                                         "H/stdarg.h", "LIB386/math387r.lib", "LIB386/DOS/emu387.lib")},
    "H/time.h": "2baeafdf340f6a9bf6c4f8b2482817ab0b18a5787d680bd7441b681f72cb1d16",
}
# Keep the input and script modules in their original relative order.
SHARED = {
    "util_lib": SCRIPT_MODULES["util_lib"],
    "scriplib": SCRIPT_MODULES["scriplib"],
    "keyboard": INPUT_MODULES["keyboard"],
    "file_lib": SCRIPT_MODULES["file_lib"],
    "control": INPUT_MODULES["control"],
}
TAILS = {"config": ("KB_Shutdown_",), "file_lib": ("filelength_",)}


def check(stage, *, september=False):
    name = "setsept" if september else "settings"
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, SHARED, alignment=16)
    config = contributions(text, "config.c")
    blob = (stage / ("cfgsep.obj" if september else "config.obj")).read_bytes()
    verify_object(image, symbols, config, blob)
    modules["config"] = blob, config
    check_alignment(image, config, modules["util_lib"][1], 16)
    driver = contributions(text, "cfgtest.c")
    test = "cfgtes_s.obj" if september else "cfgtest.obj"
    verify_object(image, symbols, driver, (stage / test).read_bytes())
    check_alignment(image, modules["control"][1], driver, 16)

    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    expected = (2623, 129, 141, 129) if september else (2728, 136, 146, 136)
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        info, debug = loader_context(release), restored_debug(release)
        for module, counts in {"config": expected, **SHARED}.items():
            result = verify_module(image, symbols, *modules[module], units[module], release,
                                   info, spans[release], debug, partial=module == "control",
                                   tail_targets=TAILS.get(module, ()))
            require(result == counts, f"Unexpected {module} coverage")
            size, records, calls, total = result
            print(f"{release} {module}: {size} bytes, {records}/{total} LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("settings", __doc__, SOURCES, check, pins=PINS,
                  variants={"setsept": partial(check, september=True)})
