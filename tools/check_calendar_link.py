"""Verify the native DOS calendar libraries in PowerSlave and Exhumed profiles."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_archive, check_program, ordered_modules, read_test_image
from wlink_verification import require


# WLIB extraction order. Values are instruction bytes, native CODE relocations and calls.
PROFILES = {
    "calendar": {
        "localtim": (94, 4, 5),
        "tzset": (721, 12, 14),
        "time": (45, 0, 2),
        "timeutil": (1067, 17, 10),
        "gmtime": (318, 3, 4),
        "asctime": (327, 7, 10),
    },
    "calend_e": {
        "localtim": (94, 4, 5),
        "tzset": (976, 31, 14),
        "time": (47, 0, 2),
        "gtctm": (195, 0, 0),
        "mktime": (340, 5, 4),
        "timeutil": (1095, 17, 10),
        "gmtime": (320, 3, 4),
        "asctime": (331, 7, 10),
    },
}


def check(stage, *, european=False):
    target = "calend_e" if european else "calendar"
    members = PROFILES[target]
    image, text, symbols = read_test_image(stage, target)
    check_archive(text, "rtcal_e.lib" if european else "rtcal.lib", members)
    order = ("timetest", *members)
    stems = {name: name[:6] + "_e" for name in order} if european else None
    modules = ordered_modules(stage, image, text, symbols, order, stems=stems)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        for name, (size, records, calls) in members.items():
            tails = ("jne __parse_tz_",) if name == "tzset" and not european else ()
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, tail_targets=tails)
            require(result == (size, records, calls, records), f"Unexpected {name} coverage")
            print(f"{release} {name}: {size} bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    sources = {target: (*(name + ".c" for name in members), "rttime.h")
               for target, members in PROFILES.items()}
    check_program("calendar", __doc__, sources, check,
                  variants={"calend_e": partial(check, european=True)})
