"""Check the sequence renderer and angle routines in a standalone DOS program."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("sequence.c", "trigdat.c", "sequence.h", "trigdat.h", "sound.h", "build95.h")
EXPECTED = {"sequence": (2604, 181, 16, 181), "trigdat": (518, 8, 2, 8)}


def check_original_storage(debug, players):
    """The eye array doubles in September. All sprites keep their packed stride."""
    for owner, first, following, size in (
        ("engine.c", "_sprite", "_sintable", 4096 * 43),
        ("engine.c", "_tsprite", "_sector", 1024 * 43),
        ("engine.c", "_sector", "_mirthoriz", 1024 * 37),
        ("engine.c", "_tilesizx", "_tilesizy", 4096 * 2),
        ("player.c", "_eyelevel", "_nNetStartSprite", players * 2),
        ("input.c", "_nLocalPlayer", "_nNetPlayerCount", 4),
        ("view.c", "_nCamerax", "_nCameray", 4),
    ):
        start = debug.symbol(owner, first, 3)
        require(debug.symbol(owner, following, 3) == start + size, f"Wrong {first} extent")


def check_driver_storage(symbols, bss):
    obj, base, size = bss
    require(obj == 2, "Wrong frame driver BSS object")
    arrays = {
        "_tsprite": 6 * 43, "_sprite": 3 * 43, "_sector": 2 * 37, "_eyelevel": 4,
        "_tilesizx": 160, "_SeqBase": 160, "_FrameBase": 160, "_FrameSize": 160,
        "_FrameFlag": 160, "_ChunkFlag": 160, "_ChunkXpos": 160, "_ChunkYpos": 160,
        "_ChunkPict": 160, "_spritesortcnt": 4, "_nLocalPlayer": 4, "_nNetPlayerCount": 4,
        "_nCamerax": 4, "_nCameray": 4, "_initz": 4, "_nShadowPic": 2, "_nShadowWidth": 2,
    }
    for name, length in arrays.items():
        entry, start = symbols.get(name, (None, None))
        require(entry == obj and base <= start and start + length <= base + size,
                f"{name} outside driver BSS")
        require(not any(other != name and seg == obj and start <= addr < start + length
                        for other, (seg, addr) in symbols.items()), f"Overlapping {name} in driver")


def check(stage):
    image, text, symbols = read_test_image(stage, "frames")
    modules = ordered_modules(stage, image, text, symbols, (*EXPECTED, "sqtest"))
    check_driver_storage(symbols, modules["sqtest"][1]["_BSS"])
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release in RELEASE_DEFINES:
        debug = restored_debug(release)
        check_original_storage(debug, 16 if RELEASE_DEFINES[release][0] == "sept" else 8)
        info = {"loader": loader_records(release)}
        for name, expected in EXPECTED.items():
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, partial=name == "sequence")
            require(result == expected, f"Unexpected {name} coverage")
            size, records, calls, _ = result
            print(f"{release} {name}: {size} bytes, {records} native LE records, {calls} calls MATCH")


if __name__ == "__main__":
    check_program("frames", __doc__, SOURCES, check)
