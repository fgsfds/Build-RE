"""Qualify Apogee 1.1 link contributions independently of debug and source locations."""
import link_enginera as link
import omf_contributions


AUDIO_C = tuple(("FX_MAN MUSIC BLASTER PAS16 SNDSCAPE GUSWAVE SNDSRC MULTIVOC USER LL_MAN "
                 "AWE32 GUS MIDI AL_MIDI MPU401 GUSMIDI DMA DPMI IRQ DEBUGIO PITCH").split())
AUDIO_ASM = ("MVREVERB", "MV_MIX", "MV_MIX16")
AUDIO = AUDIO_C + AUDIO_ASM

# Residue left by Watcom 10.0b between four-byte-aligned string literals.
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
}

# A field, its size, the following field and the alignment between the two.
FIELDS = {
    "BLASTER": ("_StackSelector", 2, "_BLASTER_ErrorCode", "5f53"),
    "PAS16": ("_StackSelector", 2, "_PAS_ErrorCode", "656c"),
    "SNDSCAPE": ("_StackSelector", 2, "_SOUNDSCAPE_DMAChannel", "2364"),
    "AWE32": ("_spSound", 42, "_lBankSizes", "d20f"),
    "IRQ": ("_rmregs", 52, "_IRQ_Callback", "092f"),
}


def alignment(name, segment, payload, labels):
    """Locate the original alignment in DATA only. The audio data have no fixups."""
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
    if desc["cls"] != "DATA" or fixes:
        raise ValueError(f"Unexpected Apogee data section in {name}")
    labels = {s: off for i, off, s in link.read_object(blob, include_static=True)[1] if i == index}
    for at, gap in alignment(name, desc["name"], payload, labels):
        payload[at:at + len(gap)] = gap
    return payload, fixes, publics, sections


def qualify(name, original, candidate):
    if name not in AUDIO:
        raise ValueError(f"Unexpected Apogee module {name}")
    return omf_contributions.qualify(name, original, candidate, data_section=data_section)
