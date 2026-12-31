"""Verify wasp spawning, queen body, head, eggs and tail in both flight programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("wasp.c", "queen.c", "flying.h", "actors.h", "build95.h", "sequence.h", "anims.h")


def check_queen_storage(debug, variant):
    """Both queen blocks are in the original DGROUP. The track order varies."""
    def symbol(name):
        return debug.symbol("queen.c", "_" + name, 3)

    pool, data = symbol("QueenList"), symbol("QueenCount")
    owner = module_at(debug, 3, pool, 1)
    extents = {fields for _, fields in address_ranges(debug.segments)}
    require({(owner, 3, pool, 664), (owner, 3, data, 108)} <= extents, "Wrong queen storage extents")
    require(all(symbol(name) == data + offset for name, offset in (
        ("ActionSeq", 2), ("HeadSeq", 46), ("EggSeq", 82), ("nQHead", 102),
    )), "Wrong queen sequence or tracking data")
    axes = {"us": "ZYX", "eu": "YXZ", "sept": "YZX"}[variant]
    cursor = pool
    for name, length in (
        ("QueenList", 32), ("QueenEgg", 10 * 16), ("QueenHead", 16), ("nEggFree", 10 * 2),
        *(("MoveQ" + axis, 25 * 4) for axis in axes), ("MoveQA", 25 * 2), ("MoveQS", 25 * 2),
        ("sTailSprite", 7 * 2), ("tailspr", 7 * 2), ("nEggsFree", 2), ("nHeadVel", 2),
        ("nVelShift", 2), ("QueenChan", 2),
    ):
        require(symbol(name) == cursor, f"Wrong original queen location for {name}")
        cursor += length
    require(cursor == pool + 664, "Wrong queen BSS extent")


def check_layout(symbols, debug, bss, variant):
    # The game has two module-local variables with the same debug name.
    wasp = debug.symbol("wasp.c", "_nVelShift", 3)
    pool = debug.symbol("wasp.c", "_WaspList", 3)
    owner = module_at(debug, 3, pool, 1)
    require(wasp == pool + 100 * 32 and any(
        fields == (owner, 3, pool, 100 * 32 + 4) for _, fields in address_ranges(debug.segments)
    ), "Wrong original wasp pool extent")
    head = debug.symbol("queen.c", "_nVelShift", 3)
    require(wasp != head and debug.symbol("wasp.c", "_nWaspCount", 3) == wasp + 2
            and debug.symbol("queen.c", "_nEggsFree", 3) == head - 4,
            "Wrong original flight controls")
    check_queen_storage(debug, variant)

    # Four private int counters precede nEggFree. The private short sprite
    # index immediately follows the sprite array.
    obj, base, size = bss
    require(obj == 2, "Wrong driver BSS object")
    cursor = base
    for name, length in (
        ("_QueenList", 32), ("_QueenEgg", 10 * 16), ("_sintable", 2048 * 2),
        ("_QueenHead", 16), ("_WaspList", 100 * 32), (None, 4 * 4), ("_nEggFree", 10 * 2),
        ("_MoveQY", 25 * 4), ("_MoveQX", 25 * 4), ("_MoveQZ", 25 * 4), ("_nQHead", 4),
        ("_MoveQS", 25 * 2), ("_tailspr", 7 * 2), ("_sprite", 14 * 43), (None, 2),
        ("_QueenChan", 2), ("_nEggsFree", 2), ("_waspVelShift", 2), ("_nHeadVel", 2),
        ("_headVelShift", 2), ("_QueenCount", 2), ("_nWaspCount", 2), ("_nCreaturesLeft", 2),
        ("_sector", 3 * 37),
    ):
        if name:
            require(symbols.get(name) == (obj, cursor), f"Wrong driver location for {name}")
        require(not any(other != name and seg == obj and cursor <= addr < cursor + length
                        for other, (seg, addr) in symbols.items()), f"Overlap at driver offset {cursor:#x}")
        cursor += length
    require(cursor == base + size, "Wrong flight driver BSS extent")


def check(stage, *, september=False):
    name = "flysept" if september else "flying"
    image, text, symbols = read_test_image(stage, name)
    stems = {"wasp": "wasp_s", "queen": "queen_s", "flytest": "flytes_s"} if september else None
    modules = ordered_modules(stage, image, text, symbols, ("wasp", "queen", "flytest"), stems=stems)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_layout(symbols, debug, modules["flytest"][1]["_BSS"], variant)
        info = loader_context(release)
        queen = (2763 if september else 2764, 203, 41, 203)
        for actor, expected in (("wasp", (820, 61, 9, 61)), ("queen", queen)):
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == expected, f"Unexpected {actor} coverage")
            size, records, calls, _ = coverage
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("flying", __doc__, SOURCES, check,
                  variants={"flysept": partial(check, september=True)})
