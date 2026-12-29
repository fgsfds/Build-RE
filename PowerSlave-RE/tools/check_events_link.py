"""Verify the retail and September switch and run-list programs linked by WLINK."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, read_test_image
from wlink_verification import contributions, require, verify_layout, verify_object


SOURCES = ("runlist.c", "switch.c", "build95.h", "player.h", "channel.h",
           "status.h", "runlist.h", "switch.h", "sound.h")
PINS = {"H/stdarg.h": "ddc782c553543ad86ac7bdca6d4270f34ccb989871cd7c6832d8bab87df817fc"}


def check(stage, *, september=False):
    target = "evsept" if september else "events"
    image, text, symbols = read_test_image(stage, target)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = {}
    for name in ("runlist", "switch", "evtest"):
        stem = name[:6] + "_s" if september else name
        blob = (stage / f"{stem}.obj").read_bytes()
        parts = contributions(text, name + ".c")
        verify_object(image, symbols, parts, blob)
        modules[name] = blob, parts
    switches = modules["switch"][1]
    obj, at, size = modules["runlist"][1]["_TEXT"]
    require(switches["_TEXT"][:2] == (obj, at + size), "Unexpected run-list boundary")

    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        verify_layout(debug, symbols, "switch.c", switches["_DATA"],
                      [("_LinkCount", 2), ("_SwitchCount", 2)])
        verify_layout(debug, symbols, "switch.c", switches["_BSS"],
                      [("_SwitchData", 32768), ("_LinkMap", 8192)])
        run = verify_module(image, symbols, *modules["runlist"], units["runlist"],
                            release, info, spans[release], debug, partial=True)
        switch = verify_module(image, symbols, *modules["switch"], units["switch"],
                               release, info, spans[release], debug)
        require(run == ((1731, 107, 36, 134) if september else (1696, 105, 34, 132)),
                "Run-list coverage differs")
        # September has one absolute operand that straddles an LE page.
        require(switch == ((2709, 168, 29, 168) if september else (2890, 178, 37, 178)),
                "Switch coverage differs")
        size, credited, calls, records = map(sum, zip(run, switch))
        print(f"{release}: {size} instruction bytes, {credited} credited LE records, "
              f"{calls} calls and {records} native text relocations checked")


if __name__ == "__main__":
    check_program("events", __doc__, SOURCES, check, pins=PINS,
                  variants={"evsept": partial(check, september=True)})
