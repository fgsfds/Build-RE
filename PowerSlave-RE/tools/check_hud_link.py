"""Verify the three HUD images, their WLINK operands and original status storage."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from check_scripts_link import PINS as SCRIPT_PINS
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("status.c", "build95.h", "cache1d.h", "player.h", "sequence.h",
           "status.h", "hud.h", "buildaux.h")
PINS = {key: SCRIPT_PINS[key] for key in ("H/string.h", "H/stdarg.h")}
PROFILES = {
    "us": ("hud", "status", "hudtest", 4588),
    "eu": ("hudeu", "status_e", "hudtes_e", 4591),
    "sept": ("hudsept", "status_s", "hudtes_s", 4586),
}


def check_storage(debug, variant):
    def symbol(name):
        return debug.symbol("status.c", "_" + name, 3)

    pool, data = symbol("StatusAnim"), symbol("key0pages")
    owner = module_at(debug, 3, pool, 1)
    extents = {row for _, row in address_ranges(debug.segments)}
    require({(owner, 3, pool, 660), (owner, 3, data, 256)} <= extents, "Wrong status storage extents")
    for name, offset in (("ammodelay", 28), ("ammopages", 30), ("message_timer", 82),
                         ("nAnimsFree", 190), ("airpages", 192), ("nItemSeqOffset", 194)):
        require(symbol(name) == data + offset, f"Wrong original initialized status field {name}")
    # WCC orders the middle sixteen BSS words differently between the releases.
    meters = {
        "us": ("nMagicLevel nMeterRange nItemSeq nHealthFrame nStatusSeqOffset nMagicFrames "
               "nItemFrames nFirstAnim nLastAnim nItemAltSeq nHealthLevel nItemFrame "
               "nMagicFrame statusx statusy nHealthFrames"),
        "eu": ("nMagicFrames nHealthLevel nMagicLevel nMeterRange nItemSeq nHealthFrame "
               "nStatusSeqOffset nItemFrames nFirstAnim nLastAnim nItemAltSeq nItemFrame "
               "nMagicFrame statusx statusy nHealthFrames"),
        "sept": ("nItemSeq nHealthFrame nStatusSeqOffset nMagicFrames nItemFrames nItemAltSeq "
                 "nHealthLevel nItemFrame nMagicLevel nMagicFrame statusx statusy nMeterRange "
                 "nHealthFrames nFirstAnim nLastAnim"),
    }
    pages = "airframe selectpages selectframe selectnum selectnew selectmode nMaskY barpages textpages"
    cursor = pool
    for name, size in (
        ("StatusAnim", 50 * 8), ("message_text", 80), ("magicperline", 4), ("airperline", 4),
        ("healthperline", 4), ("nAirFrames", 4), ("nCounter", 4), ("nCounterDest", 4),
        ("StatusAnimsFree", 50), ("StatusAnimFlags", 50), ("nDigit", 3 * 2),
        *((name, 2) for name in (meters[variant] + " " + pages).split()),
    ):
        require(symbol(name) == cursor, f"Wrong original status location for {name}")
        cursor += size
    require(cursor == pool + 660, "Wrong original status BSS size")


def check_driver(symbols, parts):
    """Locate all public storage without assigning names to private counters."""
    obj, base, size = parts["_BSS"]
    require(obj == 2, "Wrong HUD driver BSS object")
    flags = (
        "nViewTop nSnakeCam nTotalPlayers bFullScreen lastfps nViewBottom nViewRight bCoordinates "
        "bHolly nViewLeft inita nHealthFrame nMaskY nScreenHeight nMagicFrames barpages textpages "
        "message_timer nItemFrames nItemAltSeq nItemFrame nMagicFrame statusx statusy bHiRes "
        "screensize nScreenWidth nHealthFrames nItemSeq nStatusSeqOffset airpages ammodelay "
        "ammopages nFirstAnim nLastAnim nHealthLevel nMagicLevel nMeterRange numpages nAnimsFree airframe"
    )
    expected = {}
    cursor = base
    for name, width in (
        ("nPlayerScore", 16), ("nPlayerLives", 16), ("nPlayerItem", 16), ("nItemMagic", 16),
        ("message_text", 80), ("tilesizy", 32), ("startdmost", 24), ("statusmask", 24),
        ("StatusAnim", 50 * 8), ("PlayerList", 8 * 64), ("SeqSize", 256 * 2), (None, 7 * 4),
        ("nNetPlayerCount", 4), ("nNetTime", 4), ("totalclock", 4), ("totalmoves", 4), (None, 4),
        ("nLocalPlayer", 4), ("nCounter", 4), ("magicperline", 4), ("airperline", 4),
        ("nCounterDest", 4), ("healthperline", 4), ("nAirFrames", 4), ("nDigit", 6),
        ("StatusAnimsFree", 50), ("StatusAnimFlags", 50), ("nItemSeqOffset", 62), ("SeqOffsets", 54),
        *((name, 2) for name in flags.split()), ("sprite", 3 * 43),
    ):
        if name:
            expected["_" + name] = cursor
        cursor += width
    require(cursor == base + size, "Wrong HUD driver BSS extent")
    actual = {name: addr for name, (seg, addr) in symbols.items() if seg == obj and base <= addr < cursor}
    require(actual == expected, "Wrong HUD driver BSS layout")
    obj, at, size = parts["_DATA"]
    require(obj == 2 and size == 3 and symbols.get("_sHollyStr") == (obj, at),
            "Wrong HUD driver message storage")


def check(stage, *, variant="us"):
    name, status, driver, size = PROFILES[variant]
    release, = (key for key, (tag, _) in RELEASE_DEFINES.items() if tag == variant)
    image, text, symbols = read_test_image(stage, name)
    modules = ordered_modules(stage, image, text, symbols, ("status", "hudtest"),
                              stems={"status": status, "hudtest": driver})
    debug = restored_debug(release)
    check_storage(debug, variant)
    check_driver(symbols, modules["hudtest"][1])
    parts = modules["status"][1]
    require(tuple(parts[key][2] for key in ("CONST", "CONST2", "_DATA", ("_BSS", 0))) == (110, 0, 0, 0),
            "Wrong HUD compiler storage")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    unit = next(u for u in load_manifest()["units"] if u["name"] == "status")
    records = 320 if variant == "eu" else 321
    result = verify_module(image, symbols, *modules["status"], unit, release,
                           loader_context(release), spans[release], debug)
    require(result == (size, records, 62, records), f"Unexpected HUD coverage {result}")
    print(f"{release} HUD: {size} bytes, {records} native LE records and 62 calls MATCH")


if __name__ == "__main__":
    check_program("hud", __doc__, SOURCES, check, pins=PINS,
                  variants={"hudeu": partial(check, variant="eu"),
                            "hudsept": partial(check, variant="sept")})
