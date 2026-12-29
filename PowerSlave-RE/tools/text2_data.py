"""Regenerate the complemented text pool and its alias-preserving pointers."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

CATALOG = Path(__file__).resolve().parent / "inputs" / "text2.json"
LAYOUTS = {
    "powerslave-us-retail": (0x19f4, 0xa550, 296, 403, 5740,
        "866582ae27efe33657c02a1f4123578b4a1a103f50fd4fd3804b4c49c58a91e9",
        "3ac53f3166c7b8e68e68a229279a3a7b22e398fcaeff7757d08575753512db7d"),
    "exhumed-eu-retail": (0x19fc, 0xa488, 260, 345, 5208,
        "cf8a89d26c7edddbfd00170c7201c923369ce2a1d86f2fce9440a679711d6502",
        "dadbc151b8b9729d5ab1ea5a0e5f3c66170945d5d8e37f72c52306c85d6edf43"),
    "powerslave-1996-09-24-modified": (0x1a68, 0xa750, 296, 403, 5708,
        "cc5bb1621ed0b1fa5d67f44865653a09ed0d740803bb9cb78f938d3fe0b51d02",
        "f636eb721a12159e6ddc171e5dd2955989a230024ac202dd8177e88d190edf61"),
}
VARIANTS = tuple(LAYOUTS)


@dataclass(frozen=True)
class Text2Data:
    pool: bytes
    pointers: bytes
    string_offsets: dict
    text_size: int


def complemented_line(text):
    if not isinstance(text, str) or any(not (0x20 <= ord(c) < 0x7f or c in "\t\n\r") for c in text):
        raise ValueError("Text2 field must be printable ASCII or a text control")
    return bytes(ord(c) ^ 0xff for c in text) + b"\0"


def restored_text2(release, catalog=None):
    if release not in LAYOUTS:
        raise ValueError("Unknown text2 release")
    if catalog is None:
        catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    if not isinstance(catalog, dict) or set(catalog) != set(LAYOUTS):
        raise ValueError("Invalid text2 catalog releases")
    fields = catalog[release]
    if not isinstance(fields, dict) or set(fields) != {"strings", "entries"}:
        raise ValueError("Invalid text2 catalog fields")
    pool_origin, _, string_count, slot_count, pool_size, pool_hash, table_hash = LAYOUTS[release]
    strings, entries = fields["strings"], fields["entries"]
    if not isinstance(strings, list) or len(strings) != string_count or not isinstance(entries, list) or len(entries) != slot_count:
        raise ValueError("Text2 record count mismatch")
    offsets, pool = {}, bytearray()
    empty_count = 0
    for record in strings:
        if not isinstance(record, dict) or set(record) != {"id", "text"}:
            raise ValueError("Invalid text2 string fields")
        label = record["id"]
        if not isinstance(label, str) or not re.fullmatch(r"gstring_[0-9]{3}", label) or label in offsets:
            raise ValueError("Invalid or duplicate text2 identifier")
        offsets[label] = pool_origin + len(pool)
        pool.extend(complemented_line(record["text"]))
        empty_count += record["text"] == ""
    if empty_count != 1 or any(not isinstance(label, str) or label not in offsets for label in entries) or set(entries) != set(offsets):
        raise ValueError("Invalid text2 aliases or empty-string field")
    if any(label != f"gstring_{entries.index(label):03d}" for label in offsets):
        raise ValueError("Text2 identifiers must name their first logical slot")
    text_size = len(pool)
    pool.extend(bytes((-(pool_origin + text_size)) % 4))
    pointers = pack(f"<{len(entries)}I", *(offsets[label] for label in entries))
    if (len(pool), sha256(pool).hexdigest(), sha256(pointers).hexdigest()) != (pool_size, pool_hash, table_hash):
        raise ValueError("Text2 data failed independent pinned verification")
    return Text2Data(bytes(pool), pointers, offsets, text_size)


def nasm_source(variant, part):
    if type(variant) is not int or not 0 <= variant < len(VARIANTS):
        raise ValueError("Unknown text2 source variant")
    release = VARIANTS[variant]
    catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    data = restored_text2(release, catalog)
    fields = catalog[release]
    lines = ["; Generated from decoded text fields by tools/text2_data.py."]
    if part == "pool":
        for record in fields["strings"]:
            lines.extend(["; " + json.dumps(record["text"], ensure_ascii=True), record["id"] + ":",
                          "    db " + ", ".join(map(str, complemented_line(record["text"])))])
        lines.append("    times (-(CODE_ORG + ($ - $$))) & 3 db 0")
    elif part == "pointers":
        origin = LAYOUTS[release][0]
        for label, offset in data.string_offsets.items():
            lines.append(f"{label} equ TEXT_POOL_ORG + {offset - origin}")
        lines.append("_gString:")
        lines.extend("    dd " + label for label in fields["entries"])
    else:
        raise ValueError("Unknown text2 source part")
    return "\n".join(lines) + "\n"
