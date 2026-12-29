"""Verify the complete grenade module in retail and September DOS test programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("grenade.c", "grenade.h", "build95.h", "anims.h", "player.h", "sequence.h", "sound.h")
SEPTEMBER = {"grenade": "grenad_s", "grentest": "grente_s"}


def check_original_storage(debug, players):
    ranges = {fields for _, fields in address_ranges(debug.segments)}
    start = debug.symbol("grenade.c", "_GrenadeList", 3)
    owner = module_at(debug, 3, start, 1)
    counter = debug.symbol("grenade.c", "_nGrenadeCount", 3)
    require((owner, 3, counter, 4) in ranges, "Wrong initialized grenade counter")
    offset = start
    for name, size in (("_GrenadeList", 50 * 32), ("_nPlayerGrenade", players * 2),
                       ("_GrenadeFree", 50 * 2), ("_nGrenadesFree", 4), ("_nGrenadePlayer", 50 * 2)):
        require(debug.symbol("grenade.c", name, 3) == offset, f"Moved {name} in grenade.c")
        offset += size
    require((owner, 3, start, offset - start) in ranges, "Wrong original grenade BSS extent")

    # The view, power-up and velocity arrays grow with the player lookup.
    addresses = sorted({addr for addr, seg, *_ in debug.globals if seg == 3})
    for name, width in (("_nPlayerViewSect", 2), ("_nPlayerDouble", 2), ("_totalvel", 4)):
        address = debug.symbol("player.c", name, 3)
        require(addresses[addresses.index(address) + 1] == address + players * width,
                f"Wrong player array extent for {name}")


def check_driver_storage(symbols, bss, players):
    obj, base, size = bss
    require(obj == 2, "Wrong grenade test BSS object")
    lengths = {"_GrenadeList": 1600, "_GrenadeFree": 100, "_nGrenadePlayer": 100,
               "_nPlayerGrenade": 2 * players, "_nPlayerDouble": 2 * players,
               "_nPlayerViewSect": 2 * players, "_totalvel": 4 * players, "_PlayerList": 64 * players,
               "_BulletInfo": 192, "_sprite": 52 * 43, "_RunData": 25600 * 8, "_sintable": 4096}
    for name, length in lengths.items():
        entry, start = symbols[name]
        require(entry == obj and base <= start and start + length <= base + size,
                f"{name} outside driver BSS")
        require(not any(other != name and seg == obj and start <= addr < start + length
                        for other, (seg, addr) in symbols.items()), f"Overlapping {name} in driver")


def check(stage, *, september=False):
    name = "grensept" if september else "grenades"
    players = 16 if september else 8
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, ("grenade", "grentest"),
                              stems=SEPTEMBER if september else None)
    check_driver_storage(symbols, modules["grentest"][1]["_BSS"], players)
    unit = next(u for u in load_manifest()["units"] if u["name"] == "grenade")
    require("functions" not in unit and unit.get("verify_literal_order"), "Expected complete grenade module")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_original_storage(debug, players)
        coverage = verify_module(image, symbols, *modules["grenade"], unit, release, loader_context(release),
                                 spans[release], debug)
        size = 2839 if september else 2840
        require(coverage == (size, 196, 40, 196), "Unexpected grenade module coverage")
        print(f"{release} grenade: {size} instruction bytes, 196 native LE records, 40 calls MATCH")


if __name__ == "__main__":
    check_program("grenades", __doc__, SOURCES, check, pins=STDIO,
                  variants={"grensept": partial(check, september=True)})
