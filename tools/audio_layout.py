"""Qualify AUDIO_WF members independently of debug and source locations."""
import link_enginera as link
import omf_contributions


GF1_C = ("GF1ADDR", "GF1DETCT", "GF1ERROR", "GF1WISR", "GF1VOICE", "GF1UTILS",
         "GF1WAVE", "TIMER", "GF1DRAM", "GF1MEM", "GF1MIDI", "OS", "GF1DMA",
         "GF1INIT", "DIGITAL")
GF1_ASM = ("GF1INIT2", "GF1SEM", "GF1AINIT")
AUDIO_C = tuple(("FX_MAN MUSIC BLASTER PAS16 SNDSCAPE GUSWAVE SNDSRC MULTIVOC USER LL_MAN "
                 "AWE32 GUS MIDI AL_MIDI MPU401 GUSMIDI DMA DPMI IRQ DEBUGIO PITCH").split()) + GF1_C
AUDIO_ASM = ("MVREVERB", "MV_MIX", "MV_MIX16") + GF1_ASM
AUDIO = AUDIO_C + AUDIO_ASM

# The error switch has one entry per result from -1 to 17. GF1INIT2
# reserves five zero bytes before gf1_delay_. Both remain part of the link.
PREFIX_DATA = {"GF1ERROR": 19 * 4, "GF1INIT2": 5}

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


def qualify(name, original, candidate):
    if name not in AUDIO:
        raise ValueError(f"Unexpected Apogee module {name}")
    suffix = None
    if name in ("GF1ADDR", "GF1DETCT", "GF1WISR", "GF1VOICE", "GF1WAVE", "TIMER",
                "GF1DRAM", "GF1MEM", "OS", "GF1DMA", "GF1INIT", "DIGITAL"):
        # Require the SDK segment, even though it contains no data. The
        # preceding _BSS, including alignment and voice state, matches in full.
        suffix = (6, ((name.lower() + "11_DATA", "FAR_DATA", 0x61),))
    return omf_contributions.qualify(name, original, candidate, data_section=data_section,
                                     empty_suffix=suffix)
