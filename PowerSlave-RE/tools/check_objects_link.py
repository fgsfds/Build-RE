"""Verify the retail and September object programs and their WLINK relocations."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require

SOURCES = ("object.c", "object.h", "build95.h", "player.h", "channel.h", "sound.h")
PINS = {"H/stdarg.h": "ddc782c553543ad86ac7bdca6d4270f34ccb989871cd7c6832d8bab87df817fc"}


def check(stage, *, september=False):
    target = "objsept" if september else "objects"
    image, text, symbols = read_test_image(stage, target)
    stems = {"object": "object_s", "objtest": "objtes_s"} if september else None
    modules = ordered_modules(stage, image, text, symbols, ("object", "objtest"), stems=stems)
    unit = next(u for u in load_manifest()["units"] if u["name"] == "object")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        info = {"loader": loader_records(release)}
        # StartElevSound ends with a tail jump to the sound entry.
        result = verify_module(image, symbols, *modules["object"], unit, release, info,
                               spans[release], restored_debug(release), partial=True,
                               tail_targets=("D3PlayFX_",))
        size, records, calls, total = result
        expected = (2680, 149, 25) if september else (3744, 224, 43)
        require((size, records, calls) == expected and records == total
                and size == modules["object"][1]["_TEXT"][2], "Unexpected object coverage")
        print(f"{release} objects: {size} bytes, {calls} calls, one tail jump, "
              f"{records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("objects", __doc__, SOURCES, check, pins=PINS,
                  variants={"objsept": partial(check, september=True)})
