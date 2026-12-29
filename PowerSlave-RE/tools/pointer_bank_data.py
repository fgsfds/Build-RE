"""Named configuration and sequence pointer banks; no executable inputs."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

INPUTS = Path(__file__).resolve().parent / "inputs"
RELEASES = ("powerslave-us-retail", "exhumed-eu-retail", "powerslave-1996-09-24-modified")
BANKS = (("_gamefunctions", 39, ("function",)),
         ("_keydefaults", 39, ("function", "primary_key", "secondary_key")),
         ("_mousedefaults", 3, ("function",)), ("_mouseclickeddefaults", 3, ("function",)),
         ("_joystickdefaults", 4, ("function",)), ("_joystickclickeddefaults", 4, ("function",)))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, names):
    require(isinstance(value, dict) and set(value) == set(names), "Invalid pointer-bank catalog fields")


@dataclass(frozen=True)
class PointerBank:
    source: str
    offset: int
    body: bytes
    bindings: dict
    ranges: list
    relocations: list
    targets: dict
    incoming: dict


@lru_cache(maxsize=6)
def default_bank(kind, release):
    name = "config-defaults.json" if kind == "config" else "sequence-names.json"
    return pointer_bank(kind, release, json.loads((INPUTS / name).read_text(encoding="ascii")))


def pointer_bank(kind, release, catalog=None):
    require(kind in ("config", "sequence") and release in RELEASES, "Unknown pointer-bank variant")
    if catalog is None:
        return default_bank(kind, release)
    config = kind == "config"
    keys(catalog, ("format_version", "targets", "banks", "releases") if config else
         ("format_version", "symbol", "slot_role", "releases", "slots"))
    require(catalog["format_version"] == 1, "Invalid pointer-bank version")
    keys(catalog["releases"], RELEASES)
    placement = catalog["releases"][release]
    keys(placement, ("offset", "size", "sha256"))
    origin = placement["offset"]
    require(type(origin) is int and 0 < origin < 65536, "Invalid pointer-bank origin")
    bindings, targets, incoming, ranges, symbols = {"CODE_ORG": origin}, {}, {}, [], []
    if config:
        bindings["CONFIG_SEPTEMBER"] = int(release == RELEASES[2])
        require(len(catalog["targets"]) == 90 and len(catalog["banks"]) == 6, "Invalid configuration declaration count")
        seen = set()
        for target in catalog["targets"]:
            keys(target, ("symbol", "text", "offsets"))
            name, text = target["symbol"], target["text"]
            require(re.fullmatch(r"config_[a-z0-9_]+", name) and name not in seen and
                    isinstance(text, str) and all(32 <= ord(c) < 127 for c in text), "Invalid configuration target")
            seen.add(name)
            require(set(target["offsets"]) <= set(RELEASES), "Unknown configuration target release")
            if release in target["offsets"]:
                value = target["offsets"][release]
                require(type(value) is int and 0 < value < 65536, "Invalid configuration target offset")
                bindings[name], targets[name] = value, (text, value, "config.c")
        tail = "september_tail" if release == RELEASES[2] else "retail_tail"
        functions = None
        for declaration, (name, count, roles) in zip(catalog["banks"], BANKS):
            keys(declaration, ("symbol", "roles", "common_rows", "retail_tail", "september_tail"))
            rows = declaration["common_rows"] + declaration[tail]
            require(declaration["symbol"] == name and declaration["roles"] == list(roles) and
                    len(rows) == count and all(isinstance(row, list) and len(row) == len(roles) for row in rows),
                    "Configuration record shape differs")
            if functions is None:
                functions = {row[0] for row in rows}
                require(len(functions) == 39, "Configuration function count differs")
            require(all(row[0] in functions or row[0] == "config_unbound" for row in rows), "Unknown configuration function")
            if name == "_keydefaults":
                require({row[0] for row in rows} == functions, "Key defaults do not cover functions")
            start = 4 * len(symbols)
            for index, row in enumerate(rows):
                for role, symbol in zip(roles, row):
                    require(symbol in targets, "Configuration pointer lacks a named target")
                    incoming[("config.c", name, index, role)] = (origin + 4 * len(symbols), symbol)
                    symbols.append(symbol)
            ranges.append(dict(offset=start, size=4 * count * len(roles), kind="config_pointer_bank", release=release, bank=name))
        require(len(symbols) == 170 and len(set(symbols)) == 84 and set(symbols) == set(targets), "Configuration alias inventory differs")
    else:
        require((catalog["symbol"], catalog["slot_role"], len(catalog["slots"])) ==
                ("_SeqNames", "sequence_name", 78), "Sequence declaration shape differs")
        for index, slot in enumerate(catalog["slots"]):
            keys(slot, ("symbol", "stem", "offsets"))
            keys(slot["offsets"], RELEASES)
            name, text, value = slot["symbol"], slot["stem"], slot["offsets"][release]
            require(re.fullmatch(r"[a-z0-9_]+", text) and name == "sequence_name_" + text and name not in targets and
                    type(value) is int and 0 < value < 65536, "Invalid sequence name target")
            bindings[name], targets[name] = value, (text, value, "sequence.c")
            incoming[("sequence.c", "_SeqNames", index, "sequence_name")] = (origin + index * 4, name)
            symbols.append(name)
        require(len({bindings[name] for name in symbols}) == 78, "Sequence physical aliases differ")
        ranges = [dict(offset=0, size=312, kind="sequence_name_pointers", release=release)]
    body = b"".join(pack("<I", bindings[name]) for name in symbols)
    require((len(body), sha256(body).hexdigest()) == (placement["size"], placement["sha256"]) and
            len(body) == (680 if config else 312), "Pointer bank failed independent span pin")
    descriptors = [[4 * index, 7, 0, 3, bindings[name], (origin + 4 * index) // 4096] for index, name in enumerate(symbols)]
    return PointerBank("config_defaults.s" if config else "sequence_names.s", origin, body, bindings, ranges, descriptors, targets, incoming)


def verify_pointer_bank(span, row, code=None):
    model = pointer_bank("config" if row["kind"] == "config_pointer_bank" else "sequence", row.get("release"))
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == model.source and origin == model.offset and
            span["size"] == len(model.body) and span.get("bindings") == model.bindings and
            span.get("data_ranges") == model.ranges and row in model.ranges and
            (code is None or code == model.body), "Pointer-bank fields or placement differ")
    require([reloc[:5] for reloc in span["relocations"]] == [reloc[:5] for reloc in model.relocations],
            "Pointer bank needs its exact object-3 relocations")
