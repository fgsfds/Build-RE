"""Restore referenced ASCII literals while leaving unclassified gaps untouched."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

CATALOG = Path(__file__).resolve().parent / "inputs" / "plain-text.json"
EXPECTED = {
    "powerslave-us-retail": (140, 705, 14928, "c35b5c876f895bc702c36ce40a0ee77d221bdb5fcfa9e49c5a2a3024b5931272"),
    "exhumed-eu-retail": (141, 705, 14928, "c35b5c876f895bc702c36ce40a0ee77d221bdb5fcfa9e49c5a2a3024b5931272"),
    "powerslave-1996-09-24-modified": (146, 666, 13959, "2cb41f284358ea6067d238ac895be593c00f23b5320bf27f49dd87f035984617"),
}
VARIANTS = tuple(EXPECTED)


@dataclass(frozen=True)
class TextBlock:
    module: str
    offset: int
    strings: tuple
    body: bytes


def keys(value, expected):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError("Invalid plain-text catalog fields")


def restored_blocks(release, catalog=None):
    if release not in EXPECTED:
        raise ValueError("Unknown plain-text release")
    if catalog is None:
        catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    keys(catalog, ("format_version", "releases"))
    if type(catalog["format_version"]) is not int or catalog["format_version"] != 1:
        raise ValueError("Invalid plain-text catalog version")
    keys(catalog["releases"], EXPECTED)
    records = catalog["releases"][release]
    if not isinstance(records, list):
        raise ValueError("Invalid plain-text blocks")
    blocks, labels, end = [], set(), 0
    for record in records:
        keys(record, ("module", "offset", "strings"))
        module, offset, strings = record["module"], record["offset"], record["strings"]
        if not isinstance(module, str) or not re.fullmatch(r"[A-Za-z0-9_.]+", module):
            raise ValueError("Invalid plain-text module owner")
        if type(offset) is not int or not end <= offset < 0x100000000:
            raise ValueError("Overlapping or invalid plain-text origin")
        if not isinstance(strings, list) or not strings:
            raise ValueError("Empty plain-text block")
        fields, body = [], bytearray()
        for field in strings:
            keys(field, ("id", "text"))
            label, text = field["id"], field["text"]
            expected_label = re.sub(r"[^A-Za-z0-9_]", "_", module) + f"_literal_{offset + len(body):04x}"
            if not isinstance(label, str) or label != expected_label or label in labels:
                raise ValueError("Invalid plain-text label or address")
            if not isinstance(text, str) or not text or any(not (0x20 <= ord(c) < 0x7f or c in "\t\n\r") for c in text):
                raise ValueError("Plain-text field must contain ASCII text without embedded NUL")
            labels.add(label)
            fields.append((label, text))
            body.extend(text.encode("ascii") + b"\0")
        end = offset + len(body)
        blocks.append(TextBlock(module, offset, tuple(fields), bytes(body)))
    fingerprint = (len(blocks), sum(len(block.strings) for block in blocks), sum(len(block.body) for block in blocks),
                   sha256(b"".join(block.body for block in blocks)).hexdigest())
    if fingerprint != EXPECTED[release]:
        raise ValueError("Plain-text data failed independently pinned verification")
    return tuple(blocks)


def restored_block(release, index):
    if type(index) is not int or index < 0:
        raise ValueError("Invalid plain-text block index")
    blocks = restored_blocks(release)
    if index >= len(blocks):
        raise ValueError("Invalid plain-text block index")
    return blocks[index]


def text_operands(text):
    """Quote printable text; only quote characters and text controls are numeric."""
    result, run = [], ""
    for char in text:
        if char == '"' or char in "\t\n\r":
            if run:
                result.append('"' + run + '"')
                run = ""
            result.append(str(ord(char)))
        else:
            run += char
    if run:
        result.append('"' + run + '"')
    return ", ".join(result + ["0"])


def nasm_source(variant, index):
    if type(variant) is not int or not 0 <= variant < len(VARIANTS):
        raise ValueError("Invalid plain-text source variant")
    block = restored_block(VARIANTS[variant], index)
    lines = ["; Anonymous referenced ASCII literals owned by " + block.module,
             f"%if CODE_ORG != {block.offset}", "%error Plain-text origin differs from catalog", "%endif"]
    for label, text in block.strings:
        lines.extend((label + ":", "    db " + text_operands(text)))
    return "\n".join(lines) + "\n"
