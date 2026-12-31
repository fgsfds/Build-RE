"""Verify mummy and fish behavior in the retail and September DOS programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("mummy.c", "fish.c", "actors.h", "build95.h", "buildaux.h", "anims.h", "sequence.h")
SEPTEMBER = {"mummy": "mummy_s", "fish": "fish_s", "acttest": "acttes_s"}


def check_pools(symbols, debug, bss):
    # The fish pool follows the chunk stack. The mummy pool owns its BSS
    # contribution. In the test driver the two arrays are adjacent.
    base = debug.symbol("mummy.c", "_MummyList", 3)
    owner = module_at(debug, 3, base, 1)
    require(any(module == owner and obj == 3 and start == base and size == 150 * 16
                for _, (module, obj, start, size) in address_ranges(debug.segments)),
            "Wrong original mummy pool extent")
    fish = debug.symbol("fish.c", "_FishList", 3)
    free = debug.symbol("fish.c", "_nFreeChunk", 3)
    require(free == debug.symbol("fish.c", "_FishChunk", 3) + 128 * 8
            and fish == free + 128 * 4
            and debug.symbol("fish.c", "_nChunksFree", 3) == fish + 128 * 16,
            "Wrong original fish pool boundaries")
    # The isolated driver keeps the chunk stack before the limb pool.
    # Its sequence lengths now sit between the mummy and sprite arrays.
    obj, base, length = bss
    _, start = symbols["_nFreeChunk"]
    require(obj == 2 and base <= start, "Wrong actor driver BSS")
    for name, size in (("_nFreeChunk", 128 * 4), ("_FishChunk", 128 * 8),
                       ("_FishList", 128 * 16), ("_MummyList", 150 * 16),
                       ("_SeqSize", 64 * 2), ("_sprite", 8 * 43),
                       ("_SeqOffsets", 20 * 2), ("_RunData", 25600 * 8)):
        require(symbols[name] == (obj, start) and start + size <= base + length,
                f"Wrong linked extent for {name}")
        require(not any(other != name and seg == obj and start <= addr < start + size
                        for other, (seg, addr) in symbols.items()), f"Overlap in {name}")
        start += size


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
        check_pools(symbols, debug, modules["acttest"][1]["_BSS"])
        info = loader_context(release)
        for actor, expected in (("mummy", (813, 51, 8, 51)),
                                ("fish", (1639 if september else 1641, 82, 35, 82))):
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == expected, f"Unexpected {actor} coverage")
            size, records, calls, _ = coverage
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("actors", __doc__, SOURCES, check, variants={"actsept": partial(check, september=True)})
