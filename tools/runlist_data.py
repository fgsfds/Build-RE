"""Named runlist code pointers and the separate signed recursion counter."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "runlist-data.json"


@dataclass(frozen=True)
class RunlistData:
    offset: int
    body: bytes
    bindings: dict
    relocations: list


@lru_cache(maxsize=6)
def default_runlist(release, counter):
    return runlist_data(release, counter, json.loads(CATALOG.read_text(encoding="ascii")))


def runlist_data(release, counter=False, catalog=None):
    require(release in RELEASES and type(counter) is bool, "Unknown runlist variant")
    if catalog is None:
        return default_runlist(release, counter)
    keys(catalog, ("format_version", "owner", "symbol", "slot_type", "slots", "retail_tail", "targets", "counter", "releases"))
    require((catalog["format_version"], catalog["owner"], catalog["symbol"], catalog["slot_type"]) ==
            (1, "runlist.c", "_funclist", "object1_code_pointer32"), "Runlist declaration differs")
    keys(catalog["releases"], RELEASES)
    placement = catalog["releases"][release]
    keys(placement, ("dispatch", "counter"))
    for row in placement.values():
        keys(row, ("offset", "size", "sha256"))
    slots = catalog["slots"]
    require(len(slots) == len(set(slots)) == 38 and catalog["retail_tail"] == "FuncSpark_" and
            all(re.fullmatch(r"Func[A-Za-z0-9]+_", name) for name in slots), "Runlist handler declarations differ")
    retail = release != RELEASES[2]
    entries = slots + ([catalog["retail_tail"]] if retail else [])
    targets, all_names = {}, set()
    require(len(catalog["targets"]) == 39, "Runlist target count differs")
    for target in catalog["targets"]:
        keys(target, ("symbol", "releases"))
        name = target["symbol"]
        require(name not in all_names and name in slots + [catalog["retail_tail"]] and
                set(target["releases"]) == (set(RELEASES[:2]) if name == "FuncSpark_" else set(RELEASES)), "Runlist target inventory differs")
        all_names.add(name)
        if release in target["releases"]:
            row = target["releases"][release]
            keys(row, ("code_offset", "flags"))
            require(type(row["code_offset"]) is int and 0 < row["code_offset"] < 0x100000 and row["flags"] in (0, 16), "Invalid runlist code target")
            targets[name] = row
    require(set(entries) == set(targets), "Runlist callback names differ")
    bank = placement["dispatch"]
    body = b"".join(pack("<I", targets[name]["code_offset"]) for name in entries)
    require((len(body), sha256(body).hexdigest()) == (bank["size"], bank["sha256"]), "Runlist pointers failed independent pin")
    origin = bank["offset"]
    require(type(origin) is int and origin > 0 and len(body) == (156 if retail else 152), "Runlist pointer extent differs")
    require(catalog["counter"] == dict(symbol="radial_recursion_count", size=2, type="int16", initializer=0, owner="runlist.c"),
            "Runlist counter declaration differs")
    scalar = placement["counter"]
    require(scalar["offset"] == origin + len(body) and (scalar["size"], scalar["sha256"]) ==
            (2, sha256(pack("<h", 0)).hexdigest()), "Runlist counter failed independent pin")
    if counter:
        return RunlistData(scalar["offset"], pack("<h", 0), dict(CODE_ORG=scalar["offset"]), [])
    bindings = dict(CODE_ORG=origin, RUNLIST_HAS_SPARK=int(retail), **{name: targets[name]["code_offset"] for name in entries})
    descriptors = [[4 * i, 7, targets[name]["flags"], 1, targets[name]["code_offset"], (origin + 4 * i) // 4096]
                   for i, name in enumerate(entries)]
    require(all(row[-1] == (origin + row[0] + 3) // 4096 == 6 for row in descriptors), "Runlist relocation pages differ")
    return RunlistData(origin, body, bindings, descriptors)


def verify_runlist_data(span, row, code=None):
    counter = row["kind"] == "runlist_radial_counter"
    model = runlist_data(row.get("release"), counter)
    source = "runlist_radial_counter.s" if counter else "runlist_function_pointers.s"
    kind = "runlist_radial_counter" if counter else "runlist_function_pointers"
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == source and origin == model.offset and
            span["size"] == len(model.body) and span.get("bindings") == model.bindings and
            row == dict(offset=0, size=len(model.body), kind=kind, release=row["release"]) and
            span.get("data_ranges") == [row] and (code is None or code == model.body), "Runlist data fields or placement differ")
    require([item[:5] for item in span["relocations"]] == [item[:5] for item in model.relocations], "Runlist needs its exact code-pointer relocations")
