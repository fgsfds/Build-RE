"""Published PCExhumed item initializers with verified DOS signed-word layout.

Provenance and license: docs/ITEM-DATA.md and docs/ITEM-DATA-NOTICE.txt.
"""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "item-data.json"
SHA256 = "16994ada2cad97049f644841705f73b742e040586179ab4ee110dedf2e6b6111"
ORIGINS = dict(zip(RELEASES, (0xa420, 0xa358, 0xa620)))
RANGES = [dict(offset=0, size=240, kind="item_animation_info"), dict(offset=240, size=16, kind="item_magic_costs")]
COST_NAMES = ("heart_magic_cost", "scarab_magic_cost", "torch_magic_cost", "hand_magic_cost",
              "eye_magic_cost", "mask_magic_cost", "item_magic_cost_6", "item_magic_cost_7")


@lru_cache(maxsize=1)
def default_data():
    return item_data(json.loads(CATALOG.read_text(encoding="ascii")))


def item_data(catalog=None):
    if catalog is None:
        return default_data()
    keys(catalog, ("format_version", "upstream", "animation", "magic", "releases"))
    require(catalog["format_version"] == 1 and catalog["upstream"] == {
        "commit": "497385d64b97f4fd13b6efb3929df0f2ab3adc87",
        "blob": "ea1f1fec7caa516e1e6f65ea7c64fef324bd0db7",
        "path": "source/exhumed/src/items.cpp",
        "excerpt_sha256": "17be6054e2eb81535661c199f093fc1a145799a828e482d954d7778fc4f334af",
        "license": "GPL-2.0-only"}, "Item source provenance differs")
    animation = catalog["animation"]
    keys(animation, ("symbol", "stride", "fields", "rows"))
    require(animation["symbol"] == "_nItemAnimInfo" and animation["stride"] == 4 and animation["fields"] ==
            [dict(type="int16", offset=0, role="sequence"), dict(type="int16", offset=2, role="sprite_repeat")] and
            len(animation["rows"]) == 60, "Item animation declaration differs")
    body = bytearray()
    for index, row in enumerate(animation["rows"]):
        keys(row, ("sprite_status", "sequence", "repeat"))
        require(type(row["sprite_status"]) is int and row["sprite_status"] == 906 + index and
                all(type(row[key]) is int and -32768 <= row[key] < 32768 for key in ("sequence", "repeat")),
                "Item animation index or signed width differs")
        body.extend(pack("<hh", row["sequence"], row["repeat"]))
    magic = catalog["magic"]
    keys(magic, ("symbol", "type", "entries"))
    require((magic["symbol"], magic["type"], len(magic["entries"])) == ("_nItemMagic", "int16", 8), "Item magic declaration differs")
    for index, row in enumerate(magic["entries"]):
        keys(row, ("index", "symbol", "cost"))
        require(type(row["index"]) is int and row["index"] == index and row["symbol"] == COST_NAMES[index] and
                type(row["cost"]) is int and -32768 <= row["cost"] < 32768, "Item magic index or signed width differs")
        body.extend(pack("<h", row["cost"]))
    require((len(body), sha256(body).hexdigest()) == (256, SHA256), "Item fields failed independent span pin")
    keys(catalog["releases"], RELEASES)
    for release, origin in ORIGINS.items():
        placement = catalog["releases"][release]
        keys(placement, ("offset", "size", "sha256", "fields"))
        require((placement["offset"], placement["size"], placement["sha256"]) == (origin, 256, SHA256) and
                len(placement["fields"]) == 2, "Item contribution placement differs")
        for field, symbol, offset, size in zip(placement["fields"], ("_nItemAnimInfo", "_nItemMagic"), (0, 240), (240, 16)):
            require(field == dict(symbol=symbol, offset=origin + offset, size=size,
                                  sha256=sha256(body[offset:offset + size]).hexdigest()), "Item field extent or pin differs")
    return bytes(body)


def verify_item_fields(span, row, code=None):
    origin = span.get("object_relative_offset", span["offset"])
    body = item_data()
    require(span.get("object") == 3 and span["source"] == "item_data.s" and origin in ORIGINS.values() and
            span["size"] == len(body) and span.get("bindings") == {"CODE_ORG": origin} and
            span.get("data_ranges") == RANGES and row in RANGES and not span["relocations"] and
            (code is None or code == body), "Item fields or placement differ from their typed declaration")
