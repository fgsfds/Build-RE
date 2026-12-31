"""Verify wasp spawns, queen eggs and movement in one DOS program."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("wasp.c", "queen.c", "flying.h", "actors.h", "build95.h")


def check_layout(symbols, debug, bss):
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
    require(debug.symbol("queen.c", "_QueenHead", 3) == debug.symbol("queen.c", "_QueenEgg", 3) + 10 * 16,
            "Wrong original egg pool extent")

    # Watcom places three private int counters before nEggFree, an int
    # egg counter before sprite and the current sprite index after it.
    obj, base, size = bss
    require(obj == 2, "Wrong driver BSS object")
    cursor = base
    for name, length in (
        ("_QueenEgg", 10 * 16), ("_sintable", 2048 * 2), ("_WaspList", 100 * 32),
        (None, 3 * 4), ("_nEggFree", 10 * 2), (None, 4), ("_sprite", 4 * 43),
        (None, 2), ("_nEggsFree", 2), ("_waspVelShift", 2), ("_headVelShift", 2),
        ("_QueenCount", 2), ("_nWaspCount", 2), ("_nCreaturesLeft", 2), ("_sector", 3 * 37),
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
    modules = ordered_modules(stage, image, text, symbols, ("wasp", "queen", "flytest"),
                              stems={"wasp": "wasp_s"} if september else None)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        check_layout(symbols, debug, modules["flytest"][1]["_BSS"])
        info = loader_context(release)
        for actor, expected in (("wasp", (820, 61, 9, 61)), ("queen", (397, 25, 1, 25))):
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == expected, f"Unexpected {actor} coverage")
            size, records, calls, _ = coverage
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("flying", __doc__, SOURCES, check,
                  variants={"flysept": partial(check, september=True)})
