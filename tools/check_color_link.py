"""Verify the DOS/4G color subsystem, including the full-width BSS public offsets."""
import json

from c_restoration import (
    INPUTS, TARGETS, link_code_section, load_manifest, loader_records, read_object, restored_debug,
)
from ega_palette_data import initial_rgb_data
from wlink_program import STDIO, check_program, read_test_image
from wlink_verification import compare_object, contributions, require, verify_layout, verify_object


PINS = {
    **STDIO,
    "H/conio.h": "f94365acafcc36c4fb1237f5ba25c9aa2723f7d1a9e9fb8214de1ec4230b7948",
}


def verify_tables(debug, symbols, storage):
    verify_layout(debug, symbols, "rgb.c", storage,
                  (("_RGB_Lookup", 64 ** 3), ("_RGB_EGATable", 16), ("_WeightBlue", 1024),
                   ("_WeightGreen", 1024), ("_WeightRed", 1024)))


def check(stage):
    image, text, symbols = read_test_image(stage, "color")
    blob = (stage / "rgb.obj").read_bytes()
    parts = contributions(text, "rgb.c")
    verify_object(image, symbols, parts, blob)
    verify_object(image, symbols, contributions(text, "coltest.c"), (stage / "coltest.obj").read_bytes())
    sections, _ = read_object(blob)
    state, = (s["data"] for s in sections if s and s["name"] == "_DATA")
    require(state == initial_rgb_data(), "Incorrect RGB flag or palette")
    unit = next(u for u in load_manifest()["units"] if u["name"] == "rgb")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        verify_tables(debug, symbols, parts["RGB_STORAGE"])
        verify_layout(debug, symbols, "rgb.c", parts["_DATA"], (("_WeightTable", 4), ("_egargb", 48)))
        code, size = link_code_section(blob, unit, release, {"loader": loader_records(release)},
                                       spans[release], debug)
        calls, records = compare_object(image, symbols, parts, code, blob)
        require((size, calls, records) == (827, 4, 17), "Unexpected RGB coverage")
        # Exclude the three internal alignment gaps from the instruction total.
        print(f"{release}: {size} CODE bytes, {calls} calls, {records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("color", __doc__, ("rgb.c", "rgb.h"), check, pins=PINS)
