"""Verify six enemy pools, roach movement and Set souls in the DOS programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, ordered_modules, read_test_image
from wlink_verification import require


# WLINK order, original pool capacity, retail CODE bytes, native LE records.
ACTORS = {
    "anubis": (80, 626, 49),
    "lion": (40, 548, 44),
    "rex": (50, 539, 43),
    "set": (10, 1380, 102),
    "scorp": (5, 553, 45),
    "roach": (100, 682, 51),
}
SOURCES = tuple(name + ".c" for name in ACTORS) + ("spawns.h", "actors.h", "sequence.h", "build95.h")
SEPTEMBER = {name: name + "_s" for name in ACTORS if name != "scorp"}


def check_original_pools(debug):
    ranges = list(address_ranges(debug.segments))
    for actor, (count, _, _) in ACTORS.items():
        source = actor + ".c"
        start = debug.symbol(source, "_" + actor.title() + "List", 3)
        stop = start + 16 * count
        owner = module_at(debug, 3, start, 1)
        # The lion's run handles precede its records. Three other actors
        # keep their channels after the pool. Scorp has two alignment bytes.
        first = start
        end = stop
        if actor == "lion":
            first -= count * 2
            require(debug.symbol(source, "_MoveHook", 3) == first, "Wrong lion hook base")
        elif actor in ("rex", "set", "scorp"):
            channel = "_" + actor.title() + "Chan"
            require(debug.symbol(source, channel, 3) == stop, f"Wrong {actor} channel base")
            end += count * 2
            if actor == "scorp":
                end += 2
        elif actor == "anubis":
            require(debug.symbol(source, "_globhiz", 3) == stop, "Wrong Anubis pool end")
            end += 4 * 4
        require(any(fields == (owner, 3, first, end - first) for _, fields in ranges),
                f"Wrong original {actor} storage extent")


def check_native_pools(symbols, bss):
    obj, base, size = bss
    require(obj == 2, "Wrong driver BSS object")
    lengths = {"_" + name.title() + "List": count * 16 for name, (count, _, _) in ACTORS.items()}
    for name in ("rex", "set", "scorp"):
        lengths["_" + name.title() + "Chan"] = ACTORS[name][0] * 2
    lengths["_MoveHook"] = ACTORS["lion"][0] * 2
    lengths.update({"_RunData": 25600 * 8, "_SeqOffsets": 64 * 2, "_sintable": 2048 * 2,
                    "_sprite": 4 * 43, "_sector": 3 * 37})
    for name, length in lengths.items():
        entry, start = symbols[name]
        require(entry == obj and base <= start and start + length <= base + size,
                f"{name} outside driver BSS")
        require(not any(other != name and seg == obj and start <= addr < start + length
                        for other, (seg, addr) in symbols.items()), f"Overlapping {name} in driver")


def check(stage, *, september=False):
    name = "spwnsept" if september else "spawns"
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, (*ACTORS, "spawntst"),
                              stems=SEPTEMBER if september else None)
    check_native_pools(symbols, modules["spawntst"][1]["_BSS"])
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_original_pools(debug)
        info = loader_context(release)
        for actor, (_, size, records) in ACTORS.items():
            if september and actor == "roach":
                size -= 2
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            calls = 22 if actor == "set" else 7
            require(coverage == (size, records, calls, records), f"Unexpected {actor} coverage")
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("spawns", __doc__, SOURCES, check, pins=STDIO,
                  variants={"spwnsept": partial(check, september=True)})
