"""Typed player/weapon prefixes; initialized slot remainders are emitted separately."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import error as StructError, pack

CATALOG = Path(__file__).resolve().parent / "inputs" / "player-gun.json"
UNITS = ("player", "gun")
FIELD_NAMES = {
    "BulletInfo": ["nDamage", "field_2", "field_4", "field_8", "nSeq", "field_C", "nFlags", "nRadius", "xyRepeat"],
    "WeaponInfo": ["nSeq", *[f"b[{i}]" for i in range(12)], "nAmmoType", "c", "bUsesAmmo", "bFireUnderwater"],
    "ActionSeq": ["a", "b"],
}
PINS = ((1, 336, "e7e2a4ccf32baa769c0cf592eab6a7ef89b7c05cb6b7191c7f5bc7c2455ab45a"),
        (29, 750, "33a51acaf71a4f6cc72f2e9b8cdd36ffc020d31ef32b04028d2e5aca7c3be0cd"))
PLAYER_LAYOUT = (
    (0, "lPlayerXVel", "<i"), (4, "lPlayerYVel", "<i"), (8, "nPlayerDAng", "<i"),
    (12, "bobangle", "<h"), (14, "bPlayerPan", "<h"), (16, "bLockPan", "<h"),
    (18, "ActionSeq", "<42h"), (102, "nHeightTemplate", "<21h"),
    (144, "nActionEyeLevel", "<21h"), (186, "nGunLotag", "<6H"),
    (198, "nGunPicnum", "<6H"), (210, "nItemText", "<63h"),
)
GUN_LAYOUT = ((0, "nMinAmmo", "<7h"),) + tuple(
    (14 + 32 * i, f"BulletInfo[{i}]", "<hhi6h") for i in range(17)) + tuple(
    (558 + 64 * i, f"WeaponInfo[{i}]", "<17h") for i in range(11)) + (
    (1262, "dword_96E22", "<i"), (1266, "word_96E26", "<h"), (1268, "ActionSeq", "<8h"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, expected):
    require(isinstance(value, dict) and set(value) == set(expected), "Invalid player/gun catalog fields")


@dataclass(frozen=True)
class Field:
    offset: int
    name: str
    format: str
    values: tuple

    @property
    def body(self):
        return pack(self.format, *self.values)


@lru_cache(maxsize=2)
def default_groups(unit):
    return groups(unit, json.loads(CATALOG.read_text(encoding="ascii")))


def groups(unit, catalog=None):
    require(type(unit) is int and unit in (0, 1), "Invalid player/gun unit")
    if catalog is None:
        return default_groups(unit)
    keys(catalog, ("upstream_commit", "upstream_git_blobs", "field_names", "strides", "fields"))
    require(catalog["upstream_commit"] == "497385d64b97f4fd13b6efb3929df0f2ab3adc87" and
            catalog["strides"] == {"BulletInfo": 32, "WeaponInfo": 64, "ActionSeq": 4} and
            catalog["field_names"] == FIELD_NAMES, "Invalid player/gun provenance or strides")
    keys(catalog["fields"], UNITS)
    rows = catalog["fields"][UNITS[unit]]
    layout = PLAYER_LAYOUT if unit == 0 else GUN_LAYOUT
    require(isinstance(rows, list) and len(rows) == len(layout), "Invalid player/gun field count")
    result, end = [], -1
    for row, (offset, name, fmt) in zip(rows, layout):
        keys(row, ("name", "offset", "format", "values"))
        require(type(row["offset"]) is int and (row["offset"], row["name"], row["format"]) == (offset, name, fmt),
                "Player/gun named field layout differs")
        values = row["values"]
        require(isinstance(values, list) and all(type(value) is int for value in values), "Invalid player/gun field values")
        field = Field(offset, name, fmt, tuple(values))
        try:
            body = field.body
        except StructError as error:
            raise ValueError("Player/gun field width or count differs") from error
        if end != offset:
            result.append([])
        result[-1].append(field)
        end = offset + len(body)
    payload = b"".join(field.body for group in result for field in group)
    require((len(result), len(payload), sha256(payload).hexdigest()) == PINS[unit],
            "Player/gun initializer failed independent reference pins")
    return tuple(tuple(group) for group in result)


def selected_group(unit, part):
    require(type(part) is int and part >= 0, "Invalid player/gun data part")
    result = groups(unit)
    require(part < len(result), "Invalid player/gun data part")
    return result[part]


def nasm_source(unit, part):
    group = selected_group(unit, part)
    lines = ["; GPL-2.0-only; PCExhumed initializers with verified DOS field widths.",
             "; Copyright (C) 2010-2019 EDuke32 developers and contributors",
             "; Copyright (C) 2019 sirlemonhead, Nuke.YKT",
             f"%if CODE_ORG != MODULE_ORG + {group[0].offset}", "%error Player/gun field origin differs", "%endif"]
    for field in group:
        label = UNITS[unit] + "_" + re.sub(r"[^A-Za-z0-9_]", "_", field.name)
        lines.append(label + ":")
        types = [kind for count, kind in re.findall(r"(\d*)([hiH])", field.format[1:]) for _ in range(int(count or 1))]
        for index, (kind, value) in enumerate(zip(types, field.values)):
            record_type = field.name.split("[", 1)[0]
            if record_type in ("BulletInfo", "WeaponInfo"):
                member = FIELD_NAMES[record_type][index]
            elif record_type == "ActionSeq":
                member = f"record {index // 2}, {FIELD_NAMES[record_type][index % 2]}"
            else:
                member = f"element {index}"
            lines.append(f"    {'dd' if kind == 'i' else 'dw'} {value} ; {field.name}, {member}")
    return "\n".join(lines) + "\n"
