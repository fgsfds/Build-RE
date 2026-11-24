"""Validate source-defined spans and MZ load-segment relocations in the DOS stub."""
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

CATALOG = Path(__file__).resolve().parent / "inputs" / "stub-spans.json"
STUB_SIZE, LOAD_BASE, LOAD_SIZE = 10832, 96, 10734


def stub_source_spans():
    spans = json.loads(CATALOG.read_text(encoding="ascii"))
    if not isinstance(spans, list) or not spans:
        raise ValueError("DOS stub source catalog must be a nonempty list")
    end = 0
    for span in spans:
        if not isinstance(span, dict) or set(span) != {"source", "load_offset", "size", "sha256", "bindings", "mz_relocations", "instruction_bytes"}:
            raise ValueError("Invalid DOS stub source fields")
        start, size, instructions = span["load_offset"], span["size"], span["instruction_bytes"]
        if (type(start) is not int or type(size) is not int or not end <= start < start + size <= LOAD_SIZE or
                type(instructions) is not int or not 0 <= instructions <= size or span["bindings"].get("CODE_ORG") != start):
            raise ValueError("Overlapping or invalid DOS stub source extent")
        end = start + size
        rows = span["mz_relocations"]
        if not isinstance(rows, list) or rows != sorted(rows):
            raise ValueError("Invalid DOS stub relocation list")
        sites = set()
        for row in rows:
            if (not isinstance(row, list) or len(row) != 3 or any(type(value) is not int for value in row) or
                    not 0 <= row[0] <= size - 2 or not 0 <= row[1] <= 65535 or not 0 <= row[2] <= 65535 or row[0] in sites):
                raise ValueError("Invalid DOS stub relocation descriptor")
            sites.add(row[0])
    return spans


def verify_stub_code(code, span):
    if (len(code), sha256(code).hexdigest()) != (span["size"], span["sha256"]):
        raise ValueError("DOS stub assembly failed independent span pin")
    for site, _, initializer in span["mz_relocations"]:
        if int.from_bytes(code[site:site + 2], "little") != initializer:
            raise ValueError("DOS stub segment initializer differs from descriptor")


def verify_stub_relocations(stub, spans):
    if len(stub) != STUB_SIZE or stub[:2] != b"MZ":
        raise ValueError("Unexpected DOS stub size or signature")
    count, paragraphs = unpack_from("<HH", stub, 6)
    table = unpack_from("<H", stub, 24)[0]
    if paragraphs * 16 != LOAD_BASE or table < 28 or table + 4 * count > LOAD_BASE:
        raise ValueError("Unexpected MZ header or relocation table")
    actual = []
    for index in range(count):
        offset, segment = unpack_from("<HH", stub, table + 4 * index)
        site = segment * 16 + offset
        if not 0 <= site <= LOAD_SIZE - 2:
            raise ValueError("MZ relocation lies outside stored load image")
        initializer = unpack_from("<H", stub, LOAD_BASE + site)[0]
        actual.append((site, segment, initializer))
    for span in spans:
        start, stop = span["load_offset"], span["load_offset"] + span["size"]
        rows = []
        for site, segment, initializer in actual:
            if site < stop and site + 2 > start:
                if not start <= site <= stop - 2:
                    raise ValueError("MZ relocation crosses a DOS source boundary")
                rows.append([site - start, segment, initializer])
        if sorted(rows) != span["mz_relocations"]:
            raise ValueError("DOS stub source MZ relocation sites differ")
