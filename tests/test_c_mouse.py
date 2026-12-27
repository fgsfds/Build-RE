"""Validate mouse record addends, far entry and all four symbolic placements."""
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
    unit = omf.MOUSE_UNITS[stem]
    code = bytearray(unit.size)
    code[-1] = 0xcb if stem == "mouse_callback_entry" else 0xc3
    for f in unit.bindings:
        if f.kind == "rel32":
            code[f.offset-1] = 0xe8
        else:
            code[f.offset:f.offset+4] = f.symbol_addend.to_bytes(4, "little")
    return replace(unit, digest=hashlib.sha256(code).hexdigest()), bytes(code)


class MouseTests(unittest.TestCase):
    def test_objects(self):
        self.assertEqual(sum(u.size for u in omf.MOUSE_UNITS.values()), 1540)
        for stem in omf.MOUSE_UNITS:
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            self.assertEqual(entry, build_c.mouse_entry(stem))
            self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-4r", "-mf", "-s", "-od"))
            self.assertNotIn("inline_ranges", entry)
            unit, code = fixture(stem)
            with self.subTest(stem=stem), patch.dict(omf.MOUSE_UNITS, {stem: unit}):
                shape = omf.flat_unit_records(unit, code)
                public = unit.publics[0][0]
                obj = module(shape)
                fragment = omf.extract_mixed_leaf(obj, public, entry["mixed32"])
                self.assertEqual(fragment, omf.MouseFragment(code, unit.bindings, stem))
                for record in (0x8c, 0x9d, 0xa1, 0x91):
                    changed = list(shape)
                    i = next(i for i, (t, _) in enumerate(shape) if t == record)
                    tag, body = changed[i]
                    changed[i] = tag, body[:-1] + bytes([body[-1] ^ 1])
                    with self.assertRaises(ValueError):
                        omf.extract_mouse(module(changed), public, unit.bindings)
                with self.assertRaises(ValueError):
                    omf.extract_mouse(obj, public, unit.bindings[:-1])
                with self.assertRaises(ValueError):
                    omf.extract_mouse(obj, "lot7p_detect_spaceware_", unit.bindings)
        with self.assertRaises(ValueError):
            qc.qualify_mouse(None, {"src/game/mouse_callback_entry.asm": object()})

    def test_all_destinations(self):
        manifest = json.loads((ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"]:
            if image["program"] == "75.EXE":
                continue
            key = image["version"], image["program"]
            sources = {manifest["assemblies"][p["assembly"]]["source"]: p for p in image["pieces"]}
            for stem in omf.MOUSE_UNITS:
                piece = sources[f"src/game/{stem}.asm"]
                args = manifest["assemblies"][piece["assembly"]]["defines"]
                unit, code = fixture(stem)
                fragment = omf.MouseFragment(code, unit.bindings, stem)
                with self.subTest(stem=stem, key=key), patch.dict(omf.MOUSE_UNITS, {stem: unit}):
                    bound = fragment.bind(args)
                    for f in fragment.bindings:
                        v = int.from_bytes(bound[f.offset:f.offset+4], "little", signed=f.kind == "rel32")
                        if f.kind == "rel32":
                            extra = 608 if f.symbol == "__GETDS" else 0
                            self.assertEqual(piece["offset"] + f.offset + 4 + v,
                                             sources[f.target_source]["offset"] + extra)
                        elif f.define == "MOUSE_CALLBACK_ENTRY":
                            mapping = qc.MAP_LOAD_LAYOUT[key]
                            self.assertEqual(v, mapping[0] + mapping[3] + 0x84a0 + 617)
                        elif f.define == "MOUSE_EXTENSION_BYTE":
                            self.assertEqual(v, qc.ENGINE_DATA_LAYOUT[key][0] + 952)
                        else:
                            self.assertEqual(v, qc.MAP_LOAD_LAYOUT[key][6] + qc.MOUSE_SLOTS[f.define])
                    for bad in (args[1:], args + args, args + ["-DOTHER=0"]):
                        with self.assertRaises(ValueError):
                            fragment.bind(bad)
                    if stem == "initialize_mouse_extension":
                        values = omf.flat_defines(args, {"CODE_BASE", *(f.define for f in fragment.bindings)})
                        for name in ("MOUSE_PACKET_SELECTOR", "MOUSE_ALLOCATION_SEGMENT", "MOUSE_SELECTOR_WINDOW"):
                            with self.assertRaises(ValueError):
                                fragment.bind({**values, name: values[name] + 2})

    def test_handler_code_reference(self):
        opcode = bytes.fromhex("c745f0")
        instruction = opcode + (0x1aff5).to_bytes(4, "little")
        qc.check_handler_address(instruction, [[(3, 1, 0x1aff5, 4)]], 0, 3, opcode, 0x1aff5)
        for wrong in ([], [(3, 2, 0x1aff5, 4)], [(3, 1, 0x1aff5, 2)], [(3, 1, 0x1aff6, 4)]):
            with self.assertRaises(ValueError):
                qc.check_handler_address(instruction, [wrong], 0, 3, opcode, 0x1aff5)
        with self.assertRaises(ValueError):
            qc.check_handler_address(instruction, [[(3, 1, 0x1aff5, 4)]], 0, 3, b"\xc6\x45\xf0", 0x1aff5)
