"""Qualify AUDIO_WF members independently of debug and source locations."""
from dataclasses import replace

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
PARTIAL_C = ("GF1NOTE",)
SOURCE_MODULES = AUDIO + PARTIAL_C
NOTE_ON = 0x10C4
NOTE_OFF = 0x174C
NOTE_RETAINED = NOTE_OFF - NOTE_ON
NOTE_SUFFIX = (6, (("gf1note11_DATA", "FAR_DATA", 0x61),))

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
        suffix = (6, ((name.lower() + "11_DATA", "FAR_DATA", 0x61),))
    return omf_contributions.qualify(name, original, candidate, data_section=data_section,
                                     empty_suffix=suffix)


def note_offset(offset):
    """Map a position in the reduced object back into GF1NOTE."""
    return offset if offset < NOTE_ON else offset + NOTE_RETAINED


def note_expected(original):
    """Derive the OMF layout with precisely one procedure omitted."""
    before = omf_contributions.contributions("GF1NOTE", original, empty_suffix=NOTE_SUFFIX)
    parts, labels, publics, externals, fields = before
    if (len(parts[0]["data"]) != 9268
            or (1, NOTE_ON, "gf1_midi_note_on_") not in publics
            or (1, NOTE_OFF, "gf1_midi_note_off_") not in publics
            or [name for seg, pos, name in labels if seg == 1 and NOTE_ON <= pos < NOTE_OFF]
               != ["gf1_midi_note_on_"]):
        raise ValueError("Unexpected GF1NOTE procedure boundaries")

    def omitted(pos):
        return NOTE_ON <= pos < NOTE_OFF

    def compact(pos):
        return pos if pos < NOTE_ON else pos - NOTE_RETAINED

    def names(rows):
        return [(seg, compact(pos) if seg == 1 else pos, name)
                for seg, pos, name in rows if seg != 1 or not omitted(pos)]

    # This member's segment-relative operands name its vibrato table and
    # handlers, all before the gap. All calls are symbolic external references.
    data = parts[0]["data"]
    parts[0]["data"] = data[:NOTE_ON] + data[NOTE_OFF:]
    visible = []
    for fix in fields:
        if (fix.segment != 1 or fix.width != 4 or not 0 <= fix.offset <= len(data) - 4
                or any(fix.offset < at < fix.offset + 4 for at in (NOTE_ON, NOTE_OFF))):
            raise ValueError("Invalid GF1NOTE field or split operand")
        if not omitted(fix.offset):
            visible.append(replace(fix, offset=compact(fix.offset)))

    def referenced(group):
        return {target for fix in group for method, target in (fix.frame, fix.target) if method == 2}

    # Declarations used only in the retained procedure disappear with it.
    for symbol in referenced(fields) - referenced(visible):
        del externals[symbol]
    return parts, names(labels), names(publics), externals, visible


def note_section(original, candidate):
    """Qualify and place the two compiled ranges around the retained procedure."""
    expected = note_expected(original)
    after = omf_contributions.contributions("GF1NOTE", candidate, empty_suffix=NOTE_SUFFIX)
    for what, a, b in zip(("sections", "labels", "publics", "externals", "fixups"),
                          expected, after, strict=True):
        if a != b:
            raise ValueError(f"GF1NOTE {what} differ")

    old, original_refs, original_labels, _ = link.read_section(original, 1)
    new, refs, labels, _ = link.read_section(candidate, 1)
    code_data("GF1NOTE", old, original_refs, original_labels)
    code = new[:NOTE_ON] + old[NOTE_ON:NOTE_OFF] + new[NOTE_ON:]

    def restore(rows, saved):
        return ([row for row in rows if row[0] < NOTE_ON]
                + [row for row in saved if NOTE_ON <= row[0] < NOTE_OFF]
                + [(note_offset(pos), *rest) for pos, *rest in rows if pos >= NOTE_ON])

    placed = restore(refs, original_refs)
    publics = restore(labels, original_labels)
    if code != old or placed != original_refs or publics != original_labels:
        raise ValueError("GF1NOTE placement differs")
    return code, placed, publics
