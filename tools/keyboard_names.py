"""Generate scan-name text and pointer aliases without emitting string-gap bytes."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from plain_text_data import restored_blocks, text_operands

CATALOG = Path(__file__).resolve().parent / "inputs" / "keyboard-names.json"
VARIANTS = ("powerslave-us-retail", "exhumed-eu-retail", "powerslave-1996-09-24-modified")
TEXT_PIN = "ebfb84b8285c10557d494ed5b2c2342b44941ab0e652981c682144ab10b440b5"
BANK_PINS = {
    "powerslave-us-retail": "12ab8602f80bbe4d0ce7d0884195357d380d17e24aec6c02300bcbc6eff14db4",
    "exhumed-eu-retail": "3ad11383e7a0d511a2f7958d6df92a11953eb3830a5ea70f5de776de5bba7e6b",
    "powerslave-1996-09-24-modified": "c26447362dbffc76de7fcf509164867f0f610ee06a07529756d4563abc219583",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, expected):
    require(isinstance(value, dict) and set(value) == set(expected), "Invalid keyboard-name catalog fields")


@dataclass(frozen=True)
class NameField:
    name: str
    offset: int
    text: str

    @property
    def body(self):
        return self.text.encode("ascii") + b"\0"


@dataclass(frozen=True)
class Names:
    fields: tuple
    slots: tuple
    groups: tuple
    bank_offset: int
    bank: bytes


@lru_cache(maxsize=3)
def default_names(release):
    return restored_names(release, json.loads(CATALOG.read_text(encoding="ascii")))


def restored_names(release, catalog=None):
    require(release in VARIANTS, "Unknown keyboard-name release")
    if catalog is None:
        return default_names(release)
    keys(catalog, ("format_version", "names", "slots", "startup", "releases"))
    require(type(catalog["format_version"]) is int and catalog["format_version"] == 1, "Invalid keyboard-name version")
    keys(catalog["releases"], VARIANTS)
    cfg = catalog["releases"][release]
    keys(cfg, ("text_base", "text_end", "bank_offset"))
    require(all(type(value) is int and 0 < value <= 0xffff for value in cfg.values()), "Invalid keyboard-name origin")
    names, slots = catalog["names"], catalog["slots"]
    require(isinstance(names, list) and len(names) == 102 and isinstance(slots, list) and len(slots) == 106,
            "Invalid keyboard-name counts")
    require(all(isinstance(label, str) for label in slots), "Invalid keyboard-name slot")
    require([i for i, label in enumerate(slots) if label == slots[0]] == [0, 0x54, 0x55, 0x56, 0x60],
            "Keyboard N/A aliases differ")
    require(Counter(slots) == {row.get("id"): 5 if i == 0 else 1 for i, row in enumerate(names) if isinstance(row, dict)},
            "Keyboard-name aliases differ")
    existing = {}
    ranges = []
    for block in restored_blocks(release):
        cursor = block.offset
        ranges.append((cursor, cursor + len(block.body)))
        for _, message in block.strings:
            body = message.encode("ascii") + b"\0"
            existing[cursor] = body
            cursor += len(body)
    fields, groups, cursor, labels, reused = [], [], cfg["text_base"], set(), 0
    for index, row in enumerate([*names, catalog["startup"]]):
        keys(row, ("id", "text", "plain_text"))
        label, message, skip = row["id"], row["text"], row["plain_text"]
        require(isinstance(label, str) and label not in labels and
                (label == "keyboard_startup_message" if index == len(names) else
                 re.fullmatch(r"scan_name_[0-9a-f]{2}", label) and label in slots and label == f"scan_name_{slots.index(label):02x}"),
                "Invalid keyboard-name identifier")
        require(isinstance(message, str) and message and all(0x20 <= ord(c) < 0x7f or c == "\n" for c in message),
                "Keyboard names must contain ASCII text without NUL")
        require(type(skip) is bool, "Invalid preexisting keyboard text flag")
        field = NameField(label, cursor, message)
        overlap = any(cursor < end and start < cursor + len(field.body) for start, end in ranges)
        require(skip == overlap and (not skip or existing.get(cursor) == field.body), "Preexisting keyboard text differs")
        fields.append(field)
        labels.add(label)
        if skip:
            reused += len(field.body)
        else:
            if not groups or groups[-1][-1].offset + len(groups[-1][-1].body) != cursor:
                groups.append([])
            groups[-1].append(field)
        cursor = (cursor + len(field.body) + 3) & ~3
    require(cursor == cfg["text_end"] and reused == 14, "Keyboard text extent or reused bytes differ")
    text = b"".join(field.body for group in groups for field in group)
    require(len(groups) == 97 and len(text) == 402 and sha256(text).hexdigest() == TEXT_PIN,
            "Keyboard text failed independent pins")
    offsets = {field.name: field.offset for field in fields}
    bank = pack("<106I", *(offsets[label] for label in slots))
    require(sha256(bank).hexdigest() == BANK_PINS[release], "Keyboard pointer bank failed independent pin")
    return Names(tuple(fields), tuple(slots), tuple(tuple(group) for group in groups), cfg["bank_offset"], bank)


def selected_text(model, part):
    require(type(part) is int and 1 <= part <= len(model.groups), "Invalid keyboard text part")
    return model.groups[part - 1]


def nasm_source(variant, part):
    require(type(variant) is int and 0 <= variant < len(VARIANTS), "Invalid keyboard-name variant")
    require(type(part) is int, "Invalid keyboard-name part")
    model = restored_names(VARIANTS[variant])
    lines = ["; Named scan-code text and aliases; excludes all inter-string gaps."]
    if part == 0:
        lines.extend(f"{field.name} equ {field.offset}" for field in model.fields)
        lines.append("_ScanStrings:")
        lines.extend("    dd " + label for label in model.slots)
    else:
        for field in selected_text(model, part):
            lines.extend((field.name + ":", "    db " + text_operands(field.text)))
    return "\n".join(lines) + "\n"
