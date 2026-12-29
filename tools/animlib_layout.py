"""Watcom ANIMLIB.C contribution, including the state and literal segments."""
from dataclasses import replace
from struct import unpack_from

from rdh import OBJECTS


BASE = 0x2F510
SIZE = 1043
LITERALS = 0xA3A00
STATE = 0xA9DF4
DATA = (("animation_literals", LITERALS, 139), ("animation_state", STATE, 8))
OWNER = "check_anim_started"
DECODER = "play_run_skip_dump"
ENTRIES = {
    OWNER: 0, "find_page": 32, "load_page": 128, DECODER: 284,
    "render_frame": 416, "draw_frame": 576, "anim_load": 656, "anim_free": 852,
    "anim_num_frames": 880, "anim_draw_frame": 908, "anim_get_palette": 1016,
}
GROUP = tuple((name, name + "_", offset) for name, offset in ENTRIES.items())
# Relative calls leave no LE records. These are the operand positions in _TEXT.
CALLS = {
    19: "Error_", 47: "check_anim_started_", 145: "check_anim_started_",
    220: "mc_checked_copy_", 268: "mc_checked_copy_", 433: "check_anim_started_",
    561: "play_run_skip_dump_", 589: "check_anim_started_", 614: "find_page_",
    624: "load_page_", 643: "render_frame_", 739: "mc_checked_copy_",
    837: "mc_checked_copy_", 889: "check_anim_started_", 922: "check_anim_started_",
    960: "draw_frame_", 983: "draw_frame_", 1025: "check_anim_started_",
}


def data_spans(compiled):
    """The caller supplies the state buffer. Only its pointer and flag are stored."""
    _, _, _, sections, _ = compiled
    if [part["name"] for part in sections[1:]] != ["_TEXT", "CONST", "CONST2", "_DATA", "_BSS"]:
        raise ValueError("Unexpected animation sections")
    if sections[3]["data"] or sections[5]["data"] or any(sections[4]["data"]):
        raise ValueError("Unexpected extra animation data")
    spans = []
    for (name, address, size), part in zip(DATA, (sections[2], sections[4])):
        if (part["cls"] != "DATA" or len(part["data"]) != size
                or part["initialized"] != b"\1" * size):
            raise ValueError(f"Unexpected {name} extent")
        spans.append((name, address, bytes(part["data"]), {}))
    return spans


def split(name, compiled, spans, alignments):
    """Keep all eleven entries independently selectable, including the native decoder."""
    code, fixes, externals, _, publics = compiled
    labels = [(1, pos, symbol) for _, symbol, pos in GROUP]
    labels.extend(((4, 0, "_anim"), (4, 4, "_anim_started")))
    if publics != labels or len(code) != SIZE:
        raise ValueError("Unexpected animation publics or CODE size")

    expected = {off: (symbol, True, 0) for off, symbol in CALLS.items()}
    state = {STATE - OBJECTS[2].base: "_anim", STATE + 4 - OBJECTS[2].base: "_anim_started"}
    for entry, start in ENTRIES.items():
        address, size, refs = spans[entry]
        if address != BASE + start:
            raise ValueError("Wrong animation entry address")
        gap = alignments.get(entry + "_padding")
        if gap and gap.compiler:
            stop = start + size
            if gap.address != BASE + stop or code[stop:stop + len(gap.payload)] != gap.payload:
                raise ValueError("Wrong animation interprocedural alignment")
        for site, (kind, flags, obj, target) in refs.items():
            if (kind, flags, obj) != (7, 0, 3) or not address <= site <= address + size - 4:
                raise ValueError("Unexpected animation LE field")
            if target in state:
                row = state[target], False, 0
            else:
                offset = target + OBJECTS[2].base - LITERALS
                if not 0 <= offset < DATA[0][2]:
                    raise ValueError("Wrong animation literal offset")
                row = "CONST", False, offset
            expected[site - BASE] = row

    if len(expected) != 49 or [f.offset for f in fixes] != sorted(expected):
        raise ValueError("Wrong animation operand order")
    for fix in fixes:
        symbol, relative, value = expected[fix.offset]
        if symbol == "CONST":
            bound = fix.target == (0, 2)
        else:
            method, index = fix.target
            bound = method == 2 and 0 < index < len(externals) and externals[index] == symbol
        if (not bound or fix.segment != 1 or fix.frame != (1, 2) or fix.relative != relative
                or (relative and code[fix.offset - 1] != 0xe8)
                or fix.width != 4 or fix.location != 9 or fix.displacement
                or unpack_from("<I", code, fix.offset)[0] != value):
            raise ValueError(f"Unexpected animation operand at {fix.offset:#x}")
    start = ENTRIES[name]
    end = start + spans[name][1]
    return code[start:end], [replace(f, offset=f.offset - start) for f in fixes if start <= f.offset < end]
