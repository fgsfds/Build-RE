"""Verify the two remaining register choices and the branches crossing them."""
from dataclasses import replace
from pathlib import Path
import subprocess
import tempfile

from omf_contributions import symbolic
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
from rdh import ROOT


# Offsets in move_actor_, compiled length and placed length. Count complete
# instructions on both sides, including unchanged bytes within each guard.
GUARDS = (
    (0x2fe, 6, 6), (0x313, 2, 2), (0x31f, 2, 2),
    (0x321, 24, 22),
    (0x50f, 6, 6), (0x51f, 6, 6), (0x55d, 5, 5), (0x57a, 5, 5),
    (0x63d, 6, 6), (0x7ef, 6, 6), (0x7ff, 6, 6), (0x809, 6, 6), (0x875, 5, 5),
    (0x8a4, 40, 45),
)
GROUPS = [("DGROUP", (2, 3, 4, 5)), ("FLAT", ())]


def assemble(nasm):
    source = ROOT / "src/move_actor_layout.asm"
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "move.obj"
        subprocess.run([str(nasm), "-f", "obj", "-Ox", "-Werror", "-o", str(obj), str(source)],
                       check=True, timeout=30)
        return obj.read_bytes()


def check_fields(text, fields, names, expected, relative):
    """Require nonoverlapping 32-bit FLAT references in compiler order."""
    if (len(fields) != expected or sum(f.relative for f in fields) != relative
            or fields[0].offset < 0 or fields[-1].offset + fields[-1].width > len(text)
            or any(a.offset + a.width > b.offset for a, b in zip(fields, fields[1:]))
            or any(f.segment != 1 or f.width != 4 or f.location != 9 or f.frame != (1, 2)
                   or f.target[0] != 2 or not 0 < f.target[1] < len(names)
                   or f.displacement for f in fields)):
        raise ValueError("Unexpected move_actor fields")


def pairs(blob):
    """Read both sides from NASM, preserving ordered FLAT operands and addends."""
    groups = []
    sections, labels = read_object(blob, groups=groups)
    if (groups != GROUPS or labels or len(sections) != 6
            or sections[1]["cls"] != "CODE" or any(s["data"] for s in sections[2:])):
        raise ValueError("Unexpected move_actor layout sections")
    text = bytes(sections[1]["data"])
    fields = read_fixups(blob)
    names = read_externals(blob)
    if len(text) != sum(a + b for _, a, b in GUARDS):
        raise ValueError("Unexpected move_actor layout size")
    check_fields(text, fields, names, 10, 0)
    fields = symbolic(fields, names)

    def portion(pos, size):
        part = text[pos:pos + size]
        local = [replace(f, offset=f.offset - pos) for f in fields if pos <= f.offset < pos + size]
        if any(f.offset + f.width > size for f in local):
            raise ValueError("Split move_actor layout field")
        return part, local

    cursor = 0
    result = []
    for offset, before, after in GUARDS:
        old, left = portion(cursor, before)
        new, right = portion(cursor + before, after)
        cursor += before + after
        if (len(left) != len(right)
                or any(replace(f, offset=g.offset) != g or
                       old[f.offset:f.offset + 4] != new[g.offset:g.offset + 4]
                       for f, g in zip(left, right))):
            raise ValueError("Changed move_actor layout operand")
        result.append((offset, old, new, left, right))
    return result


def place(code, fields, externals, blob):
    """Keep every Watcom fixup in order. Only its source offset may change."""
    if len(code) != 3237:
        raise ValueError("Unexpected move_actor input size")
    check_fields(code, fields, externals, 197, 27)
    code = bytes(code)
    # Start at the last guard so the remaining offsets stay in compiler coordinates.
    for start, old, new, left, right in reversed(pairs(blob)):
        end = start + len(old)
        if code[start:end] != old:
            raise ValueError(f"Unexpected move_actor encoding at {start:#x}")
        inside = [replace(f, offset=f.offset - start) for f in fields
                  if f.offset < end and f.offset + f.width > start]
        if symbolic(inside, externals) != left:
            raise ValueError(f"Unexpected move_actor operands at {start:#x}")
        sites = {start + f.offset: start + g.offset for f, g in zip(left, right)}

        def move(f):
            if f.offset < start:
                return f
            if f.offset < end:
                return replace(f, offset=sites[f.offset])
            return replace(f, offset=f.offset + len(new) - len(old))

        fields = [move(f) for f in fields]
        code = code[:start] + new + code[end:]
    return code, fields
