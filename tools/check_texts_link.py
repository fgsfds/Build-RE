"""Check the PowerSlave and Exhumed text runtime in two native DOS/4G programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_archive, check_program, ordered_modules, read_test_image
from wlink_verification import require


# WLINK extraction order. The two sizes exclude each formatter's digit table.
# The last two columns are native CODE relocation records and calls.
MEMBERS = {
    "atoi": (87, 109, 2, 0),
    "atol": (87, 109, 2, 0),
    "itoa": (101, 101, 1, 1),
    "ltoa": (100, 101, 1, 1),
    "stricmp": (57, 71, 0, 0),
    "strlen": (25, 25, 0, 0),
    "strncmp": (41, 41, 0, 0),
    "strncpy": (37, 37, 0, 0),
    "bits": (62, 62, 1, 1),
    "strtok": (149, 149, 5, 1),
}


def check(stage, *, european=False):
    target = "texts_e" if european else "texts"
    image, text, symbols = read_test_image(stage, target)
    check_archive(text, "rttext_e.lib" if european else "rttext.lib", MEMBERS)
    order = ("texttest", *MEMBERS)
    stems = {n: n[:6] + "_e" for n in ("atoi", "atol", "ltoa", "stricmp")} if european else None
    modules = ordered_modules(stage, image, text, symbols, order, stems=stems)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        for name, (ps, eu, records, calls) in MEMBERS.items():
            size = eu if european else ps
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug)
            require(result == (size, records, calls, records), f"Unexpected {name} coverage")
            print(f"{release} {name}: {size} bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    sources = (*(name + ".c" for name in MEMBERS), "rtparse.h", "rtdigits.h")
    check_program("texts", __doc__, sources, check, variants={"texts_e": partial(check, european=True)})
