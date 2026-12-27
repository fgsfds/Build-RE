"""Check the two MACT input objects and the standalone DOS input tests."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_alignment, check_program, ordered_modules, read_test_image
from wlink_verification import contributions, require, verify_object


SOURCES = ("keyboard.c", "keyboard.h", "control.c", "control.h")
PINS = {
    "H/dos.h": "ba2f96187f557305d52f260b6f1e50d60ce87c32e8742e68a959427aa0275ee0",
    "H/i86.h": "14f0a3daed5226486cb9f35febd5823aee9bc5c6b53794afee8486400decb2bc",
    "H/conio.h": "f94365acafcc36c4fb1237f5ba25c9aa2723f7d1a9e9fb8214de1ec4230b7948",
}
# Matched instructions, credited LE records, calls and total CODE LE records.
EXPECTED = {"keyboard": (979, 79, 9, 79), "control": (3467, 131, 39, 138)}


def check_state(keyboard, control):
    # WLINK rounds the last byte-sized scan code up to the next dword.
    obj, base, size = keyboard["_BSS"]
    require(obj == 2 and size == 405 and base % 4 == 0
            and control["_BSS"] == (2, base + 408, 700), "Wrong keyboard and control state")
    obj, base, size = keyboard["_DATA"]
    require(obj == 2 and size == 828 and control["_DATA"] == (2, base + size, 16),
            "Unexpected keyboard tables or control options")


def check(stage):
    image, text, symbols = read_test_image(stage, "controls")
    modules = ordered_modules(stage, image, text, symbols, EXPECTED, alignment=16)
    check_state(modules["keyboard"][1], modules["control"][1])
    driver = contributions(text, "ktest.c")
    verify_object(image, symbols, driver, (stage / "ktest.obj").read_bytes())
    check_alignment(image, modules["control"][1], driver, 16)

    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release in RELEASE_DEFINES:
        info, debug = loader_context(release), restored_debug(release)
        for name, expected in EXPECTED.items():
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, partial=name == "control")
            require(result == expected, f"Unexpected {name} coverage")
            size, records, calls, total = result
            print(f"{release} {name}: {size} bytes, {records}/{total} LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("controls", __doc__, SOURCES, check, pins=PINS)
