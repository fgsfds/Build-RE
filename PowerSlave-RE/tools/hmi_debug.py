"""Check Watcom /d2 frames and private HMI storage in fresh compiler objects.

This is a verifier. No debug information, data or placements are fed into
compilation or WLINK. The six C modules are identified by the owner of their
CODE span, since both the game and the network library have a mono.c.
"""
from collections import Counter
from functools import lru_cache
import json

from c_literals import module_at, resolve_literal
from hmi_hex_data import hex_fields
from omf_fixups import Reader, read_externals, read_fixups
import watcom_demand as demand


@lru_cache(maxsize=3)
def catalog(release):
    data = json.loads(demand.CATALOG.read_text(encoding="ascii"))
    demand.restored_demand(release, catalog=data)
    return data["address_adjustments"][release], {
        b["module"]: b for b in data["blocks"] if b["class"] == "locals"
    }


def records(data):
    """Watcom record lengths include the length byte itself."""
    at = 0
    while at < len(data):
        end = at + data[at]
        if end > len(data) or end < at + 2:
            raise ValueError(f"Invalid Watcom record length at {at:#x}")
        yield at, bytes(data[at + 1:end])
        at = end


def without_type(record):
    # Type numbers are local to a compilation. Keep every other field,
    # including register parameters, return location and the entire name.
    r = Reader(record)
    kind = r.number()
    if kind == 0x24:
        r.number(16)
    elif kind == 0x11:
        op = r.number()
        if op not in (0x10, 0x11, 0x12):
            raise ValueError("Expected a BP-relative HMI local")
        r.number(1 << (op - 0x10))
    else:
        raise ValueError("Unexpected HMI frame record")
    start = r.pos
    if not r.index() or r.pos == len(record):
        raise ValueError("Missing HMI type or name")
    return record[:start], record[r.pos:]


def frames(items):
    result = []
    for rec in items:
        if rec[0] == 0x24:
            result.append((without_type(rec), Counter()))
        elif rec[0] == 0x11 and result:
            result[-1][1][without_type(rec)] += 1
        else:
            raise ValueError("Invalid HMI routine or local order")
    return result


def check_frames(symbols, expected):
    want = frames(demand.record_bytes(demand.LOCAL, item) for item in expected
                  if item["kind"] in ("near_routine_386", "local_variable"))
    if not want or frames(symbols) != want:
        raise ValueError("Watcom routine extent, calling convention or local differs")


def state_layout(types, index):
    """Read the anonymous state structure referenced by the variable's type."""
    stream = iter(records(types))
    for _, rec in stream:
        # Cue tables and structure members have no type index of their own.
        if rec[0] in (0x13, 0x61, 0x62, 0x63):
            continue
        index -= 1
        if index:
            continue
        if rec[0] != 0x60 or len(rec) != 7:
            raise ValueError("Expected a sized HMI structure")
        count = int.from_bytes(rec[1:3], "little")
        size = int.from_bytes(rec[3:], "little")
        fields = {}
        for _ in range(count):
            _, member = next(stream, (None, b""))
            r = Reader(member)
            op = r.number()
            if op not in (0x61, 0x62, 0x63):
                raise ValueError("Expected a Watcom structure member")
            offset = r.number(1 << (op - 0x61))
            typ = r.index()
            name = member[r.pos:].decode("ascii")
            if not name or not typ or name in fields or offset >= size:
                raise ValueError("Invalid or duplicate Watcom structure member")
            fields[name] = offset
        return size, fields
    raise ValueError("HMI state type not found")


def check_hex(release, debug, code, sections, segment, relocs):
    """The only HMI initialized data is the INI digit pointer and eight powers."""
    model = hex_fields(release)
    data = sections[segment]["data"]
    if (sections[segment]["name"] != "_DATA" or data[:4] != bytes(4)
            or data[4:] != model.body[4:] or len(relocs) != 1):
        raise ValueError("HMI hexadecimal table differs")
    fix = relocs[0]
    method, idx = fix.target
    if (fix.segment != segment or fix.offset or fix.relative or fix.location != 9
            or fix.width != 4 or method != 0 or not 0 < idx < len(sections)
            or resolve_literal(release, debug, code, sections[idx], fix.displacement) != model.digit_target):
        raise ValueError("HMI hexadecimal digit pointer differs")
    return model.origin


def object_symbols(sections, blob, code):
    sym, = [i for i, s in enumerate(sections) if s and s["name"] == "$$SYMBOLS"]
    exts = read_externals(blob)
    private = {}
    routines = []
    pointers = []
    seen_base = False
    for at, rec in records(sections[sym]["data"]):
        if rec[0] == 0x12 and not seen_base:
            r = Reader(rec)
            r.number()
            if r.number(6):
                raise ValueError("Nonzero HMI private symbol addend")
            index = r.index()
            name = "_" + rec[r.pos:].decode("ascii")
            if not index or name in private or exts.count(name) != 1:
                raise ValueError("Missing or duplicate HMI private name")
            private[name] = index
            pointers.append((at + 2, (2, exts.index(name))))
        elif rec == b"\x32" + bytes(6) and not seen_base:
            pointers.append((at + 2, (0, code)))
            seen_base = True
        elif seen_base:
            routines.append(rec)
        else:
            raise ValueError("Missing HMI CODE base")
    fixups = read_fixups(blob)
    got = [(f.offset, f.target) for f in fixups if f.segment == sym and
           f.location == 11 and not f.relative and not f.displacement]
    if got != pointers or len(got) != sum(f.segment == sym for f in fixups):
        raise ValueError("Watcom symbol pointers differ")
    return routines, private, [f for f in fixups if f.segment not in (sym, code)]


def verify_object(release, debug, offset, size, blob, sections, code, local_publics):
    adjustments, blocks = catalog(release)
    module = module_at(debug, 1, offset, size)
    block = blocks.get(module)
    if not block or debug.modules[module][1].decode("ascii") != block["module_name"]:
        raise ValueError("Missing or misidentified Watcom demand module")
    expected = block["records"]
    base, = [r for r in expected if r["kind"] == "set_base_386"]
    if (base["selector"] != 1 or demand.address_value(base["offset"], adjustments) != offset
            or len(sections[code]["data"]) != size):
        raise ValueError("HMI CODE contribution differs")
    routines, private, relocs = object_symbols(sections, blob, code)
    check_frames(routines, expected)
    variables = {r["name"]: demand.address_value(r["offset"], adjustments)
                 for r in expected if r["kind"] == "module_variable_386" and r["selector"] == 3}
    if not variables:
        if local_publics or private or relocs:
            raise ValueError("Unexpected private HMI data")
        return {}

    # The linker records a separate owner range for each contribution.
    start = min(variables.values())
    length, = [n for _, (owner, sel, addr, n) in demand.address_ranges(debug.segments)
               if owner == module and sel == 3 and addr == start]
    seg, = {s for s, _, _ in local_publics}
    bindings = {name: start + off for _, off, name in local_publics}
    if (len(bindings) != len(local_publics) or bindings.keys() != private.keys()
            or any(not 0 <= off < length for _, off, _ in local_publics)
            or not 0 < seg < len(sections) or len(sections[seg]["data"]) != length):
        raise ValueError("HMI private storage differs")
    if sections[seg]["cls"] == "BSS":
        name, = private
        # WCC sorts independent statics. One uninitialized struct per driver
        # retains the original offsets without changing any other module.
        types = next((s["data"] for s in sections if s and s["name"] == "$$TYPES"), b"")
        layout = state_layout(types, private[name])
        if (bindings[name] != start or relocs or any(sections[seg]["data"])
                or layout != (length, {n: addr - start for n, addr in variables.items()})):
            raise ValueError("HMI BSS member layout differs")
    elif (bindings != {"_" + n: addr for n, addr in variables.items()}
          or check_hex(release, debug, offset, sections, seg, relocs) != start):
        raise ValueError("HMI private initialized symbols differ")
    return bindings
