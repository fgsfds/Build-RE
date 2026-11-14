"""Read and re-encode the Watcom v3 debug trailer used by the three games."""
from dataclasses import dataclass
from pathlib import PureWindowsPath
from struct import pack, unpack_from

MASTER = "<HBBBBHHI"
SECTION = "<IIIIH"
DEMAND = "<HIHIHIH"
GLOBAL = "<IHHB"
ADDRESS = "<IHH"


@dataclass(frozen=True)
class DebugInfo:
    versions: tuple
    languages: bytes
    selectors: tuple
    demand_data: bytes
    modules: tuple
    globals: tuple
    segments: tuple

    def symbol(self, module, name, selector):
        matches = [
            offset for offset, segment, index, _, symbol_name in self.globals
            if segment == selector and symbol_name == name.encode("ascii")
            and PureWindowsPath(self.modules[index][1].decode("ascii")).name == module
        ]
        if len(matches) != 1:
            raise ValueError(f"Expected one symbol for {module}/{name}")
        return matches[0]


def read_debug(blob):
    master_at = len(blob) - 14
    signature, major, minor, obj_major, obj_minor, langs, sels, size = unpack_from(
        MASTER, blob, master_at
    )
    if (signature, major, minor, size) != (0x8386, 3, 0, len(blob)) or sels % 2:
        raise ValueError("Unexpected Watcom debug footer")
    start = langs + sels
    module_at, global_at, addr_at, end, section_id = unpack_from(SECTION, blob, start)
    if not 18 <= module_at <= global_at <= addr_at <= end == master_at - start or section_id:
        raise ValueError("Invalid Watcom root debug section")
    selectors = unpack_from(f"<{sels // 2}H", blob, langs)

    modules = []
    cursor = start + module_at
    while cursor < start + global_at:
        demand = unpack_from(DEMAND, blob, cursor)
        count = blob[cursor + 20]
        cursor += 21
        modules.append((demand, blob[cursor:cursor + count]))
        cursor += count
    if cursor != start + global_at:
        raise ValueError("Invalid Watcom module records")

    symbols = []
    while cursor < start + addr_at:
        fields = unpack_from(GLOBAL, blob, cursor)
        count = blob[cursor + 9]
        cursor += 10
        if fields[2] >= len(modules):
            raise ValueError("Invalid Watcom symbol module")
        symbols.append((*fields, blob[cursor:cursor + count]))
        cursor += count
    if cursor != start + addr_at:
        raise ValueError("Invalid Watcom global symbols")

    segments = []
    while cursor < master_at:
        offset, segment, count = unpack_from(ADDRESS, blob, cursor)
        cursor += 8
        ranges = tuple(unpack_from("<IH", blob, cursor + 6 * i) for i in range(count & 0x7FFF))
        cursor += 6 * len(ranges)
        segments.append((offset, segment, count, ranges))
    if cursor != master_at:
        raise ValueError("Invalid Watcom address ranges")
    return DebugInfo((major, minor, obj_major, obj_minor), blob[:langs], selectors,
                     blob[start + 18:start + module_at], tuple(modules), tuple(symbols),
                     tuple(segments))


def encode_debug(info):
    selectors = pack(f"<{len(info.selectors)}H", *info.selectors)
    modules = b"".join(pack(DEMAND, *fields) + bytes([len(name)]) + name
                       for fields, name in info.modules)
    symbols = b"".join(pack(GLOBAL, *fields) + bytes([len(name)]) + name
                       for *fields, name in info.globals)
    addresses = b"".join(pack(ADDRESS, offset, segment, count) + b"".join(
        pack("<IH", *entry) for entry in ranges
    ) for offset, segment, count, ranges in info.segments)
    mod_at = 18 + len(info.demand_data)
    global_at = mod_at + len(modules)
    addr_at = global_at + len(symbols)
    end = addr_at + len(addresses)
    section_header = pack(SECTION, mod_at, global_at, addr_at, end, 0)
    size = len(info.languages) + len(selectors) + end + 14
    master = pack(MASTER, 0x8386, *info.versions, len(info.languages), len(selectors), size)
    return b"".join((info.languages, selectors, section_header, info.demand_data, modules,
                     symbols, addresses, master))
