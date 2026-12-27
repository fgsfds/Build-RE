"""Check input, packet handling and recording in a standalone retail DOS program."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, read_object, restored_debug
from check_replay_link import verify_state
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("input.c", "net.c", "record.c", "input.h", "net.h", "player.h",
           "status.h", "record.h", "save.h", "build95.h")
PINS = {**STDIO, "H/string.h": "7b5e9dfad7588bea54e19c87a72de5e72fcb3ff062b0b4b2f6d9652d40ef3eeb"}
TAILS = {"input": ("CONTROL_ClearButton_", "KB_FlushKeyboardQueue_"), "net": ("UpdateInputs_",)}
EXPECTED = {"input": (1175, 77, 12, 77), "net": (377, 18, 10, 18), "record": (637, 42, 12, 42)}


def check(stage):
    image, text, symbols = read_test_image(stage, "packets")
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = ordered_modules(stage, image, text, symbols, (*EXPECTED, "pkttest"))

    sections, _ = read_object(modules["record"][0])
    state, = (s["data"] for s in sections if s and s["name"] == "_DATA")
    for release, (variant, _) in RELEASE_DEFINES.items():
        if variant == "sept":
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        verify_state(release, debug, state, modules["record"][1], symbols)
        for name, expected in EXPECTED.items():
            tails = TAILS.get(name, ())
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, partial=name == "net", tail_targets=tails)
            require(result == expected, f"Unexpected {name} coverage")
            size, records, calls, _ = result
            print(f"{release} {name}: {size} bytes, {records} native LE records, "
                  f"{calls} calls, tail jumps {len(tails)} MATCH")


if __name__ == "__main__":
    check_program("packets", __doc__, SOURCES, check, pins=PINS)
