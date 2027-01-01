"""Qualify AUDIO_WF members independently of debug and source locations."""
from collections import Counter
from dataclasses import dataclass, replace

import link_enginera as link
import omf_contributions


GF1_C = ("GF1ADDR", "GF1DETCT", "GF1ERROR", "GF1WISR", "GF1VOICE", "GF1UTILS",
         "GF1WAVE", "TIMER", "GF1DRAM", "GF1MEM", "GF1MIDI", "OS", "GF1DMA",
         "GF1INIT", "DIGITAL", "GF1ISR", "GF1NOTE")
GF1_ASM = ("GF1INIT2", "GF1SEM", "GF1AINIT")
AUDIO_C = tuple(("FX_MAN MUSIC BLASTER PAS16 SNDSCAPE GUSWAVE SNDSRC MULTIVOC USER LL_MAN "
                 "AWE32 GUS MIDI AL_MIDI MPU401 GUSMIDI DMA DPMI IRQ DEBUGIO PITCH").split()) + GF1_C
AUDIO_ASM = ("MVREVERB", "MV_MIX", "MV_MIX16") + GF1_ASM
AUDIO = AUDIO_C + AUDIO_ASM

# The exact linker uses a separate TASM frame layout for the loader.
# WLINK still resolves GF1PATCH from the library.
@dataclass(frozen=True)
class FrameLayout:
    start: int
    end: int
    size: int
    symbol: str
    following: str
    fields: int
    slots: tuple
    offsets: tuple

    @property
    def sites(self):
        return tuple(self.start + at for at in self.offsets)


# All accesses are three-byte MOVs. Sites are relative to the named procedure.
FRAME_MOV = 3
FRAMES = {
    "GF1PATCH": FrameLayout(
        0xe8, 0x57c, 1555, "gf1_load_patch_", "gf1_unload_patch_", 41,
        (0x34, 0x3c), (0x0ef, 0x165, 0x1b9, 0x1bf, 0x283, 0x294, 0x2d4, 0x340,
                       0x385, 0x390, 0x3f9, 0x421, 0x42f, 0x43d, 0x45a)),
}
FRAME_OBJECT = "GF1FRAME"
GUARDED_C = tuple(FRAMES)
PARTIAL_ASM = ("MIDIENG", "HARDWARE", "NRPN", "SBKLOAD")
EXACT_ONLY = GUARDED_C + PARTIAL_ASM + (FRAME_OBJECT,)
SOURCE_MODULES = AUDIO + GUARDED_C + PARTIAL_ASM
SOURCE_OBJECTS = SOURCE_MODULES + (FRAME_OBJECT,)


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


def awe_switch_ranges(name, code, fields, publics):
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
    return tuple(ranges)


def awe_switch_data(name, code, fields, publics):
    """Exclude both table entries and their alignment from executable bytes."""
    return sum(end - start for start, end in awe_switch_ranges(name, code, fields, publics))


# The restored AWE members supply complete CODE. The archive supplies DATA.
AWE_REGISTER_ENTRIES = ((0xB0, "AWE32REGW"), (0x118, "AWE32REGRW"),
                        (0x180, "AWE32REGDW"), (0x1F8, "AWE32REGRDW"))
MIDIENG_SIZE = 0x1C74
PROGRAM_START, PROGRAM_END = 0x17F8, 0x19B0
MIDIENG_ENTRIES = [(0, "___midieng_code"), (8, "AWE32INITMIDI"),
                   (PROGRAM_START, "AWE32PROGRAMCHANGE"), *AWE_REGISTER_ENTRIES,
                   (0x26C, "___awe32AllocGChannel"), (0xEE0, "AWE32NOTEOFF"),
                   (0x1000, "AWE32NOTEON"), (0x14D8, "AWE32CONTROLLER"),
                   (PROGRAM_END, "AWE32POLYKEYPRESSURE"), (0x19B8, "AWE32CHANNELPRESSURE"),
                   (0x1A00, "AWE32PITCHBEND"), (0x1BEC, "AWE32SYSEX"),
                   (0x1C6C, "___midieng_ecode")]
AWE_BASE = "_awe32BaseAddx"
AWE_WORD = "AWE32REGW"
AWE_PAIR = "AWE32REGDW"
AWE_READ = "AWE32REGRW"
HARDWARE_ENTRIES = [(0, "___hardware_code"), (8, "AWE32DETECT"),
                    (0x8a8, "AWE32INITHARDWARE"), (0x9f0, "AWE32TERMINATE"),
                    (0xa5c, "___hardware_ecode")]
AWE_DATA = "@segment:_DATA"
AWE_CODE_TARGETS = ("MIDIENG", "NRPN", "SBKLOAD")


def check_member_calls(name, code, fields, calls):
    """These near calls are internal to the member and carry no fixup."""
    for caller, target in calls:
        after = caller + 5
        if (code[caller] != 0xe8 or after + int.from_bytes(
                code[caller + 1:after], "little", signed=True) != target
                or any(at < after and at + 4 > caller for at, *_ in fields)):
            raise ValueError(f"Unexpected {name} internal call")


def check_midieng(code, fields, publics):
    """Check the public entries and the private callees between them."""
    if len(code) != MIDIENG_SIZE or publics != MIDIENG_ENTRIES:
        raise ValueError("Unexpected MIDIENG entry points")

    # TASM resolves direct calls without relocations. Check each destination
    # separately, including private procedures missing from the public list.
    calls = [(0x9c, PROGRAM_START), (0x93d, 0x45c), (0x965, 0x26c), (0xb7f, 0x874),
             (0x1018, 0xee0), (0x1023, 0x8f8), (0x1503, 0x1358), (0x154a, 0x1204),
             (0x155e, 0x12c4), (0x1572, 0x102c), (0x15c7, 0x102c), (0x15de, 0x1150),
             (0x16c2, 0x13e0), (0x16d6, 0x1470), (0x19f7, 0x1204)]
    calls.extend((site, 0x3f8) for site in (0x718, 0x725, 0x748, 0x76e, 0x787, 0x7a0, 0x7b9))
    calls.extend((site, 0x118) for site in (0x30c, 0x1121, 0x129b))
    calls.extend((site, 0x1f8) for site in (0x2db, 0x36b, 0x37e, 0x395, 0xdfe, 0xf9f, 0xfc1))
    calls.extend((site, 0xb0) for site in (
        0x3d9, 0x9dc, 0xc92, 0xcb6, 0xcd4, 0xce6, 0xd02, 0xd1e, 0xd29, 0xd44, 0xd56,
        0xd68, 0xd84, 0xdb9, 0xdd5, 0xdf1, 0xebd, 0xf75, 0xf8b, 0x112f, 0x11cf, 0x12a8,
        0x14bd, 0x1abb, 0x1aff, 0x1b11, 0x1b23, 0x1bd6))
    calls.extend((site, 0x180) for site in (
        0xca4, 0xe26, 0xe62, 0xe8e, 0xea6, 0xfb6, 0xfd3, 0x1b33, 0x1b43, 0x1b52, 0x1b5e))
    check_member_calls("MIDIENG", code, fields, calls)
    indirect = ((0x7ce, 0xd1), (0x1342, 0xd1), (0x13cc, 0xd2), (0x1467, 0xd0),
                (0x16f4, 0xd1), (0x170b, 0xd0), (0x1c5c, 0x91))
    if any(code[at:at + 2] != bytes((0xff, op)) for at, op in indirect):
        raise ValueError("Unexpected MIDIENG indirect call")

    # Check both fields in the store of the sound pad address. Each
    # channel initializer has a seven-byte instruction and a fixed addend.
    refs = [(2, False, AWE_DATA, 0), (14, False, "_awe32SoundPad", 0),
            (23, False, "_awe32Scratch", 0x124), (27, False, "_awe32SoundPad", 0)]
    byte_fields = (5, 2, 6, 7)
    word_fields = (8, 10, 12, 24, 26, 22, 14, 16, 18, 20)
    for first, offsets in ((58, byte_fields), (87, word_fields)):
        refs.extend((first + i * 7, False, "_awe32MIDIChannel", add)
                    for i, add in enumerate(offsets))
    refs.extend((offset + 19, False, AWE_BASE, 0) for offset, _ in AWE_REGISTER_ENTRIES)
    refs.extend([(0x287, False, "_awe32NumG", 0), (0x2c3, False, "_awe32GChannel", 0),
                 (0x325, False, "_awe32NumG", 0), (0x3aa, False, "_awe32NumG", 0),
                 (0x3ca, False, "_awe32GChannel", 0), (0x41e, False, "_awe32SFont", 0),
                 (0x427, False, "_awe32SFont", 16), (0x451, False, "_awe32SFont", 8)])
    if [row for row in fields if row[0] < 0x45c] != refs:
        raise ValueError("Unexpected MIDIENG port operands")
    # The selector's two bank lookups address the same 64-pointer array.
    # Its other fields name words in a 30-byte MIDI channel record.
    program = [(at, False, "_awe32Scratch" if add == 0x124 else "_awe32MIDIChannel", add)
               for at, add in ((0x1828, 20), (0x1839, 18), (0x1846, 16), (0x184d, 0),
                               (0x187c, 0x124), (0x18d2, 16), (0x18d9, 0), (0x192b, 18),
                               (0x1940, 0x124), (0x1997, 16), (0x199e, 0))]
    if [row for row in fields if row[0] + 4 > PROGRAM_START and row[0] < PROGRAM_END] != program:
        raise ValueError("Unexpected MIDIENG selector operands")
    channels = [(at, False, "_awe32MIDIChannel", add)
                for at, add in ((0x19e0, 10), (0x19e7, 8), (0x1a2d, 12), (0x1a65, 14))]
    channels.extend([(0x1a6d, False, "_awe32NumG", 0), (0x1a82, False, "_awe32GChannel", 0),
                     (0x1a9c, False, "_awe32GChannel", 12), (0x1ac2, False, "_awe32NumG", 0)])
    tables = [(at, False, AWE_DATA, add)
              for at, add in ((0x1afa, 0x300), (0x1b0c, 0x302), (0x1b1e, 0x304),
                              (0x1b2f, 0x308), (0x1b3f, 0x30c), (0x1bb2, 0x380),
                              (0x1bd1, 0x39c), (0x1c17, 0x55c), (0x1c53, 0x56c),
                              (0x1c5e, 0x570), (0x1c6e, 0x58c))]
    if [row for row in fields if row[0] + 4 > PROGRAM_END] != channels + tables:
        raise ValueError("Unexpected MIDIENG event operands")
    # The resolver, attack and controller code covers both note events.
    # Index operands by structure, then compare in physical field order.
    records = {
        "_awe32Scratch": (
            (0x46c, 0x124), (0x4b7, 0x124), (0x4fe, 0x124), (0x57d, 0x224), (0x585, 0x226),
            (0x5ea, 0x124), (0x6b9, 0x224), (0x6c1, 0x226), (0x739, 0x226), (0x742, 0x224),
            (0x75a, 0x124), (0x779, 0x124), (0x792, 0x124), (0x7ab, 0x124), (0x7c0, 0x118),
            (0x1316, 0x118), (0x13a6, 0x118), (0x145c, 0x120), (0x16e2, 0x11c), (0x16f9, 0x120)),
        "_awe32SFont": ((0x6fd, 0), (0x9c8, 0), (0x9ea, 60), (0x9f4, 58), (0xa0f, 76), (0xa19, 102)),
        AWE_DATA: ((0x703, 4), (0xae1, 128), (0xaed, 128), (0xafd, 128), (0xb12, 128),
                   (0xbf4, 384), (0xc26, 512), (0xc70, 640), (0x108c, 384), (0x10bb, 512), (0x1107, 640)),
        "_awe32MIDIChannel": (
            (0x919, 0), (0x930, 0), (0x938, 16), (0xf50, 2), (0x1048, 7), (0x10f6, 6),
            (0x1175, 2), (0x11fa, 2), (0x122e, 8), (0x1273, 10), (0x12dc, 22), (0x12e9, 24),
            (0x12f3, 12), (0x12fa, 12), (0x130b, 12), (0x1321, 28), (0x132c, 28), (0x133d, 28),
            (0x136f, 22), (0x137c, 24), (0x1386, 12), (0x1391, 12), (0x139c, 12), (0x13b1, 28),
            (0x13bc, 28), (0x13c7, 28), (0x13fc, 3), (0x1403, 4), (0x140a, 5), (0x1411, 6),
            (0x1418, 7), (0x1420, 8), (0x1426, 2), (0x142e, 14), (0x1435, 12), (0x1442, 24),
            (0x1449, 26), (0x1450, 18), (0x1457, 20), (0x1524, 20), (0x152f, 18), (0x1536, 20),
            (0x1598, 5), (0x15ba, 6), (0x15c1, 7), (0x1610, 3), (0x1644, 4), (0x1660, 22),
            (0x1669, 24), (0x1675, 24), (0x1690, 22), (0x1699, 24), (0x16a0, 24), (0x16b1, 24)),
        "_awe32GChannel": (
            (0x9b8, 0), (0xf1c, 0), (0xf5e, 0), (0xf6d, 8), (0xf83, 10), (0xf92, 16),
            (0xfac, 16), (0xfce, 16), (0xfe9, 0), (0x1073, 0), (0x1086, 4), (0x109a, 6),
            (0x1194, 0), (0x11b8, 0), (0x11c7, 8), (0x1256, 0), (0x1280, 14), (0x1493, 0), (0x14ac, 0)),
        "_awe32NumG": [(at, 0) for at in (0xefd, 0xfdb, 0x1050, 0x1136, 0x117f, 0x11d7,
                                          0x1237, 0x12b0, 0x147a, 0x14c5)],
    }
    notes = sorted((at, False, symbol, add) for symbol, pairs in records.items() for at, add in pairs)

    # Each dispatch has a relocated table base and one field per case.
    # An unused controller must reach the same default as an out-of-range one.
    cases = {0: 0x1510, 1: 0x1540, 6: 0x1554, 7: 0x1568, 10: 0x157c, 11: 0x15a4,
             91: 0x15e8, 93: 0x161c, 98: 0x16e0, 99: 0x16f8, 100: 0x1650,
             101: 0x1680, 121: 0x16b8, 123: 0x16cc}
    ranges = awe_switch_ranges("midieng.c", code, fields, publics)
    for first, (operand, _, count) in zip((0, 91), AWE_SWITCHES["midieng.c"], strict=True):
        table = (operand + 7) & ~3
        notes.append((operand, False, "@segment:_TEXT", table))
        notes.extend((table + 4 * i, False, "@segment:_TEXT", cases.get(first + i, 0x1710))
                     for i in range(count))
    if fields != refs + notes + program + channels + tables:
        raise ValueError("Unexpected MIDIENG note or controller operands")
    return ranges


def check_sysex_handlers(data, fields):
    """Qualify both indirect targets stored in the archived MIDIENG tables."""
    expected = [(0x570, False, "@segment:_TEXT", 0x1b6c),
                (0x588, False, "@segment:_TEXT", 0x1ad8)]
    if (len(data) != 1424 or fields != expected
            or any(int.from_bytes(data[at:at + 4], "little") != target
                   for at, _, _, target in expected)):
        raise ValueError("Unexpected MIDIENG SysEx handlers")


def check_hardware(code, fields, publics):
    """Check the original callers, markers, registers and table operands."""
    if (len(code) != 2660 or publics != HARDWARE_ENTRIES or code[0x6bb] != 0xc3
            or code[0x58e:0x590] != bytes((0xc3, 0x90))):
        raise ValueError("Unexpected HARDWARE entry points")

    # Internal near calls are resolved by the assembler. Detect probes the
    # card at two possible bases. Both init and terminate set up voices.
    calls = ((0x23, 0x5c), (0x3d, 0x5c), (0x1f4, 0xd8), (0x332, 0xd8),
             (0x790, 0xd8), (0x80e, 0xd8), (0x8e0, 0x110), (0x8e5, 0x1f0),
             (0x8ea, 0x278), (0x8f9, 0x590), (0x8fe, 0x6bc), (0xa4a, 0xd8),
             (0xa4f, 0x590))
    check_member_calls("HARDWARE", code, fields, calls)

    # The markers bound two adjacent 128-word banks at DATA+4 and DATA+260.
    # Compare the complete ordered sites against TASM in port_section.
    counts = Counter((relative, sym, addend) for _, relative, sym, addend in fields)
    if (counts != {(True, AWE_READ, 0): 21, (True, AWE_WORD, 0): 51,
                   (True, AWE_PAIR, 0): 39, (False, AWE_BASE, 0): 6,
                   (False, AWE_DATA, 0): 1, (False, AWE_DATA, 4): 8,
                   (False, AWE_DATA, 260): 8, (False, AWE_DATA, 516): 1,
                   (False, "_awe32NumG", 0): 2, (False, "_awe32DramSize", 0): 1,
                   (False, "_awe32GChannel", 0): 4, (False, "_awe32GChannel", 14): 4,
                   (False, "_awe32Scratch", 0x124): 8}
            or fields[0] != (2, False, AWE_DATA, 0)
            or fields[-1] != (0xa5e, False, AWE_DATA, 516)
            or any(a[0] + 4 > b[0] for a, b in zip(fields, fields[1:]))):
        raise ValueError("Unexpected HARDWARE operands")


def check_nrpn(code, fields, publics):
    """Check the two DATA markers, three callbacks and both generator tables."""
    entries = [(0, "___nrpn_code"), (8, "AWE32INITNRPN"), (0xaf0, "___nrpn_ecode")]
    if len(code) != 0xaf8 or publics != entries:
        raise ValueError("Unexpected NRPN entry points")

    # The initializer stores three code pointers in the driver's scratch
    # area. Each instruction has both a destination and a source fixup.
    text = "@segment:_TEXT"
    refs = [(2, False, AWE_DATA, 0)]
    for i, entry in enumerate((0x308, 0xa54, 0xaa4)):
        at = 8 + 10 * i
        if code[at:at + 2] != b"\xc7\x05":
            raise ValueError("Unexpected NRPN callback store")
        refs.extend(((at + 2, False, "_awe32Scratch", 0x118 + 4 * i),
                     (at + 6, False, text, entry)))
    if fields[:7] != refs or fields[-1:] != [(0xaf2, False, AWE_DATA, 0x240)]:
        raise ValueError("Unexpected NRPN callbacks or markers")

    # Replay converts each stored value before applying it to a template.
    # Nine live updates share this converter. Both selector bytes reload
    # the data entry through the same packed-list search.
    calls = [(0x351, 0x2a4), (0xa97, 0x988), (0xae6, 0x988)]
    calls.extend((at, 0x54) for at in (
        0x346, 0x543, 0x5cf, 0x647, 0x6bf, 0x737, 0x7af, 0x827, 0x89f, 0x917))
    check_member_calls("NRPN", code, fields, calls)

    # TASM can shorten a near conditional and pad it with four NOPs.
    # Require the original six-byte branch and its actual error target.
    for at, op, target in ((0x38f, 0x85, 0x410), (0x9be, 0x83, 0xa3c)):
        if (code[at:at + 2] != bytes((0x0f, op))
                or at + 6 + int.from_bytes(code[at + 2:at + 6], "little", signed=True) != target):
            raise ValueError("Unexpected NRPN error branch")
    tables = awe_switch_ranges("nrpn.c", code, fields, publics)
    ports = [sym for _, relative, sym, _ in fields if relative]
    if (len(fields) != 149 or any(a[0] + 4 > b[0] for a, b in zip(fields, fields[1:]))
            or ports != [AWE_WORD] + [AWE_READ, AWE_WORD] * 9
            or sum(symbol == text for _, _, symbol, _ in fields) != 60
            or Counter(add for _, _, symbol, add in fields if symbol == AWE_DATA)
            != {0: 1, 4: 2, 0x40: 3, 0x140: 6, 0x240: 1}):
        raise ValueError("Unexpected NRPN operands")
    return tables


def check_sbkload(code, fields, publics):
    """Check the bank loader, compact preset builder and waveform calls."""
    entries = [(0, "___sbkload_code"), (8, "AWE32TOTALPATCHRAM"),
               (0x1c, "AWE32DEFINEBANKSIZES"), (0xdc, "AWE32RELEASEBANK"),
               (0x174, "AWE32RELEASEALLBANKS"), (0x658, "AWE32SETPRESETS"),
               (0xc9c, "AWE32STREAMSAMPLE"), (0xd04, "AWE32SFONTLOADREQUEST"),
               (0xe7c, "AWE32WPLOADREQUEST"), (0xf28, "AWE32WPLOADWAVE"),
               (0xf9c, "AWE32WPSTREAMWAVE"), (0x1044, "AWE32WPBUILDSFONT"),
               (0x11cc, "__AWE32NOTEOFF"), (0x1264, "__AWE32ISPLAYING"),
               (0x130c, "___sbkload_ecode")]
    if len(code) != 0x1314 or publics != entries:
        raise ValueError("Unexpected SBKLOAD entry points")
    calls = [(0x185, 0xdc)]
    calls.extend((at, 0x1a0) for at in (0x8dd, 0x9d0, 0x114b))  # generators
    calls.extend((at, 0x3d4) for at in (0x56e, 0x57c, 0x613, 0x641))  # filter
    calls.extend((at, 0x474) for at in (0xced, 0xf68, 0xf84, 0x100b, 0x1029))  # DRAM
    check_member_calls("SBKLOAD", code, fields, calls)

    # Both the jump operand and the 34 entries bind to the local CODE.
    tables = awe_switch_ranges("sbkload.c", code, fields, publics)
    read_pair = "AWE32REGRDW"
    helpers = ([read_pair, AWE_WORD, "___awe32AllocGChannel", AWE_WORD]
               + [AWE_PAIR] * 8 + [AWE_WORD] * 4 + [AWE_PAIR, AWE_WORD, AWE_PAIR]
               + [AWE_WORD] * 4 + [read_pair] * 3)
    # Bank boundaries occupy 65 dwords at 0x14. The per-bank directory
    # pointers start at 0x124 after three callback pointers.
    storage = {
        AWE_DATA: {0: 1, 4: 3, 0x104: 6, 0x204: 1},
        "_awe32DramSize": {0: 2}, "_awe32NumG": {0: 3},
        "_awe32GChannel": {0: 6, 2: 2, 3: 2, 8: 1, 10: 1},
        "_awe32Scratch": {0: 3, 2: 3, 4: 3, 6: 3, 8: 10, 12: 8, 16: 2,
                          0x14: 19, 0x18: 3, 0x124: 6},
    }
    expected = {(symbol, offset): n for symbol, row in storage.items() for offset, n in row.items()}
    actual = Counter((symbol, offset) for _, relative, symbol, offset in fields
                     if not relative and symbol != "@segment:_TEXT")
    if (len(fields) != 149 or any(a[0] + 4 > b[0] for a, b in zip(fields, fields[1:]))
            or actual != expected
            or [(sym, add) for _, rel, sym, add in fields if rel] != [(sym, 0) for sym in helpers]):
        raise ValueError("Unexpected SBKLOAD operands")
    return tables


def port_ranges(name, code, fields, publics):
    """Check every operand. Count only instructions and their internal alignment."""
    if name == "MIDIENG":
        # The Creative data total already excludes these two table ranges.
        (start, end), (second, stop) = check_midieng(code, fields, publics)
        ranges = ((0, start), (end, second), (stop, len(code)))
    elif name == "NRPN":
        (start, end), (second, stop) = check_nrpn(code, fields, publics)
        ranges = ((0, start), (end, second), (stop, len(code)))
    elif name == "SBKLOAD":
        (start, end), = check_sbkload(code, fields, publics)
        ranges = ((0, start), (end, len(code)))
    elif name == "HARDWARE":
        check_hardware(code, fields, publics)
        ranges = ((0, len(code)),)
    else:
        raise ValueError(f"Unknown AWE port member: {name}")
    if any(code[at:at + 4] != addend.to_bytes(4, "little") or relative and code[at - 1] != 0xe8
           for at, relative, _, addend in fields):
        raise ValueError(f"Unexpected {name} port operands")
    return ranges


def port_section(name, original, candidate):
    """Use the complete TASM CODE section while retaining the original DATA."""
    code, fields, publics, source = link.read_section(original, 1)
    port_ranges(name, code, fields, publics)
    groups = []
    sections, labels = omf_contributions.read_object(candidate, include_static=True, groups=groups)
    body, refs, names, _ = link.read_section(candidate, 1)
    layout = [(s["name"], s["cls"], s["attributes"], len(s["data"])) for s in sections[1:]]
    if name == "MIDIENG":
        storage = 1424
        check_sysex_handlers(*link.read_section(original, 2)[:2])
        externals = [None, "_awe32SoundPad", "_awe32Scratch", "_awe32MIDIChannel",
                     AWE_BASE, "_awe32NumG", "_awe32GChannel", "_awe32SFont"]
    elif name == "NRPN":
        storage = 580
        externals = [None, "_awe32Scratch", "_awe32NRPNChannel", "_awe32SFont",
                     "_awe32MIDIChannel", "_awe32NumG", "_awe32GChannel", AWE_WORD, AWE_READ]
    elif name == "SBKLOAD":
        storage = 520
        externals = [None, "_awe32DramSize", "_awe32Scratch", "_awe32GChannel",
                     "_awe32NumG", "AWE32REGRDW", AWE_WORD, "___awe32AllocGChannel", AWE_PAIR]
    else:
        storage = 520
        externals = [None, AWE_BASE, "_awe32DramSize", "_awe32NumG", "_awe32GChannel",
                     "_awe32Scratch", AWE_WORD, AWE_PAIR, AWE_READ]
    if len(source) != 3 or source[2]["name"] != "_DATA" or len(source[2]["data"]) != storage:
        raise ValueError(f"Unexpected {name} table storage")
    if (layout != [("_TEXT", "CODE", 0xA9, len(code)), ("_DATA", "DATA", 0xA9, 0)]
            or groups != [("FLAT", ()), ("DGROUP", (2,))]
            or omf_contributions.read_externals(candidate) != externals
            or labels != [(1, at, symbol) for at, symbol in names]):
        raise ValueError(f"Unexpected {name} port object")

    # The original uses F5 for CODE and external targets, and F1 for DATA.
    # TASM uses F1 with the empty FLAT group in all three cases.
    symbols = omf_contributions.read_externals(original)
    expected = []
    for f in omf_contributions.read_fixups(original):
        if f.segment != 1:
            continue
        if f.target == (0, 2):
            if f.frame != (1, 1) or f.displacement or f.relative:
                raise ValueError(f"Unexpected {name} DATA fixup")
            expected.append(f)
            continue
        if f.frame != (5, None) or f.displacement:
            raise ValueError(f"Unexpected {name} port fixup")
        if f.target == (0, 1) and not f.relative and name in AWE_CODE_TARGETS:
            expected.append(replace(f, frame=(1, 1)))
            continue
        if f.target[0] != 2 or symbols[f.target[1]] not in externals[1:]:
            raise ValueError(f"Unexpected {name} port target")
        target = externals.index(symbols[f.target[1]])
        expected.append(replace(f, frame=(1, 1), target=(2, target)))
    if omf_contributions.read_fixups(candidate) != expected:
        raise ValueError(f"Unexpected {name} port fixups")

    # TASM emits publics out of address order. Keep the order of the
    # original member only after proving the complete set of exports.
    if sorted(names) != sorted(publics):
        raise ValueError(f"{name} port exports differ")
    if body != code or refs != fields:
        raise ValueError(f"{name} port placement differs")
    return body, refs, publics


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
                "GF1DRAM", "GF1MEM", "OS", "GF1DMA", "GF1INIT", "DIGITAL", "GF1ISR", "GF1NOTE"):
        # Require the SDK segment, even though it contains no data. The
        # preceding _BSS, including alignment and voice state, matches in full.
        suffix = far_suffix(name)
    return omf_contributions.qualify(name, original, candidate, data_section=data_section,
                                     empty_suffix=suffix)


def frame_pairs(blob):
    """Read the two named instruction groups assembled from gf1frame.asm."""
    parts, labels, publics, externals, fields = omf_contributions.contributions(FRAME_OBJECT, blob)
    if ([(s["name"], s["cls"], s["attributes"]) for s in parts] !=
            [("_TEXT", "CODE", 0xa9), ("_DATA", "DATA", 0xa9)]
            or parts[1]["data"] or fields or externals != Counter({None: 1})):
        raise ValueError("Unexpected GF1FRAME sections or operands")
    code = bytes(parts[0]["data"])
    entries = []
    pairs = {}
    cursor = 0
    for name, layout in FRAMES.items():
        size = len(layout.sites) * FRAME_MOV
        prefix = name[3:].lower()
        entries.extend(((1, cursor, prefix + "_compiled"), (1, cursor + size, prefix + "_original")))
        block = []
        for i, at in enumerate(layout.sites):
            left = cursor + i * FRAME_MOV
            right = left + size
            old = code[left:left + FRAME_MOV]
            new = code[right:right + FRAME_MOV]
            # Same register and direction. Only the two designated dword
            # locals can exchange roles. Neither instruction has a fixup.
            if (len(new) != FRAME_MOV or old[:2] != new[:2]
                    or old[0] not in (0x89, 0x8b) or old[1] & 0xc7 != 0x45
                    or {256 - old[2], 256 - new[2]} != set(layout.slots)):
                raise ValueError(f"Unexpected {name} frame pair at {at:#x}")
            block.append((at, old, new))
        pairs[name] = block
        cursor += 2 * size
    if len(code) != cursor or sorted(labels) != entries or sorted(publics) != entries:
        raise ValueError("Unexpected GF1FRAME entries")
    return pairs


def guarded_section(name, original, candidate, frame):
    """Compose a complete CODE section from Watcom and TASM before relocation."""
    layout = FRAMES[name]
    expected = omf_contributions.contributions(name, original, empty_suffix=far_suffix(name))
    compiled = omf_contributions.contributions(name, candidate, empty_suffix=far_suffix(name))
    parts, labels, publics, _, fields = compiled
    if (len(parts[0]["data"]) != layout.size or len(fields) != layout.fields
            or (1, layout.start, layout.symbol) not in publics
            or (1, layout.end, layout.following) not in publics
            or any(seg == 1 and layout.start < at < layout.end for seg, at, _ in labels)):
        raise ValueError(f"Unexpected {name} procedure or member layout")
    if (parts[1:] != expected[0][1:]
            or (parts[0] | {"data": None}) != (expected[0][0] | {"data": None})
            or compiled[1:] != expected[1:]):
        raise ValueError(f"{name} metadata, data or ordered fields differ")
    code, refs, entries, _ = link.read_section(candidate, 1)
    code_data(name, code, refs, entries)
    _, original_refs, original_entries, _ = link.read_section(original, 1)
    if refs != original_refs or entries != original_entries:
        raise ValueError(f"{name} CODE bindings or entries differ")
    pieces = []
    cursor = 0
    for at, old, new in frame_pairs(frame)[name]:
        end = at + FRAME_MOV
        if (at < cursor or not layout.start <= at < end <= layout.end
                or code[at:end] != old or any(f.segment == 1 and f.offset < end
                                              and f.offset + f.width > at for f in fields)):
            raise ValueError(f"Unexpected {name} compiler instruction or field at {at:#x}")
        pieces.extend((code[cursor:at], new))
        cursor = end
    pieces.append(code[cursor:])
    placed = bytearray().join(pieces)
    if placed != expected[0][0]["data"]:
        raise ValueError(f"{name} assembled CODE differs")
    return placed, refs, entries
