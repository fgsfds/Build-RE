"""Verify wasp flight, queen head flight and the queen's egg pool in one DOS program."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("wasp.c", "queen.c", "flying.h", "build95.h")


def check_layout(symbols, debug):
    # The game has two module-local variables with the same debug name.
    wasp = debug.symbol("wasp.c", "_nVelShift", 3)
    head = debug.symbol("queen.c", "_nVelShift", 3)
    require(wasp != head and debug.symbol("wasp.c", "_nWaspCount", 3) == wasp + 2
            and debug.symbol("queen.c", "_nEggsFree", 3) == head - 4,
            "Wrong original flight controls")
    require(debug.symbol("queen.c", "_QueenHead", 3) == debug.symbol("queen.c", "_QueenEgg", 3) + 10 * 16,
            "Wrong original egg pool extent")
    obj, eggs = symbols["_QueenEgg"]
    require(obj == 2 and symbols["_sintable"] == (2, eggs + 10 * 16)
            and symbols["_nEggFree"] == (2, eggs + 10 * 16 + 2048 * 2),
            "Wrong linked egg pool or sine table extent")
    obj, count = symbols["_nEggsFree"]
    require(obj == 2 and symbols["_waspVelShift"] == (2, count + 2)
            and symbols["_headVelShift"] == (2, count + 4),
            "Wrong linked flight controls")


def check(stage):
    image, text, symbols = read_test_image(stage, "flying")
    modules = ordered_modules(stage, image, text, symbols, ("wasp", "queen", "flytest"))
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release in RELEASE_DEFINES:
        debug = restored_debug(release)
        check_layout(symbols, debug)
        info = loader_context(release)
        for actor, expected in (("wasp", (172, 12, 0, 12)), ("queen", (306, 19, 1, 19))):
            coverage = verify_module(image, symbols, *modules[actor], units[actor], release, info,
                                     spans[release], debug, partial=True)
            require(coverage == expected, f"Unexpected {actor} coverage")
            size, records, calls, _ = coverage
            print(f"{release} {actor}: {size} instruction bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("flying", __doc__, SOURCES, check)
