"""Rebuild complete Watcom debug trailers from named source catalogs."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from struct import calcsize

from watcom_debug import DebugInfo, SECTION, encode_debug
from watcom_demand import CATALOG as DEMAND_CATALOG, exact_keys, integer_bytes, restored_demand

CATALOG = Path(__file__).resolve().parent / "inputs" / "debug-metadata.json"
EXPECTED = {
    "powerslave-us-retail": (129127, "9e860dec916d69b00e76049a0e73c6a1b326234669720b1f14278298ea70c79d"),
    "exhumed-eu-retail": (130426, "73021d97d019573f78cec6b8ba22b568ab80fc99a1040578eda3ada5c18692cf"),
    "powerslave-1996-09-24-modified": (128334, "ad22550570860306ee8fc21e8a64a46e8b589168e2e66f5873c6b95a1e121703"),
}
DEMAND_CLASSES = ("locals", "types", "lines")


def name_bytes(value):
    if not isinstance(value, str) or not value or len(value) > 255 or any(not 0x20 <= ord(c) < 0x7f for c in value):
        raise ValueError("Debug name must be 1..255 printable ASCII characters")
    return value.encode("ascii")


def module_links(modules, blocks):
    links = {}
    if not isinstance(blocks, list):
        raise ValueError("Missing demand blocks")
    for index, block in enumerate(blocks):
        exact_keys(block, ("class", "module", "module_name", "records"))
        module, kind = block["module"], block["class"]
        if type(module) is not int or not 0 <= module < len(modules) or kind not in DEMAND_CLASSES:
            raise ValueError("Invalid demand block owner or class")
        if modules[module]["path"] != block["module_name"]:
            raise ValueError("Demand module path mismatch")
        offset = calcsize(SECTION) + 4 * index
        first, count = links.get((module, kind), (offset, 0))
        if first + 4 * count != offset:
            raise ValueError("A module's demand links must be contiguous")
        links[module, kind] = first, count + 1
    return links


def metadata_for(release, catalog, demand_catalog):
    exact_keys(catalog, ("format_version", "shared", "releases"))
    if catalog["format_version"] != 1 or not isinstance(catalog["releases"], dict) or set(catalog["releases"]) != set(EXPECTED):
        raise ValueError("Invalid debug metadata version or releases")
    if release not in EXPECTED:
        raise ValueError("Unknown debug metadata release")
    shared, data = catalog["shared"], catalog["releases"][release]
    exact_keys(shared, ("versions", "languages", "selectors"))
    exact_keys(data, ("modules", "global_symbols", "segments"))
    exact_keys(shared["versions"], ("executable", "object"))
    versions = []
    for scope in ("executable", "object"):
        version = shared["versions"][scope]
        exact_keys(version, ("major", "minor"))
        for field in ("major", "minor"):
            integer_bytes("B", version[field])
            versions.append(version[field])
    languages, language_offsets = bytearray(), {}
    if not isinstance(shared["languages"], list) or not shared["languages"]:
        raise ValueError("Missing source languages")
    for language in shared["languages"]:
        encoded = name_bytes(language)
        if language in language_offsets:
            raise ValueError("Duplicate source language")
        language_offsets[language] = len(languages)
        languages.extend(encoded + b"\0")
    integer_bytes("H", len(languages))
    if not isinstance(shared["selectors"], list) or not shared["selectors"]:
        raise ValueError("Missing debug selectors")
    selectors = tuple(shared["selectors"])
    for selector in selectors:
        integer_bytes("H", selector)
        if selector == 0:
            raise ValueError("Invalid debug selector")
    if len(set(selectors)) != len(selectors):
        raise ValueError("Duplicate debug selector")
    modules = data["modules"]
    if not isinstance(modules, list) or not 0 < len(modules) <= 65535:
        raise ValueError("Invalid debug module count")
    indices = {}
    for index, module in enumerate(modules):
        exact_keys(module, ("path", "language"))
        name_bytes(module["path"])
        if module["path"] in indices or module["language"] not in language_offsets:
            raise ValueError("Duplicate module path or unknown language")
        indices[module["path"]] = index
    exact_keys(demand_catalog, ("format_version", "address_adjustments", "blocks"))
    links = module_links(modules, demand_catalog["blocks"])
    module_records = []
    for index, module in enumerate(modules):
        descriptors = [field for kind in DEMAND_CLASSES for field in links.get((index, kind), (0, 0))]
        for offset, count in zip(descriptors[::2], descriptors[1::2]):
            integer_bytes("I", offset)
            integer_bytes("H", count)
        module_records.append(((language_offsets[module["language"]], *descriptors), name_bytes(module["path"])))
    if not isinstance(data["global_symbols"], list) or not isinstance(data["segments"], list):
        raise ValueError("Debug records must be lists")
    symbols = []
    for record in data["global_symbols"]:
        exact_keys(record, ("offset", "selector", "module", "kind", "static", "name"))
        integer_bytes("I", record["offset"])
        integer_bytes("H", record["selector"])
        if type(record["static"]) is not bool or record["kind"] not in ("data", "code") or record["selector"] not in selectors or record["module"] not in indices:
            raise ValueError("Invalid global symbol flags, selector or owner")
        flags = {"data": 2, "code": 4}[record["kind"]] | int(record["static"])
        symbols.append((record["offset"], record["selector"], indices[record["module"]], flags, name_bytes(record["name"])))
    segments = []
    for record in data["segments"]:
        exact_keys(record, ("base_offset", "selector", "nonsect", "ranges"))
        integer_bytes("I", record["base_offset"])
        integer_bytes("H", record["selector"])
        if type(record["nonsect"]) is not bool or record["selector"] not in selectors or not isinstance(record["ranges"], list) or len(record["ranges"]) > 0x7fff:
            raise ValueError("Invalid segment ranges, flags or selector")
        ranges = []
        for entry in record["ranges"]:
            exact_keys(entry, ("size", "module"))
            integer_bytes("I", entry["size"])
            if entry["module"] not in indices:
                raise ValueError("Unknown address-range owner")
            ranges.append((entry["size"], indices[entry["module"]]))
        if record["base_offset"] + sum(size for size, _ in ranges) > 2 ** 32:
            raise ValueError("Address ranges exceed 32-bit offsets")
        count = len(ranges) | (0x8000 if record["nonsect"] else 0)
        segments.append((record["base_offset"], record["selector"], count, tuple(ranges)))
    metadata = DebugInfo(tuple(versions), bytes(languages), selectors, b"", tuple(module_records), tuple(symbols), tuple(segments))
    return replace(metadata, demand_data=restored_demand(release, metadata, demand_catalog))


def restored_debug(release, catalog=None, demand_catalog=None):
    if catalog is None:
        catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    if demand_catalog is None:
        demand_catalog = json.loads(DEMAND_CATALOG.read_text(encoding="ascii"))
    metadata = metadata_for(release, catalog, demand_catalog)
    encoded = encode_debug(metadata)
    if (len(encoded), sha256(encoded).hexdigest()) != EXPECTED[release]:
        raise ValueError("Restored debug trailer failed independent pinned verification")
    return metadata
