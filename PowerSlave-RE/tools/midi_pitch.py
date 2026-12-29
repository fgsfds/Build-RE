"""Generate XDIG's scaled MIDI-key pitch table without a reference executable.

Consumers use frequency ratios; preserve the exact integer scale and rounding.
The octave anchors and three observed exceptions reproduce the released integer
quantization; the historical table-generation program is unknown.
"""
from struct import pack

OCTAVE_ANCHORS = (
    (120, 16745), (121, 17740), (122, 18796), (123, 19910),
    (124, 21094), (125, 22348), (126, 23680), (127, 25088),
    (116, 13289), (117, 14080), (118, 14918), (119, 15804),
)
LOW_NOTE_OVERRIDES = {0: 8, 8: 26, 47: 247}


def frequency_table():
    result = []
    for note in range(128):
        anchor_note, anchor_value = OCTAVE_ANCHORS[note % 12]
        result.append(LOW_NOTE_OVERRIDES.get(note, anchor_value >> ((anchor_note - note) // 12)))
    return tuple(result)


def packed_table():
    return pack("<128I", *frequency_table())


def gas_source():
    values = frequency_table()
    return "# Generated MIDI pitch data; no original executable input.\n" + "\n".join(
        "    .long " + ", ".join(map(str, values[start:start + 8])) for start in range(0, 128, 8)) + "\n"
