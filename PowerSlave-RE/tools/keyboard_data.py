"""Typed keyboard fields from pinned public declarations and Set-1 key codes."""
from hashlib import sha256
from pathlib import Path
import re
from struct import pack

SOURCES = Path(__file__).resolve().parent / "inputs" / "apogee-keyboard"
SOURCE_PINS = {
    "rott_isr.c": "ccf3b21864a06a64ffeb629a46d03776861e1ae5d9b89a19602e813f6c1ad65a",
    "duke_keyboard.h": "889777b1c40030e48bb32644f5e6e1bc80808edfe8d50492186cfaedf7ba6be0",
}
EXPECTED = (
    (10, "1bc775c825322f093a123aa0223a272e706917c91a8e80c2240039be49cd6b59"),
    (264, "0a4bc3c993af2de3ea970454886353f13856b3821d4d5a747cc89ad95183be7e"),
    (128, "415c9269d6b57585bee2da290aa6f842a2e2ea7e4ed92909eec274a9227a9a29"),
)
# PowerSlave logical order, verified through ScanStrings and the E0 consumer.
# Each physical value is the make-code byte following E0 in PC Set 1.
EXTENDED_KEYS = (
    ("Up", 0x48), ("Down", 0x50), ("Left", 0x4b), ("Right", 0x4d),
    ("Insert", 0x52), ("Delete", 0x53), ("N/A", None), ("Home", 0x47),
    ("End", 0x4f), ("PgUp", 0x49), ("PgDn", 0x51), ("RAlt", 0x38),
    ("RCtrl", 0x1d), ("Kpad/", 0x35), ("KpdEnt", 0x1c), ("PrtScn", 0x37),
)


def published_char_map(source, name):
    source = re.sub(r"//[^\r\n]*", "", source)
    declarations = re.findall(rf"\b{name}\[\]\s*=\s*\{{(.*?)\}}\s*[,;]", source, re.DOTALL)
    if len(declarations) != 1:
        raise ValueError("Missing published keyboard map: " + name)
    field = declarations[0]
    if re.sub(r"'[^']'|\d+|[\s,]+", "", field):
        raise ValueError("Unsupported keyboard character initializer")
    values = bytearray(ord(token[1]) if token.startswith("'") else int(token)
                       for token in re.findall(r"'[^']'|\d+", field))
    if len(values) != 128:
        raise ValueError("Keyboard map must contain 128 bytes")
    return values


def fields(sources=SOURCES):
    source = {}
    for name, digest in SOURCE_PINS.items():
        original = (sources / name).read_bytes()
        if sha256(original).hexdigest() != digest:
            raise ValueError("Published keyboard source failed pinned verification: " + name)
        source[name] = original.decode("ascii")
    rott, duke = source["rott_isr.c"], source["duke_keyboard.h"]
    constants = {name: int(value, 0) for name, value in re.findall(
        r"^#define\s+(\w+)[ \t]+(0x[0-9a-fA-F]+|[0-9]+)[ \t]*$", duke, re.MULTILINE)}
    if constants.get("MAXKEYBOARDSCAN") != 128 or not re.search(r"\bint\s+KeyboardStarted\s*=\s*false;", rott):
        raise ValueError("Invalid published keyboard state or capacity")
    if not re.search(r"\(\s*__interrupt\s+__far\s*\*oldkeyboardisr\)\s*\(\s*\)\s*=\s*NULL;", rott):
        raise ValueError("Missing null far ISR declaration")
    ctrl, num_lock = constants["sc_LeftControl"], constants["sc_NumLock"]
    pause = bytes((0xe1, ctrl, num_lock, 0xe1, ctrl | 0x80, num_lock | 0x80))
    maps = []
    for name in ("ASCIINames", "ShiftNames"):
        values = published_char_map(rott, name)
        # MACT gives these keypad keys their own characters in either shift mode.
        for key, char in (("sc_kpad_Period", ord(".")), ("sc_kpad_Slash", ord("/")),
                          ("sc_kpad_Enter", constants["asc_Enter"])):
            values[constants[key]] = char
        maps.append(bytes(values))
    extended = bytearray(128)
    for logical, (_, physical) in enumerate(EXTENDED_KEYS, constants["sc_Pause"] + 1):
        if physical is not None:
            if extended[physical]:
                raise ValueError("Duplicate physical extended key")
            extended[physical] = logical
    groups = (
        (("_KeyboardStarted", pack("<I", 0)), ("_PauseScanCode", pause)),
        (("_oldkeyboardisr", pack("<IH", 0, 0)), ("_ASCIINames", maps[0]), ("_ShiftNames", maps[1])),
        (("_ExtendedScanCodes", bytes(extended)),),
    )
    for part, group in enumerate(groups):
        body = b"".join(value for _, value in group)
        stored = body + (bytes((-len(body)) % 4) if part == 1 else b"")
        if (len(stored), sha256(stored).hexdigest()) != EXPECTED[part]:
            raise ValueError("Keyboard data failed independent reference pins")
    return groups


def packed_part(part):
    if type(part) is not int or not 0 <= part < 3:
        raise ValueError("Invalid keyboard data part")
    return b"".join(value for _, value in fields()[part])


def nasm_source(part):
    if type(part) is not int or not 0 <= part < 3:
        raise ValueError("Invalid keyboard data part")
    lines = ["; GPL-2.0-or-later; published typed keyboard declarations and Set-1 codes."]
    for label, value in fields()[part]:
        lines.append(label + ":")
        if label == "_KeyboardStarted":
            lines.append("    dd 0")
        elif label == "_oldkeyboardisr":
            lines.extend(("    dd 0 ; null ISR offset", "    dw 0 ; null ISR selector"))
        else:
            for start in range(0, len(value), 16):
                lines.append("    db " + ", ".join(map(str, value[start:start + 16])))
    if part == 1:
        lines.append("    times (-(CODE_ORG + ($ - $$))) & 3 db 0")
    return "\n".join(lines) + "\n"
