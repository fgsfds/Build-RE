"""Check the spider, rat and lava DOS objects against all three games."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


# WLINK order, retail / September CODE bytes, native LE records, direct calls.
MODULES = {"spider": (520, 520, 42, 7), "rat": (1037, 1037, 69, 14), "lavadude": (1238, 1232, 88, 25)}
SOURCES = tuple(name + ".c" for name in MODULES) + ("creature.h", "actors.h", "build95.h", "sequence.h")
SEPTEMBER = {"spider": "spider_s", "rat": "rat_s", "lavadude": "lava_s", "crtest": "crtest_s"}


def check_original_storage(debug):
    ranges = {fields for _, fields in address_ranges(debug.segments)}

    def block(source, name, size):
        start = debug.symbol(source, name, 3)
        owner = module_at(debug, 3, start, 1)
        require((owner, 3, start, size) in ranges, f"Wrong {name} block extent")
        return start

    block("spider.c", "_SpiderList", 100 * 16)
    block("lavadude.c", "_LavaList", 20 * 16)
    lava = block("lavadude.c", "_LavaSprite", 4 + 9 * 4)
    require(debug.symbol("lavadude.c", "_LavaCount", 3) == lava + 2
            and debug.symbol("lavadude.c", "_ActionSeq", 3) == lava + 4, "Wrong lava action table")
    rat = block("rat.c", "_RatList", 808)
    for i, name in enumerate(("_nMinChunk", "_nPlayerPic", "_nRatCount", "_nMaxChunk")):
        require(debug.symbol("rat.c", name, 3) == rat + 800 + 2 * i, f"Wrong {name} location")

    body = debug.symbol("move.c", "_nBodySprite", 3)
    chunk = debug.symbol("move.c", "_nChunkSprite", 3)
    # The EU linker puts a four-byte FIFO index between the two lists.
    end = body + 50 * 2
    if chunk != end:
        require(debug.symbol("move.c", "_movefifopos", 3) == end and chunk == end + 4,
                "Wrong body list extent")
    require(debug.symbol("move.c", "_nCurBodyGunNum", 3) == chunk + 75 * 2, "Wrong chunk list extent")


def check_driver_storage(symbols, bss):
    obj, base, size = bss
    require(obj == 2, "Wrong driver BSS object")
    arrays = {"_SpiderList": 1600, "_RatList": 800, "_LavaList": 320, "_ActionSeq": 36,
              "_nBodySprite": 100,
              "_nChunkSprite": 150, "_sintable": 4096, "_RunData": 204800, "_SeqOffsets": 128,
              "_sprite": 12 * 43, "_sector": 4 * 37}
    for name, length in arrays.items():
        entry, start = symbols[name]
        require(entry == obj and base <= start and start + length <= base + size,
                f"{name} outside driver BSS")
        require(not any(other != name and seg == obj and start <= addr < start + length
                        for other, (seg, addr) in symbols.items()), f"Overlapping {name} in driver")


def check(stage, *, september=False):
    name = "crsept" if september else "creature"
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, (*MODULES, "crtest"),
                              stems=SEPTEMBER if september else None)
    check_driver_storage(symbols, modules["crtest"][1]["_BSS"])
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_original_storage(debug)
        info = loader_context(release)
        for module, (retail, early, records, calls) in MODULES.items():
            size = early if september else retail
            coverage = verify_module(image, symbols, *modules[module], units[module], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == (size, records, calls, records), f"Unexpected {module} coverage")
            print(f"{release} {module}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("creature", __doc__, SOURCES, check, variants={"crsept": partial(check, september=True)})
