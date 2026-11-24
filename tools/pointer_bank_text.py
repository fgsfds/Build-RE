"""Complete ASCIIZ fields proven by the restored config and sequence banks."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from pointer_bank_data import RELEASES, keys, pointer_bank, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "pointer-bank-text.json"


@dataclass(frozen=True)
class TextGroup:
    offset: int
    selector: int
    body: bytes
    owner: str

    @property
    def bindings(self):
        return dict(CODE_ORG=self.offset, POINTER_TEXT_GROUP=self.selector)


@lru_cache(maxsize=3)
def default_groups(release):
    return text_groups(release, json.loads(CATALOG.read_text(encoding="ascii")))


def text_groups(release, catalog=None):
    require(release in RELEASES, "Unknown pointer text release")
    if catalog is None:
        return default_groups(release)
    keys(catalog, ("format_version", "source_manifest_sha256", "releases"))
    require(catalog["format_version"] == 1 and set(catalog["releases"]) == set(RELEASES), "Invalid pointer text catalog")
    config, sequence = pointer_bank("config", release), pointer_bank("sequence", release)
    targets, incoming = config.targets | sequence.targets, config.incoming | sequence.incoming
    groups, end, field_count, selectors = [], 0, 0, set()
    keys(catalog["releases"][release], ("executable_sha256", "groups"))
    for group in catalog["releases"][release]["groups"]:
        keys(group, ("offset", "size", "owner", "sha256", "fields", "selector"))
        origin, owner, selector = group["offset"], group["owner"], group["selector"]
        require(type(origin) is int and origin >= end and owner in ("config.c", "sequence.c") and
                type(selector) is int and 0 <= selector < 22 and selector not in selectors, "Invalid pointer text group extent")
        selectors.add(selector)
        body = bytearray()
        for field in group["fields"]:
            keys(field, ("offset", "size", "text", "owner", "symbols", "sha256", "incoming"))
            text, at, names = field["text"], field["offset"], field["symbols"]
            require(isinstance(text, str) and all(32 <= ord(c) < 127 for c in text) and
                    at == origin + len(body) and field["owner"] == owner and
                    names and len(set(names)) == len(names), "Invalid pointer text field")
            expected_names = {name for name, target in targets.items() if target == (text, at, owner)}
            require(set(names) == expected_names, "Text lacks its exact named pointer targets")
            expected_slots = {key for key, (site, name) in incoming.items() if name in names}
            slots = set()
            for ref in field["incoming"]:
                keys(ref, ("module", "bank", "index", "role", "offset", "page", "kind", "flags", "target_object"))
                key = (ref["module"], ref["bank"], ref["index"], ref["role"])
                require(key in expected_slots and key not in slots, "Unproved incoming pointer text reference")
                site, name = incoming[key]
                require((ref["offset"], ref["page"], ref["kind"], ref["flags"], ref["target_object"]) ==
                        (site, site // 4096, 7, 0, 3), "Incoming text reference differs from pointer bank")
                slots.add(key)
            require(slots == expected_slots and slots, "Missing incoming pointer text reference")
            encoded = text.encode("ascii") + b"\0"
            require((len(encoded), sha256(encoded).hexdigest()) == (field["size"], field["sha256"]), "Pointer text field failed pin")
            body.extend(encoded)
            field_count += 1
        require(body and (len(body), sha256(body).hexdigest()) == (group["size"], group["sha256"]), "Pointer text group failed pin")
        groups.append(TextGroup(origin, selector, bytes(body), owner))
        end = origin + len(body)
    require((len(groups), field_count, sum(len(group.body) for group in groups)) ==
            ((20, 79, 366) if release == RELEASES[2] else (20, 76, 340)), "Pointer text inventory differs")
    return tuple(groups)


def verify_pointer_text(span, row, code=None):
    selector = row.get("group")
    group = next((group for group in text_groups(row.get("release")) if group.selector == selector), None)
    require(group is not None, "Unknown pointer text selector")
    origin = span.get("object_relative_offset", span["offset"])
    require(row == dict(offset=0, size=len(group.body), kind="pointer_bank_text_literals", release=row["release"], group=selector) and
            span.get("object") == 3 and span["source"] == "pointer_bank_text.s" and origin == group.offset and
            span["size"] == len(group.body) and span.get("bindings") == group.bindings and
            span.get("data_ranges") == [row] and not span["relocations"] and
            (code is None or code == group.body), "Pointer text data or placement differs")
