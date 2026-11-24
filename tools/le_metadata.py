"""Generate LE layout and ordered relocations from typed source metadata.

This module never creates or patches game instruction/data operands. Reference
payload remains a separate, explicitly temporary input to the full builder.
"""
from collections import defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path

from le import HEADER_SIZE, PAGE, Image, encode_loader, encode_loader_targets

CATALOG = Path(__file__).resolve().parent / "inputs" / "le-layout.json"
STUB_SIZE = 10832
EXPECTED = {
    "powerslave-us-retail": (175024, "a740366ceec8276a1de08defce5320c6eba79c32041d8b53aa749d64df85c349"),
    "exhumed-eu-retail": (176048, "c2d18eefdb599e578fedad6717ce2f5ee16d0c1a16b851ea73c3be17181dd216"),
    "powerslave-1996-09-24-modified": (172464, "eafc9d1b55c422f182de880480e1ab24b165521277ab52f23a0705de08a74c01"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, expected):
    require(isinstance(value, dict) and set(value) == set(expected), "Invalid LE metadata fields")


def integer(value, lower=0, upper=0xffffffff):
    require(type(value) is int and lower <= value <= upper, "Invalid LE metadata integer")
    return value


@dataclass(frozen=True)
class LoaderLayout:
    release: str
    image: Image
    payload_size: int
    operands: dict

    def verify_payload(self, payload):
        require(len(payload) == self.payload_size, "Stored LE payload size differs")
        for site, (width, expected) in self.operands.items():
            actual = int.from_bytes(payload[site:site + width], "little")
            require(actual == expected, f"LE operand at {site:#x} differs from source metadata")

    def loader(self, stub, payload=None):
        require(len(stub) == STUB_SIZE, "Unexpected DOS stub size")
        if payload is None:
            # This path emits only LE metadata, never a synthetic game payload.
            result = encode_loader_targets(stub, self.image, lambda site: self.operands[site][1])
        else:
            self.verify_payload(payload)
            result = encode_loader(stub, self.image, payload)
        body = result[STUB_SIZE:]
        require((len(body), sha256(body).hexdigest()) == EXPECTED[self.release], "Generated LE loader fingerprint differs")
        return result


def restored_layout(release, catalog=None):
    if catalog is None:
        catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    keys(catalog, ("format_version", "releases"))
    require(type(catalog["format_version"]) is int and catalog["format_version"] == 1, "Invalid LE metadata version")
    keys(catalog["releases"], EXPECTED)
    require(release in EXPECTED, "Unknown LE metadata release")
    data = catalog["releases"][release]
    keys(data, ("module_name", "entry_offset", "objects", "fixup_pages"))
    name = data["module_name"]
    require(isinstance(name, str) and 0 < len(name) <= 255 and all(0x20 <= ord(c) < 0x7f for c in name),
            "Invalid LE module name")
    name = name.encode("ascii")
    require(isinstance(data["objects"], list) and len(data["objects"]) == 3, "Expected three LE objects")
    objects, page_count = [], 0
    for index, obj in enumerate(data["objects"]):
        keys(obj, ("virtual_size", "base_address", "flags", "stored_size"))
        virtual = integer(obj["virtual_size"], 1)
        stored = integer(obj["stored_size"], 1, virtual)
        require(index == 2 or stored == virtual, "Only the last LE object has unstored BSS")
        count = (stored + PAGE - 1) // PAGE
        objects.append((virtual, integer(obj["base_address"]), integer(obj["flags"]), page_count + 1, count, 0))
        page_count += count
    last_page = (stored - 1) % PAGE + 1
    payload_size = (page_count - 1) * PAGE + last_page
    entry = integer(data["entry_offset"], 0, objects[0][0] - 1)
    raw_pages = data["fixup_pages"]
    require(isinstance(raw_pages, list) and len(raw_pages) == page_count, "Object and fixup page counts differ")
    pages, sites, record_bytes = [], defaultdict(list), 0
    for page_index, page in enumerate(raw_pages):
        require(isinstance(page, list), "Invalid LE fixup page")
        records = []
        for record in page:
            require(isinstance(record, dict), "Invalid LE fixup record")
            kind = record.get("kind")
            require(kind in ("selector16", "offset32"), "Unsupported LE fixup kind")
            keys(record, ("kind", "source_offset", "target_object") + (("target_offset",) if kind == "offset32" else ()))
            source = integer(record["source_offset"], -3, PAGE - 1)
            obj = integer(record["target_object"], 1, 3)
            site = page_index * PAGE + source
            require(0 <= site < payload_size, "Invalid LE fixup site")
            if kind == "offset32":
                target = integer(record["target_offset"], 0, objects[obj - 1][0] - 1)
                flags, target_width = (16, 4) if target >= 65536 else (0, 2)
                code, width = 7, 4
            else:
                code, flags, width, target_width, target = 2, 0, 2, 0, 0
            stored_width = min(width, payload_size - site)
            require((width == 4 or stored_width == width) and target < (1 << (8 * stored_width)),
                    "Invalid final implicit-zero operand")
            records.append((code, flags, source, obj))
            sites[site].append((page_index, code, obj, width, target))
            record_bytes += 5 + target_width
        pages.append(tuple(records))
    operands = {}
    for site, copies in sites.items():
        _, code, obj, width, target = copies[0]
        require(all(copy[1:] == (code, obj, width, target) for copy in copies), "Conflicting LE operand records")
        first, last = site // PAGE, (site + width - 1) // PAGE
        require(sorted(copy[0] for copy in copies) == list(range(first, last + 1)),
                f"Wrong LE cross-page record set at {site:#x}")
        operands[site] = width, target
    ordered_sites = sorted(operands)
    require(all(a + operands[a][0] <= b for a, b in zip(ordered_sites, ordered_sites[1:])),
            "Overlapping LE operands")
    # Header/table sizes, record widths and 512-byte file alignment derive the
    # stored payload start. The catalog contains neither raw headers nor offsets.
    unpadded = STUB_SIZE + HEADER_SIZE + 24 * len(objects) + 4 * page_count + 1 + len(name) + 4 + 4 * (page_count + 1) + record_bytes + 1
    payload_offset = (unpadded + 511) // 512 * 512
    image = Image(entry, last_page, tuple(objects), name, payload_offset, b"", b"", tuple(pages))
    return LoaderLayout(release, image, payload_size, operands)


def restored_image(reference, stub, release):
    """Read only the still-unrestored payload using source-defined boundaries.

    The complete source-generated loader is compared as an oracle. No layout,
    fixup order, target field, or debug metadata is parsed from the reference.
    """
    layout = restored_layout(release)
    loader = layout.loader(stub)
    require(reference[:len(loader)] == loader, "Reference LE loader differs from source metadata")
    start = layout.image.payload_offset
    end = start + layout.payload_size
    payload = reference[start:end]
    layout.verify_payload(payload)
    return replace(layout.image, payload=payload, debug=reference[end:])
