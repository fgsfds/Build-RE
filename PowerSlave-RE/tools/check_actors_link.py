"""Verify mummy and fish spawning in the retail and September DOS programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("mummy.c", "fish.c", "actors.h", "build95.h", "buildaux.h", "anims.h", "sequence.h")
SEPTEMBER = {"mummy": "mummy_s", "fish": "fish_s", "acttest": "acttes_s"}


def check_pools(symbols, debug):
    # The fish pool follows the chunk stack. The mummy pool owns its BSS
    # contribution. In the test driver the two arrays are adjacent.
    base = debug.symbol("mummy.c", "_MummyList", 3)
    owner = module_at(debug, 3, base, 1)
    require(any(module == owner and obj == 3 and start == base and size == 150 * 16
                for _, (module, obj, start, size) in address_ranges(debug.segments)),
            "Wrong original mummy pool extent")
    fish = debug.symbol("fish.c", "_FishList", 3)
    require(fish == debug.symbol("fish.c", "_nFreeChunk", 3) + 128 * 4
            and debug.symbol("fish.c", "_nChunksFree", 3) == fish + 128 * 16,
            "Wrong original fish pool boundaries")
    obj, start = symbols["_FishList"]
    require(obj == 2 and symbols["_MummyList"] == (2, start + 128 * 16)
            and symbols["_sprite"] == (2, start + (128 + 150) * 16),
            "Wrong linked actor pool boundaries")


def check(stage, *, september=False):
    name = "actsept" if september else "actors"
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, ("mummy", "fish", "acttest"),
                              stems=SEPTEMBER if september else None)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_pools(symbols, debug)
        info = loader_context(release)
        for actor, expected in (("mummy", (530, 44, 7, 44)), ("fish", (788 if september else 789, 56, 13, 56))):
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == expected, f"Unexpected {actor} coverage")
            size, records, calls, _ = coverage
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("actors", __doc__, SOURCES, check, variants={"actsept": partial(check, september=True)})
