"""Strict OMF and LTART edition checks for the prologue player loop."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


def fixture(stem):
    # Use synthetic instructions so the tests need no private images.
    original = omf.PROLOGUE_UNITS[stem]
    code = bytearray(original.size)
    for field in original.bindings:
        if field.kind == "rel32":
            opcode = omf.prologue_opcode(field)
            code[field.offset-len(opcode):field.offset] = opcode
        code[field.offset:field.offset+4] = field.symbol_addend.to_bytes(4, "little")
    unit = replace(original, digest=hashlib.sha256(code).hexdigest())
    return unit, bytes(code)


class PrologueObjects(unittest.TestCase):
    def test_strict_public_and_operand_records(self):
        for stem in omf.PROLOGUE_UNITS:
            unit, code = fixture(stem)
            public = unit.publics[0][0]
            shape = omf.flat_unit_records(unit, code)
            with self.subTest(stem=stem), patch.dict(omf.PROLOGUE_PUBLICS, {public: unit}):
                def extract(blob):
                    return omf.extract_prologue(blob, public, unit.bindings)

                self.assertEqual(extract(module(shape)).data, code)
                for record in (0x8c, 0x91, 0x9d, 0xa1):
                    bad = list(shape)
                    index = next(i for i, (tag, _) in enumerate(shape) if tag == record)
                    tag, body = shape[index]
                    bad[index] = (tag, body[:-1] + bytes([body[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        extract(module(bad))
                with self.assertRaises(ValueError):
                    extract(module(shape)[:-1])
                with self.assertRaises(ValueError):
                    omf.extract_prologue(module(shape), public, unit.bindings[1:])
                with self.assertRaises(ValueError):
                    omf.check_prologue_code(omf.PROLOGUE_UNITS[stem], code)

    def test_bind_all_manifest_operands_once(self):
        manifest = json.loads((ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem in omf.PROLOGUE_UNITS:
            path = f"src/game/{stem}.asm"
            entry = build_c.REPLACEMENTS[path]
            self.assertEqual(entry, build_c.prologue_entry(stem))
            self.assertEqual(entry.get("inline_ranges", []), [[13, 2]] if stem == "prologue_sequence" else [])
            unit, code = fixture(stem)
            fragment = omf.PrologueFragment(code, unit.bindings)
            count = 0
            for image in manifest["images"]:
                sources = {manifest["assemblies"][p["assembly"]]["source"]: p for p in image["pieces"]}
                if image["program"] != "LTART000.DAT":
                    self.assertNotIn(path, sources)
                    continue
                source = sources[path]
                defines = manifest["assemblies"][source["assembly"]]["defines"]
                with self.subTest(name=stem, version=image["version"]), patch.dict(omf.PROLOGUE_UNITS, {stem: unit}):
                    bound = fragment.bind(defines)
                    for f in unit.bindings:
                        actual = int.from_bytes(bound[f.offset:f.offset+4], "little", signed=f.kind == "rel32")
                        if f.kind == "rel32":
                            owner, entry_offset = qc.PROLOGUE_CALLS[f.define]
                            callee = sources[f"src/game/{owner}.asm"]["offset"] + entry_offset
                            self.assertEqual(source["offset"] + f.offset + 4 + actual, callee)
                        else:
                            name = "SPRITES" if f.define.startswith("SPRITE_") else f.define
                            value = qc.PROLOGUE_GLOBALS[name][count]
                            if f.define == "INPUT_STATE":
                                self.assertIn(f.symbol_addend, (1, 57, 28, 156))
                            if f.define in omf.PROLOGUE_MEMBERS:
                                self.assertEqual(f.symbol_addend, omf.PROLOGUE_MEMBERS[f.define])
                            if f.define not in omf.PROLOGUE_MEMBERS or name == "SPRITES":
                                value += f.symbol_addend
                            self.assertEqual(actual, value)
                    if stem == "prologue_spawn":
                        moved = ["-DSPRITE_Y=1" if d.startswith("-DSPRITE_Y=") else d for d in defines]
                        with self.assertRaisesRegex(ValueError, "sprite fields"):
                            fragment.bind(moved)
                    for args in (defines[1:], defines * 2, defines + ["-DUNUSED=0"]):
                        with self.assertRaises(ValueError):
                            fragment.bind(args)
                    with self.assertRaises(ValueError):
                        omf.PrologueFragment(code, unit.bindings[:-1]).bind(defines)
                count += 1
            self.assertEqual(count, 2)

    def test_interpolation_has_matching_reads_and_writes(self):
        tick, view = (omf.PROLOGUE_UNITS[f"prologue_{s}"] for s in ("tick", "view"))
        for name, (store, _, read, _) in qc.PROLOGUE_INTERPOLATION.items():
            for unit, site in ((tick, store), (view, read)):
                field, = (f for f in unit.bindings if f.offset == site)
                self.assertEqual(field.define, name)
                self.assertEqual(field.kind, "abs32")
        self.assertEqual(tick.publics[1], ("lot7p_prologue_sound_volume_", 193))
        with self.assertRaises(ValueError):
            qc.prologue_entries(b"", (), 0, lambda name: 0, 0)
