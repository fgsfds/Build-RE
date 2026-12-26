"""Check the independent WLINK trial against qualified source and original placements."""

from pathlib import Path
import re
from struct import unpack_from

from build_c import REPLACEMENTS, extract_compiled, template_bytes
from build_native import UNITS

# One linked function cannot stand in for several distinct originals.
ALIASES = {"absolute": "absolute_integer", "empty_callback": "runtime_noop",
           "runtime_zero_result": "runtime_zero_result", "buffer_emit_byte": "buffer_emit_byte"}


def trial_code(blob):
    """Accept the trial's single initialized page of executable code, without relocations."""
    if blob[:2] != b"MZ" or len(blob) < 64:
        raise ValueError("Missing native trial MZ header")
    base = unpack_from("<I", blob, 60)[0]
    if blob[base:base+4] != b"LE\0\0" or len(blob) < base + 0xc4:
        raise ValueError("Missing native trial LE header")

    def field(offset):
        return unpack_from("<I", blob, base + offset)[0]

    if (field(0x14), field(0x18), field(0x1c), field(0x28), field(0x44)) != (1, 1, 0, 4096, 3):
        raise ValueError("Unexpected native trial pages or entry")
    at, size = field(0x80), field(0x2c)
    table, pages, fixups = [base + field(i) for i in (0x40, 0x48, 0x68)]
    if (not 0 < size <= 4096 or at + size != len(blob) or not base+0xc4 <= table <= at-72
            or blob[pages:pages+4] != b"\0\0\1\0" or blob[fixups:fixups+8] != bytes(8)
            or field(0x6c) != field(0x68)+8
            or unpack_from("<6I", blob, table) != (size, 0x10000, 0x2045, 1, 1, 0)):
        raise ValueError("Wrong native CODE object, page or fixup layout")
    return blob[at:]


def linked_symbols(text):
    result, names = {}, set()
    for line in text.splitlines():
        heading = re.fullmatch(r"Module: (\w+)\.obj\(.+\)", line)
        public = re.fullmatch(r"0001:([0-9a-fA-F]{8})\*?\s+(\w+)", line)
        if heading:
            name = heading[1]
            if name in result:
                raise ValueError("Duplicate WLINK module")
            result[name] = {}
        elif public:
            if not result or public[2] in names:
                raise ValueError("Unowned or duplicate WLINK public")
            result[name][public[2]] = int(public[1], 16)
            names.add(public[2])
    return result


def verify(directory, compiled):
    code = trial_code((directory / "TRIAL.EXE").read_bytes())
    symbols = linked_symbols((directory / "TRIAL.MAP").read_text(encoding="ascii"))
    modules = {name: stem for _, sources in UNITS.values() for name, stem in sources.items()}
    if (list(symbols) != ["start", "rtfill", *modules] or symbols["start"] != {"trial_start": 0}
            or code[:7] != bytes.fromhex("b8004c0000cd21")):
        raise ValueError("Unexpected set or order of WLINK modules")
    spans, occupied = {}, set()

    def claim(source, start, size):
        addresses = set(range(start, start + size))
        if (source in spans or not 7 <= start <= len(code)-size or occupied.intersection(addresses)):
            raise ValueError(f"Invalid or overlapping WLINK span for {source}")
        occupied.update(addresses)
        spans[source] = code[start:start + size]

    fill = symbols["rtfill"]["fill_pattern"]
    if symbols["rtfill"]["fill_pattern_dwords"] != fill + 49:
        raise ValueError("Displaced dword fill entry")
    claim("src/game/fill_pattern.asm", fill, 140)
    for name, stem in modules.items():
        entries = {s: e for s, e in REPLACEMENTS.items()
                   if e["source"] == f"src/c/{stem}.c" and Path(s).stem == ALIASES.get(stem, Path(s).stem)}
        if not entries:
            raise ValueError(f"Missing source registration {stem}")
        obj = (directory / (name.upper() + ".OBJ")).read_bytes()
        for source, entry in entries.items():
            fresh = extract_compiled(obj, entry)
            if fresh != compiled[source] or any(k in entry for k in ("rel32", "abs32", "mixed32")):
                raise ValueError(f"Unverified native object for {source}")
            claim(source, symbols[name][entry["symbol"]], entry["size"])
            if spans[source] != template_bytes(fresh):
                raise ValueError(f"WLINK changed {source}")
    return spans
