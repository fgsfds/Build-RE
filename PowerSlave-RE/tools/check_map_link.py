"""Verify the retail and September overhead maps as independent DOS programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_alignment, check_program, read_test_image
from wlink_verification import contributions, require, verify_layout, verify_object


SOURCES = ("map.c", "build95.h", "buildaux.h", "player.h")


def check(stage, *, september=False):
    name = "mapsept" if september else "automap"
    suffix = "_s" if september else ""
    image, text, symbols = read_test_image(stage, name)
    blob = (stage / f"map{suffix}.obj").read_bytes()
    module = contributions(text, "map.c")
    verify_object(image, symbols, module, blob)
    driver = contributions(text, "mtest.c")
    verify_object(image, symbols, driver, (stage / f"mtest{suffix}.obj").read_bytes())
    check_alignment(image, module, driver, 1)

    unit = next(u for u in load_manifest()["units"] if u["name"] == "map")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        verify_layout(debug, symbols, "map.c", module["_BSS"], [("_ldMapZoom", 4), ("_lMapZoom", 4)])
        if september:
            require(module["_DATA"][2] == 0 and "_bShowTowers" not in symbols,
                    "Unexpected retail tower flag")
        else:
            verify_layout(debug, symbols, "map.c", module["_DATA"], [("_bShowTowers", 2)])

        # In September one operand crosses a page in the original image.
        # At the standalone placement WLINK needs a single record for it.
        result = verify_module(image, symbols, blob, module, unit, release,
                               loader_context(release), spans[release], debug)
        size = 2172 if september else 2133
        require(result == (size, 71, 14, 71), "Unexpected overhead map coverage")
        print(f"{release} map: {size} bytes, 14 calls, 71 WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("automap", __doc__, SOURCES, check,
                  variants={"mapsept": partial(check, september=True)})
