"""Qualify AUDIO_WF members independently of debug and source locations."""
from dataclasses import dataclass, replace

import link_enginera as link
import omf_contributions


GF1_C = ("GF1ADDR", "GF1DETCT", "GF1ERROR", "GF1WISR", "GF1VOICE", "GF1UTILS",
         "GF1WAVE", "TIMER", "GF1DRAM", "GF1MEM", "GF1MIDI", "OS", "GF1DMA",
         "GF1INIT", "DIGITAL", "GF1ISR")
GF1_ASM = ("GF1INIT2", "GF1SEM", "GF1AINIT")
AUDIO_C = tuple(("FX_MAN MUSIC BLASTER PAS16 SNDSCAPE GUSWAVE SNDSRC MULTIVOC USER LL_MAN "
                 "AWE32 GUS MIDI AL_MIDI MPU401 GUSMIDI DMA DPMI IRQ DEBUGIO PITCH").split()) + GF1_C
AUDIO_ASM = ("MVREVERB", "MV_MIX", "MV_MIX16") + GF1_ASM
AUDIO = AUDIO_C + AUDIO_ASM

# The exact build can use complete procedures from an otherwise pinned member.
# WLINK must keep resolving the whole member until all its publics are present.
@dataclass(frozen=True)
class RetainedProcedure:
    start: int
    end: int
    size: int
    symbol: str
    following: str

    @property
    def length(self):
        return self.end - self.start

    def original_offset(self, offset):
        return offset if offset < self.start else offset + self.length


RETAINED = {
    "GF1NOTE": RetainedProcedure(0x10c4, 0x174c, 9268, "gf1_midi_note_on_", "gf1_midi_note_off_"),
    "GF1PATCH": RetainedProcedure(0xe8, 0x57c, 1555, "gf1_load_patch_", "gf1_unload_patch_"),
}
PARTIAL_C = tuple(RETAINED)
PARTIAL_ASM = ("MIDIENG",)
PARTIAL = PARTIAL_C + PARTIAL_ASM
SOURCE_MODULES = AUDIO + PARTIAL


def far_suffix(name):
    return 6, ((name.lower() + "11_DATA", "FAR_DATA", 0x61),)


# The error switch has one entry per result from -1 to 17. GF1INIT2
# reserves five zero bytes before gf1_delay_. Both remain part of the link.
PREFIX_DATA = {"GF1ERROR": 19 * 4, "GF1INIT2": 5}
# Watcom places the phase switch just before do_note_vibrato_, inside _TEXT.
PHASE_TABLE = 0x854
PHASE_CASES = (0x8E7, 0x8CC, 0x8D8, 0x8DC)
CODE_DATA = {**PREFIX_DATA, "GF1NOTE": len(PHASE_CASES) * 4}

# Residue left by Watcom between four-byte-aligned string literals.
# Values describe bytes following the terminating NUL, never string content.
STRINGS = {
    "FX_MAN": {7: "8a", 102: "80eb", 129: "fb2d75", 154: "138a"},
    "BLASTER": {18: "2044", 58: "6669", 133: "202020", 315: "20"},
    "PAS16": {22: "7220", 79: "20", 154: "756e"},
    "SNDSCAPE": {15: "20", 142: "6566"},
    "GUSWAVE": {35: "89", 73: "88750d", 221: "00894e", 261: "750d4e", 407: "89"},
    "SNDSRC": {17: "5d206d", 51: "0a", 102: "2c20", 137: "68222c"},
    "AWE32": {10: "4014", 125: "1c8b31"},
    "DMA": {73: "416464"},
    "GF1ERROR": {3: "74", 29: "5f7265", 77: "626c65", 105: "636b29", 126: "7469",
                 157: "6e7420", 233: "666f75", 293: "6b294f", 322: "6e6c", 369: "000000",
                 405: "202863", 435: "72", 463: "6f", 494: "7264", 506: "006e", 523: "6d"},
}

# A field, its size, the following field and the alignment between the two.
FIELDS = {
    "BLASTER": ("_StackSelector", 2, "_BLASTER_ErrorCode", "5f53"),
    "PAS16": ("_StackSelector", 2, "_PAS_ErrorCode", "656c"),
    "SNDSCAPE": ("_StackSelector", 2, "_SOUNDSCAPE_DMAChannel", "2364"),
    "AWE32": ("_spSound", 42, "_lBankSizes", "d20f"),
    "IRQ": ("_rmregs", 52, "_IRQ_Callback", "092f"),
    "OS": ("_dma_page", 16, "_os_irq_table", "6566"),
}


# Operand offset, unsigned range check and number of cases in each High C
# switch. The jump is CS:[EAX*4 + table]. Its operand is a CODE relocation.
AWE_SWITCHES = {
    "midieng.c": ((0x1725, 0x1718, 12), (0x176d, 0x1760, 33)),
    "nrpn.c": ((0x1f7, 0x62, 34), (0x460, 0x44f, 21)),
    "sbkload.c": ((0x327, 0x1ae, 34),),
}


def awe_switch_data(name, code, fields, publics):
    """Prove each dispatch, alignment gap and array of relocated case addresses."""
    ranges = []
    targets = []
    for operand, compare, count in AWE_SWITCHES[name]:
        jump = operand - 7
        start = operand + 4
        table = (start + 3) & ~3
        end = table + 4 * count
        if (code[compare:compare + 4] != bytes((0x66, 0x83, 0xf8, count - 1))
                or code[jump:operand] != bytes.fromhex("0f b7 c0 2e ff 24 85")
                or code[start:table] != b"\x90" * (table - start)
                or table >= end or end > len(code)
                or any(start <= at < end for at, _ in publics)
                or any(stop > start for _, stop in ranges)):
            raise ValueError(f"Unexpected AWE dispatch in {name}")
        # Two jump tables are reached via a forward JBE. The other three
        # follow a short or near JA to the default handler.
        branch = compare + 4
        if branch + 2 == jump:
            op, after = b"\x77", branch + 2
        elif branch + 6 == jump:
            op, after = b"\x0f\x87", branch + 6
        else:
            op, after = b"\x0f\x86", branch + 6
        dest = after + int.from_bytes(code[branch + len(op):after], "little", signed=True)
        valid = dest == jump if op == b"\x0f\x86" else 0 <= dest < compare
        if not valid or code[branch:branch + len(op)] != op:
            raise ValueError(f"Unexpected AWE switch bound in {name}")

        # read_section has already rejected non-dword OMF operands. Require
        # the exact fields in order, including the table base in the jump.
        refs = [r for r in fields if r[0] < end and r[0] + 4 > jump]
        expected = [(operand, False, "@segment:_TEXT", table)]
        for at in range(table, end, 4):
            target = int.from_bytes(code[at:at + 4], "little")
            if target % 4 or target >= len(code):
                raise ValueError(f"Unexpected AWE case target in {name}")
            targets.append(target)
            expected.append((at, False, "@segment:_TEXT", target))
        if (refs != expected or int.from_bytes(code[operand:start], "little") != table
                or any(at < after and at + 4 > compare for at, *_ in fields)):
            raise ValueError(f"Unexpected AWE switch fixups in {name}")
        ranges.append((start, end))
    if any(left <= target < right for left, right in ranges for target in targets):
        raise ValueError(f"AWE switch target in data in {name}")
    return sum(end - start for start, end in ranges)


# midieng.c is a MetaWare object. Only the four adjacent port routines
# come from TASM. The following channel allocator is still in the archive.
AWE_REGISTER_ENTRIES = ((0xB0, "AWE32REGW"), (0x118, "AWE32REGRW"),
                        (0x180, "AWE32REGDW"), (0x1F8, "AWE32REGRDW"))
AWE_AFTER_REGISTERS = (0x26C, "___awe32AllocGChannel")
AWE_BASE = "_awe32BaseAddx"


def register_range(code, fields, publics):
    """Identify the four whole procedures and their absolute base-port fields."""
    start, end = AWE_REGISTER_ENTRIES[0][0], AWE_AFTER_REGISTERS[0]
    entries = [row for row in publics if start <= row[0] <= end]
    refs = [(offset + 19, False, AWE_BASE, 0) for offset, _ in AWE_REGISTER_ENTRIES]
    if (len(code) != 7284 or entries != [*AWE_REGISTER_ENTRIES, AWE_AFTER_REGISTERS]
            or [row for row in fields if row[0] < end and row[0] + 4 > start] != refs
            or any(code[at:at + 4] != bytes(4) for at, *_ in refs)):
        raise ValueError("Unexpected MIDIENG register range")
    return start, end


def register_section(original, candidate):
    """Place only TASM's register I/O. Keep the archive's DATA and other CODE."""
    code, fields, publics, _ = link.read_section(original, 1)
    start, end = register_range(code, fields, publics)
    groups = []
    sections, labels = omf_contributions.read_object(candidate, include_static=True, groups=groups)
    body, refs, names, _ = link.read_section(candidate, 1)
    layout = [(s["name"], s["cls"], s["attributes"], len(s["data"])) for s in sections[1:]]
    if (layout != [("_TEXT", "CODE", 0xA9, end - start), ("_DATA", "DATA", 0xA9, 0)]
            or groups != [("FLAT", ()), ("DGROUP", (2,))]
            or omf_contributions.read_externals(candidate) != [None, AWE_BASE]
            or labels != [(1, at, name) for at, name in names]):
        raise ValueError("Unexpected MIDIENG register object")

    # The original F5 takes the frame from the external. TASM's F1 names
    # the empty FLAT group above. Both require the same absolute USE32
    # offset. Check both declarations before comparing symbolic operands.
    old = [f for f in omf_contributions.read_fixups(original)
           if f.segment == 1 and start <= f.offset < end]
    symbols = omf_contributions.read_externals(original)
    expected = [replace(f, offset=f.offset - start, frame=(1, 1), target=(2, 1)) for f in old]
    if (any(f.frame != (5, None) or f.displacement or f.target[0] != 2
            or symbols[f.target[1]] != AWE_BASE for f in old)
            or omf_contributions.read_fixups(candidate) != expected):
        raise ValueError("Unexpected MIDIENG register fixups")

    # TASM emits its publics out of address order. Place the four entries by address
    # without reordering any of the surrounding MetaWare records or fields.
    at = publics.index(AWE_REGISTER_ENTRIES[0])
    exports = [(start + pos, name) for pos, name in sorted(names)]
    placed = publics[:at] + exports + publics[at + len(AWE_REGISTER_ENTRIES):]
    linked = ([row for row in fields if row[0] < start]
              + [(start + pos, *rest) for pos, *rest in refs]
              + [row for row in fields if row[0] >= end])
    if body != code[start:end] or linked != fields or placed != publics:
        raise ValueError("MIDIENG register placement differs")
    return code[:start] + body + code[end:], linked, placed


def alignment(name, segment, payload, labels):
    """Locate the original alignment in DATA only. Leave all fixups intact."""
    if segment == "CONST":
        for at, value in STRINGS.get(name, {}).items():
            gap = bytes.fromhex(value)
            if (not 0 < at < len(payload) or payload[at - 1] or
                    len(gap) != (-at % 4) or at + len(gap) >= len(payload)):
                raise ValueError(f"Bad string alignment in {name}")
            yield at, gap
    if segment == "_DATA" and name in FIELDS:
        left, size, right, value = FIELDS[name]
        at = labels[left] + size
        gap = bytes.fromhex(value)
        if at + len(gap) != labels[right] or labels[right] >= len(payload):
            raise ValueError(f"Bad field alignment in {name}")
        yield at, gap


def data_section(blob, index, name):
    payload, fixes, publics, sections = link.read_section(blob, index)
    desc = sections[index]
    # The configuration name is a pointer to the first byte of CONST.
    # Compare its complete OMF record in qualify() as well.
    pointer = name == "GF1UTILS" and desc["name"] == "_DATA"
    expected = [(0, False, "@segment:CONST", 0)] if pointer else []
    if desc["cls"] != "DATA" or fixes != expected or (pointer and len(payload) != 4):
        raise ValueError(f"Unexpected Apogee data section in {name}")
    labels = {s: off for i, off, s in link.read_object(blob, include_static=True)[1] if i == index}
    for at, gap in alignment(name, desc["name"], payload, labels):
        payload[at:at + len(gap)] = gap
    return payload, fixes, publics, sections


def prefix_size(name, code, fields, publics):
    """Prove the non-instruction prefix before excluding it from coverage."""
    size = PREFIX_DATA.get(name, 0)
    if not size:
        return 0
    refs = [field for field in fields if field[0] < size]
    if name == "GF1ERROR":
        cases = (106, 97, *range(115, 260, 9))
        expected = [(4 * i, False, "@segment:_TEXT", target) for i, target in enumerate(cases)]
        if refs != expected or publics != [(size, "gf1_error_str_")]:
            raise ValueError("Unexpected GF1 error dispatch")
    elif refs or code[:size] != bytes(size) or publics[0] != (size, "gf1_delay_"):
        raise ValueError("Unexpected GF1 delay prefix")
    return size


def code_data(name, code, fields, publics):
    """Return the half-open range of data inside an audio code segment."""
    if name != "GF1NOTE":
        return 0, prefix_size(name, code, fields, publics)
    end = PHASE_TABLE + CODE_DATA[name]
    table = [(PHASE_TABLE + 4 * i, False, "@segment:_TEXT", target)
             for i, target in enumerate(PHASE_CASES)]
    dispatch = (0x8C8, False, "@segment:_TEXT", PHASE_TABLE)
    refs = [f for f in fields if f[2] == "@segment:_TEXT"
            or PHASE_TABLE <= f[0] < end or f[0] == dispatch[0]]
    if (refs != [*table, dispatch] or code[0x8C4:0x8C8] != bytes.fromhex("2e ff 24 85")
            or any(int.from_bytes(code[at:at + 4], "little") != addr
                   for at, _, _, addr in refs)
            or any(PHASE_TABLE <= at < end for at, _ in publics)):
        raise ValueError("Unexpected GF1 vibrato dispatch")
    return PHASE_TABLE, end


def qualify(name, original, candidate):
    if name not in AUDIO:
        raise ValueError(f"Unexpected Apogee module {name}")
    suffix = None
    if name in ("GF1ADDR", "GF1DETCT", "GF1WISR", "GF1VOICE", "GF1WAVE", "TIMER",
                "GF1DRAM", "GF1MEM", "OS", "GF1DMA", "GF1INIT", "DIGITAL", "GF1ISR"):
        # Require the SDK segment, even though it contains no data. The
        # preceding _BSS, including alignment and voice state, matches in full.
        suffix = far_suffix(name)
    return omf_contributions.qualify(name, original, candidate, data_section=data_section,
                                     empty_suffix=suffix)


def partial_expected(name, original):
    """Derive the OMF layout with precisely one procedure omitted."""
    gap = RETAINED[name]
    before = omf_contributions.contributions(name, original, empty_suffix=far_suffix(name))
    parts, labels, publics, externals, fields = before
    if (len(parts[0]["data"]) != gap.size
            or (1, gap.start, gap.symbol) not in publics
            or (1, gap.end, gap.following) not in publics
            or [symbol for seg, pos, symbol in labels if seg == 1 and gap.start <= pos < gap.end]
               != [gap.symbol]):
        raise ValueError(f"Unexpected {name} procedure boundaries")

    def omitted(pos):
        return gap.start <= pos < gap.end

    def compact(pos):
        return pos if pos < gap.start else pos - gap.length

    def names(rows):
        return [(seg, compact(pos) if seg == 1 else pos, name)
                for seg, pos, name in rows if seg != 1 or not omitted(pos)]

    # Segment-relative operands point to the earlier vibrato table or
    # constant strings. Procedure calls use symbolic references.
    data = parts[0]["data"]
    parts[0]["data"] = data[:gap.start] + data[gap.end:]
    visible = []
    for fix in fields:
        if (fix.segment != 1 or fix.width != 4 or not 0 <= fix.offset <= len(data) - 4
                or any(fix.offset < at < fix.offset + 4 for at in (gap.start, gap.end))):
            raise ValueError(f"Invalid {name} field or split operand")
        if not omitted(fix.offset):
            visible.append(replace(fix, offset=compact(fix.offset)))

    def referenced(group):
        return {target for fix in group for method, target in (fix.frame, fix.target) if method == 2}

    # Declarations used only in the retained procedure disappear with it.
    for symbol in referenced(fields) - referenced(visible):
        del externals[symbol]
    return parts, names(labels), names(publics), externals, visible


def partial_section(name, original, candidate):
    """Qualify and place the two compiled ranges around the retained procedure."""
    gap = RETAINED[name]
    expected = partial_expected(name, original)
    after = omf_contributions.contributions(name, candidate, empty_suffix=far_suffix(name))
    for what, a, b in zip(("sections", "labels", "publics", "externals", "fixups"),
                          expected, after, strict=True):
        if a != b:
            raise ValueError(f"{name} {what} differ")

    old, original_refs, original_labels, _ = link.read_section(original, 1)
    new, refs, labels, _ = link.read_section(candidate, 1)
    code_data(name, old, original_refs, original_labels)
    code = new[:gap.start] + old[gap.start:gap.end] + new[gap.start:]

    def restore(rows, saved):
        return ([row for row in rows if row[0] < gap.start]
                + [row for row in saved if gap.start <= row[0] < gap.end]
                + [(gap.original_offset(pos), *rest) for pos, *rest in rows if pos >= gap.start])

    placed = restore(refs, original_refs)
    publics = restore(labels, original_labels)
    if code != old or placed != original_refs or publics != original_labels:
        raise ValueError(f"{name} placement differs")
    return code, placed, publics
