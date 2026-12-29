"""Named sound-resource pointers, including the exact cross-page LE pair."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "sound-files.json"


@dataclass(frozen=True)
class SoundFiles:
    offset: int
    body: bytes
    bindings: dict
    relocations: list


@lru_cache(maxsize=3)
def default_sound_files(release):
    return sound_files(release, json.loads(CATALOG.read_text(encoding="ascii")))


def sound_files(release, catalog=None):
    require(release in RELEASES, "Unknown sound-file release")
    if catalog is None:
        return default_sound_files(release)
    keys(catalog, ("format_version", "symbol", "slot_role", "targets", "segments", "releases"))
    keys(catalog["releases"], RELEASES)
    require((catalog["format_version"], catalog["symbol"], catalog["slot_role"]) ==
            (1, "_SoundFiles", "sound_name"), "Sound-file declaration differs")
    placement = catalog["releases"][release]
    keys(placement, ("offset", "size", "sha256"))
    origin = placement["offset"]
    require(type(origin) is int and 0 < origin < 65536, "Invalid sound-file origin")
    september = release == RELEASES[2]
    bindings = dict(CODE_ORG=origin, SOUND_FILES_SEPTEMBER=int(september))
    seen = set()
    for target in catalog["targets"]:
        keys(target, ("text", "symbol", "offsets"))
        text, name = target["text"], target["symbol"]
        require(re.fullmatch(r"[a-z0-9_]+", text) and name == "sound_file_" + text and name not in seen,
                "Invalid named sound target")
        seen.add(name)
        require(set(target["offsets"]) <= set(RELEASES), "Unknown sound target release")
        if release in target["offsets"]:
            value = target["offsets"][release]
            require(type(value) is int and 0 < value < 65536, "Invalid sound target offset")
            bindings[name] = value
    require(len(catalog["segments"]) == 4, "Sound-file variant segments differ")
    slots = []
    for index, segment in enumerate(catalog["segments"]):
        keys(segment, ("slots",) if index in (0, 2) else ("retail", "september"))
        fields = segment["slots"] if index in (0, 2) else segment["september" if september else "retail"]
        require(len(fields) == (51, 1, 24, 0 if september else 4)[index], "Sound-file segment count differs")
        slots.extend(fields)
    require(len(slots) == (76 if september else 80) and set(slots) == set(bindings) - {"CODE_ORG", "SOUND_FILES_SEPTEMBER"} and
            [i for i, name in enumerate(slots) if name == "sound_file_amb_ston"] == [23, 65] and
            slots[51] == ("sound_file_dr_alin1" if september else "sound_file_vatr_mov"), "Sound-file slot or alias inventory differs")
    body = b"".join(pack("<I", bindings[name]) for name in slots)
    require((len(body), sha256(body).hexdigest()) == (placement["size"], placement["sha256"]), "Sound-file bank failed independent pin")
    relocations = []
    for index, name in enumerate(slots):
        site = index * 4
        for page in range((origin + site) // 4096, (origin + site + 3) // 4096 + 1):
            relocations.append([site, 7, 0, 3, bindings[name], page])
    require(len(relocations) == (81 if release == RELEASES[0] else len(slots)), "Sound-file relocation page inventory differs")
    return SoundFiles(origin, body, bindings, relocations)


def verify_sound_files(span, row, code=None):
    model = sound_files(row.get("release"))
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == "sound_file_pointers.s" and origin == model.offset and
            span["size"] == len(model.body) and span.get("bindings") == model.bindings and
            row == dict(offset=0, size=len(model.body), kind="sound_file_pointers", release=row["release"]) and
            span.get("data_ranges") == [row] and (code is None or code == model.body), "Sound-file fields or placement differ")
    # Retain duplicate operands on distinct pages; the generic verifier checks
    # sorted unique page records and accepts only pages touched by each dword.
    require([item[:5] for item in span["relocations"]] == [item[:5] for item in model.relocations],
            "Sound-file bank needs every exact relocation, including both crossing records")
