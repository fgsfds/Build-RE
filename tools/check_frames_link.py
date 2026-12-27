"""Check the sequence renderer and angle routines in a standalone DOS program."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("sequence.c", "trigdat.c", "sequence.h", "trigdat.h", "sound.h", "build95.h")
EXPECTED = {"sequence": (1770, 112, 15, 112), "trigdat": (518, 8, 2, 8)}


def check(stage):
    image, text, symbols = read_test_image(stage, "frames")
    modules = ordered_modules(stage, image, text, symbols, (*EXPECTED, "sqtest"))
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release in RELEASE_DEFINES:
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        for name, expected in EXPECTED.items():
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, partial=name == "sequence")
            require(result == expected, f"Unexpected {name} coverage")
            size, records, calls, _ = result
            print(f"{release} {name}: {size} bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("frames", __doc__, SOURCES, check)
