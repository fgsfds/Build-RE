"""Verify the native DOS calendar libraries in PowerSlave and Exhumed profiles."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_archive, check_program, ordered_modules, read_test_image
from wlink_verification import require


# In extraction order, with PowerSlave and Exhumed sizes, calls and native records.
MEMBERS = {
    "localtim": ((94, 94), 5, 4),
    "timeutil": ((1067, 1095), 10, 17),
    "gmtime": ((318, 320), 4, 3),
    "asctime": ((327, 331), 10, 7),
}
SOURCES = (*(name + ".c" for name in MEMBERS), "rttime.h")


def check(stage, *, european=False):
    target = "calend_e" if european else "calendar"
    image, text, symbols = read_test_image(stage, target)
    check_archive(text, "rtcal_e.lib" if european else "rtcal.lib", MEMBERS)
    stems = {name: name[:6] + "_e" for name in MEMBERS} if european else None
    modules = ordered_modules(stage, image, text, symbols, ("timetest", *MEMBERS), stems=stems)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        for name, (sizes, calls, records) in MEMBERS.items():
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug)
            size = sizes[european]
            require(result == (size, records, calls, records), f"Unexpected {name} coverage")
            print(f"{release} {name}: {size} bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("calendar", __doc__, SOURCES, check,
                  variants={"calend_e": partial(check, european=True)})
