"""Complete uncovered sound basenames, validated against their pointer slots."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from pointer_bank_data import RELEASES, keys, require
from sound_file_data import CATALOG as SOUND_CATALOG, sound_files

CATALOG = Path(__file__).resolve().parent / "inputs" / "sound-file-text.json"


@dataclass(frozen=True)
class SoundText:
    offset: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.offset, SOUND_TEXT_GROUP=self.selector)


@lru_cache(maxsize=3)
def default_groups(release):
    return sound_text(release, json.loads(CATALOG.read_text(encoding="ascii")))


def sound_text(release, catalog=None):
    require(release in RELEASES, "Unknown sound-text release")
    if catalog is None:
        return default_groups(release)
    keys(catalog, ("format_version", "snapshot", "manifest_sha256", "sound_files_catalog_sha256", "releases"))
    keys(catalog["releases"], RELEASES)
    # Catalog provenance uses the repository's LF text form on every platform.
    raw_catalog = SOUND_CATALOG.read_text(encoding="ascii").encode("ascii")
    require(catalog["format_version"] == 1 and sha256(raw_catalog).hexdigest() == catalog["sound_files_catalog_sha256"],
            "Sound text pointer-catalog provenance differs")
    bank = sound_files(release)
    source = json.loads(raw_catalog)
    targets = {row["symbol"]: (row["text"], row["offsets"][release]) for row in source["targets"] if release in row["offsets"]}
    groups, end, fields, selectors = [], 0, 0, set()
    keys(catalog["releases"][release], ("executable_sha256", "groups"))
    for group in catalog["releases"][release]["groups"]:
        keys(group, ("offset", "size", "sha256", "owner", "fields", "selector"))
        origin, selector = group["offset"], group["selector"]
        require(type(origin) is int and origin >= end and group["owner"] == "sound.c" and
                type(selector) is int and 0 <= selector < 5 and selector not in selectors, "Invalid sound-text group")
        selectors.add(selector)
        body = bytearray()
        for field in group["fields"]:
            keys(field, ("offset", "size", "text", "symbol", "owner", "sha256", "incoming"))
            at, text, symbol = field["offset"], field["text"], field["symbol"]
            require(symbol in targets and targets[symbol] == (text, at) and at == origin + len(body) and
                    field["owner"] == group["owner"], "Sound text lacks its named pointer target")
            expected = [dict(bank="_SoundFiles", slot=row[0] // 4, site=bank.offset + row[0],
                             kind=row[1], flags=row[2], target_object=row[3], page=row[5])
                        for row in bank.relocations if row[4] == at]
            require(expected and field["incoming"] == expected, "Sound text incoming slot records differ")
            encoded = text.encode("ascii") + b"\0"
            require((len(encoded), sha256(encoded).hexdigest()) == (field["size"], field["sha256"]), "Sound text field failed pin")
            body.extend(encoded)
            fields += 1
        require(body and (len(body), sha256(body).hexdigest()) == (group["size"], group["sha256"]), "Sound text group failed pin")
        groups.append(SoundText(origin, selector, bytes(body)))
        end = origin + len(body)
    require((len(groups), fields, sum(len(group.body) for group in groups)) ==
            ((5, 9, 54) if release == RELEASES[2] else (4, 8, 45)), "Sound text inventory differs")
    return tuple(groups)


def verify_sound_text(span, row, code=None):
    selector = row.get("group")
    group = next((group for group in sound_text(row.get("release")) if group.selector == selector), None)
    require(group is not None, "Unknown sound-text selector")
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == "sound_file_text.s" and origin == group.offset and
            span["size"] == len(group.body) and span.get("bindings") == group.bindings and
            row == dict(offset=0, size=len(group.body), kind="sound_file_text_literals", release=row["release"], group=selector) and
            span.get("data_ranges") == [row] and not span["relocations"] and
            (code is None or code == group.body), "Sound text fields or placement differ")
