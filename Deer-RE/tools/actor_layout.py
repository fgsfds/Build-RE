"""Check instruction pairs for actor movement, scripts and rasterizer loops."""
from dataclasses import dataclass, replace
from pathlib import Path
import struct
import subprocess
import tempfile

from omf_contributions import symbolic
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
from rdh import ROOT


@dataclass(frozen=True)
class Layout:
    source: str
    size: int
    fields: int
    calls: int
    internal: int
    operands: int
    guards: tuple


# Six switch tables precede the interpreter. Their entries refer to
# offsets within the same code segment as the guarded instructions.
SCRIPT_DISPATCH = struct.Struct("<179I")


# Each guard records the Watcom offset, compiled length and placed length.
# Charge complete instructions, including unchanged bytes within each guard.
LAYOUTS = {
    # Stretch uses all four compiler-generated stores to patch the
    # fractional steps in the loop. The target addresses stay in order.
    "stretchhline": Layout(
        source="stretchhline_layout.asm",
        size=214, fields=4, calls=0, internal=0, operands=0,
        guards=(
            (1, 9, 5), (19, 3, 2), (26, 2, 0), (35, 2, 0),
            (40, 18, 4), (60, 16, 2), (98, 3, 2), (103, 16, 8),
            (121, 24, 8), (151, 16, 6), (169, 4, 2), (175, 24, 8),
            (203, 2, 2), (207, 2, 2), (209, 3, 0),
        )),
    # The eight slab paths have distinct writable palette and stride
    # operands. Split at every branch entry, including the two exits.
    "drawslab": Layout(
        source="drawslab_layout.asm",
        size=572, fields=0, calls=0, internal=0, operands=0,
        guards=(
            (0, 24, 1), (27, 2, 6), (29, 58, 29), (87, 2, 0),
            (89, 19, 7), (110, 15, 10), (127, 21, 11), (149, 2, 0),
            (155, 2, 4), (157, 15, 7), (174, 11, 9), (195, 4, 0),
            (201, 19, 11), (221, 2, 0), (224, 25, 18), (249, 11, 9),
            (263, 26, 22), (289, 10, 9), (300, 18, 7), (318, 11, 9),
            (332, 13, 6), (347, 15, 18), (362, 12, 10), (374, 12, 3),
            (386, 11, 9), (400, 8, 6), (418, 6, 0), (426, 16, 27),
            (446, 18, 7), (464, 11, 9), (478, 13, 6), (493, 15, 18),
            (508, 9, 5), (517, 15, 7), (534, 31, 20), (565, 7, 2),
        )),
    # The slope loop retains both X additions directly. Each paired
    # Y step changes ADD to ADC with the same ordered FLAT reference.
    "slopevlin2": Layout(
        source="slopevlin_layout.asm",
        size=169, fields=4, calls=0, internal=0, operands=2,
        guards=(
            (1, 8, 2), (9, 20, 11), (35, 25, 14), (66, 29, 9),
            (101, 26, 12), (133, 12, 0), (147, 15, 12), (164, 4, 0),
        )),
    # The rotating line patches the dword store before the byte store.
    # Keep both references and all five height masks in Watcom code.
    "rhlineasm4": Layout(
        source="rhlineasm4_layout.asm",
        size=498, fields=2, calls=0, internal=0, operands=0,
        guards=(
            (1, 19, 9), (42, 7, 16), (49, 24, 28), (79, 59, 8),
            (139, 11, 8), (152, 6, 6), (158, 28, 22), (192, 19, 0),
            (213, 50, 28), (269, 19, 6), (290, 18, 0), (311, 34, 22),
            (351, 19, 0), (372, 50, 28), (428, 23, 6), (453, 29, 6),
            (485, 6, 6), (491, 5, 0),
        )),
    # The masked line writes its own destination displacement. Keep the
    # entire store, including its original FLAT operand, in Watcom code.
    "rmhlineasm4": Layout(
        source="rmhline_layout.asm",
        size=149, fields=1, calls=0, internal=0, operands=0,
        guards=(
            (1, 15, 5), (29, 7, 13), (38, 19, 20), (63, 40, 0),
            (106, 17, 14), (123, 8, 0), (133, 7, 3), (140, 7, 0),
        )),
    # Watcom owns both horizontal steps and the column palette store.
    "prohlineasm4": Layout(
        source="prohline_layout.asm",
        size=64, fields=2, calls=0, internal=0, operands=0,
        guards=((1, 2, 6), (8, 6, 0), (31, 10, 8), (60, 2, 2))),
    "tvlineasm1": Layout(
        source="tvline_layout.asm",
        size=55, fields=1, calls=0, internal=0, operands=0,
        guards=(
            (1, 4, 4), (12, 5, 9), (23, 8, 8), (33, 7, 6),
            (40, 2, 4), (49, 2, 3), (53, 1, 0),
        )),
    # These columns have no OMF operands. Zero placed lengths check
    # discarded stack instructions without charging any output.
    "vlineasm1": Layout(
        source="vline_layout.asm",
        size=58, fields=0, calls=0, internal=0, operands=0,
        guards=(
            (1, 7, 0), (19, 3, 3), (31, 10, 2),
            (42, 3, 4), (47, 4, 3), (53, 4, 0),
        )),
    "mvlineasm1": Layout(
        source="mvline_layout.asm",
        size=48, fields=0, calls=0, internal=0, operands=0,
        guards=(
            (1, 6, 0), (9, 3, 0), (14, 2, 3), (22, 5, 6),
            (29, 1, 2), (36, 5, 6), (43, 4, 0),
        )),
    "move_actor": Layout(
        source="move_actor_layout.asm",
        size=3237, fields=197, calls=27, internal=0, operands=5,
        guards=(
            (0x2fe, 6, 6), (0x313, 2, 2), (0x31f, 2, 2),
            (0x321, 24, 22),
            (0x50f, 6, 6), (0x51f, 6, 6), (0x55d, 5, 5), (0x57a, 5, 5),
            (0x63d, 6, 6), (0x7ef, 6, 6), (0x7ff, 6, 6), (0x809, 6, 6), (0x875, 5, 5),
            (0x8a4, 40, 45),
        )),
    # Interpreter offsets exclude the unused standalone conditional helper.
    "script_execute": Layout(
        source="script_facing.asm",
        size=23054, fields=1832, calls=239, internal=185, operands=11,
        guards=(
            (0x2227, 3, 3), (0x3700, 27, 26),
            (0x46bd, 42, 42), (0x46eb, 12, 12),
            (0x4706, 15, 15), (0x471b, 19, 19),
            (0x4758, 6, 6), (0x4760, 6, 6), (0x4771, 5, 5),
        )),
}
GROUPS = [("DGROUP", (2, 3, 4, 5)), ("FLAT", ())]
RASTER_OPERANDS = {
    "stretchhline": (
        (77, "_stretch_low_1"), (82, "_stretch_low_2"),
        (87, "_stretch_low_3"), (92, "_stretch_low_4"),
    ),
    "slopevlin2": (
        (31, "_renderer_slope_x1"), (45, "_renderer_slope_y1"),
        (97, "_renderer_slope_x2"), (120, "_renderer_slope_y2"),
    ),
    "rhlineasm4": ((27, "_rotate_quad_patch"), (36, "_rotate_tail_patch")),
    "rmhlineasm4": ((23, "_rm_dest_patch"),),
    "prohlineasm4": ((46, "_renderer_hline_xinc"), (52, "_renderer_hline_yinc")),
    "tvlineasm1": ((8, "_tv_palette_patch"),),
}


def assemble(name, nasm):
    source = ROOT / "src" / LAYOUTS[name].source
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "layout.obj"
        subprocess.run([str(nasm), "-f", "obj", "-Ox", "-Werror", "-o", str(obj), str(source)],
                       check=True, timeout=30)
        return obj.read_bytes()


def check_fields(name, text, fields, names, expected, relative, internal=0):
    """Require nonoverlapping 32-bit FLAT references in compiler order."""
    if not expected:
        if fields or relative or internal or names != [None]:
            raise ValueError(f"Unexpected {name} fields")
        return

    def valid_target(f):
        if f.target == (0, 1):
            return not f.relative
        return f.target[0] == 2 and 0 < f.target[1] < len(names)

    if (len(fields) != expected or sum(f.relative for f in fields) != relative
            or sum(f.target == (0, 1) for f in fields) != internal
            or fields[0].offset < 0 or fields[-1].offset + fields[-1].width > len(text)
            or any(a.offset + a.width > b.offset for a, b in zip(fields, fields[1:]))
            or any(f.segment != 1 or f.width != 4 or f.location != 9 or f.frame != (1, 2)
                   or not valid_target(f) or f.displacement for f in fields)):
        raise ValueError(f"Unexpected {name} fields")


def pairs(name, blob):
    """Read both sides from NASM, preserving ordered FLAT operands and addends."""
    layout = LAYOUTS[name]
    groups = []
    sections, labels = read_object(blob, groups=groups)
    if (groups != GROUPS or labels or len(sections) != 6
            or sections[1]["cls"] != "CODE" or any(s["data"] for s in sections[2:])):
        raise ValueError(f"Unexpected {name} layout sections")
    text = bytes(sections[1]["data"])
    fields = read_fixups(blob)
    names = read_externals(blob)
    if len(text) != sum(a + b for _, a, b in layout.guards):
        raise ValueError(f"Unexpected {name} layout size")
    check_fields(name, text, fields, names, layout.operands * 2, 0)
    fields = symbolic(fields, names)

    def portion(pos, size):
        part = text[pos:pos + size]
        local = [replace(f, offset=f.offset - pos) for f in fields if pos <= f.offset < pos + size]
        if any(f.offset + f.width > size for f in local):
            raise ValueError(f"Split {name} layout field")
        return part, local

    cursor = 0
    result = []
    for offset, before, after in layout.guards:
        old, left = portion(cursor, before)
        new, right = portion(cursor + before, after)
        cursor += before + after
        if (len(left) != len(right)
                or any(replace(f, offset=g.offset) != g or
                       old[f.offset:f.offset + 4] != new[g.offset:g.offset + 4]
                       for f, g in zip(left, right))):
            raise ValueError(f"Changed {name} layout operand")
        result.append((offset, old, new, left, right))
    return result


def place(name, code, fields, externals, blob):
    """Keep every Watcom fixup in order. Only its source offset may change."""
    layout = LAYOUTS[name]
    if len(code) != layout.size:
        raise ValueError(f"Unexpected {name} input size")
    check_fields(name, code, fields, externals, layout.fields, layout.calls, layout.internal)
    if name in RASTER_OPERANDS:
        expected = RASTER_OPERANDS[name]
        if (len(externals) != len(expected) + 1
                or any(f.offset != pos or f.target != (2, key) or any(code[pos:pos + 4])
                       for f, (pos, key) in zip(symbolic(fields, externals), expected))):
            raise ValueError(f"Unexpected {name} raster operands")
    code = bytes(code)
    dispatch = SCRIPT_DISPATCH.unpack_from(code) if name == "script_execute" else None
    # Start at the last guard so the remaining offsets stay in compiler coordinates.
    for start, old, new, left, right in reversed(pairs(name, blob)):
        end = start + len(old)
        if dispatch is not None:
            if start < SCRIPT_DISPATCH.size or any(start <= t < end for t in dispatch):
                raise ValueError("Script register guard overlaps dispatch data or an entry")
            if len(new) != len(old):
                delta = len(new) - len(old)
                dispatch = tuple(t + delta if t >= end else t for t in dispatch)
        if code[start:end] != old:
            raise ValueError(f"Unexpected {name} encoding at {start:#x}")
        inside = [replace(f, offset=f.offset - start) for f in fields
                  if f.offset < end and f.offset + f.width > start]
        if symbolic(inside, externals) != left:
            raise ValueError(f"Unexpected {name} operands at {start:#x}")
        sites = {start + f.offset: start + g.offset for f, g in zip(left, right)}

        def move(f):
            if f.offset < start:
                return f
            if f.offset < end:
                return replace(f, offset=sites[f.offset])
            return replace(f, offset=f.offset + len(new) - len(old))

        fields = [move(f) for f in fields]
        code = code[:start] + new + code[end:]
    if dispatch is not None:
        code = SCRIPT_DISPATCH.pack(*dispatch) + code[SCRIPT_DISPATCH.size:]
    return code, fields
