"""Verify retail and September bubble effects linked by WLINK."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, read_test_image
from wlink_verification import contributions, require, verify_layout, verify_object


SOURCES = ("bubbles.c", "build95.h", "anims.h")


def check(stage, *, september=False):
    image, text, symbols = read_test_image(stage, "bubsept" if september else "bubbles")
    unit = next(u for u in load_manifest()["units"] if u["name"] == "bubbles")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    parts = contributions(text, "bubbles.c")
    driver = contributions(text, "bubtest.c")
    blob = (stage / ("bubble_s.obj" if september else "bubbles.obj")).read_bytes()
    test = (stage / ("bubtes_s.obj" if september else "bubtest.obj")).read_bytes()
    verify_object(image, symbols, parts, blob)
    verify_object(image, symbols, driver, test)

    # WLINK rounds the next contribution up after the final short.
    # Neither alignment word belongs to the module or earns credit.
    for name in ("_DATA", "_BSS"):
        obj, start, size = parts[name]
        require(driver[name][:2] == (obj, start + size + 2) and (start + size) % 4 == 2,
                f"Unexpected bubble alignment in {name}")

    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        verify_layout(debug, symbols, "bubbles.c", parts["_DATA"], [("_BubbleCount", 2)])
        verify_layout(debug, symbols, "bubbles.c", parts["_BSS"],
                      [("_BubbleList", 1600), ("_nBubblesFree", 200), ("_Machine", 750),
                       ("_nFreeCount", 2), ("_nMachineCount", 2)])
        end = debug.symbol("bubbles.c", "_nMachineCount", 3) + 2
        require(debug.symbol("lavadude.c", "_LavaList", 3) == end + 2 and end % 4 == 2,
                "Wrong original bubble BSS boundary")
        coverage = verify_module(image, symbols, blob, parts, unit, release, info,
                                 spans[release], debug)
        require(coverage == (1277 if september else 1278, 81, 23, 81),
                "Bubble coverage differs")
        size, credited, calls, records = coverage
        print(f"{release}: {size} instruction bytes, {credited} credited LE records, "
              f"{calls} calls and {records} native text relocations checked")


if __name__ == "__main__":
    check_program("bubbles", __doc__, SOURCES, check, pins=STDIO,
                  variants={"bubsept": partial(check, september=True)})
