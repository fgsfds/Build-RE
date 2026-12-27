"""Test SpaceWare object identity, packet direction and four-edition bindings."""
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
    # Synthetic bodies retain only the position and kind of each operand.
    unit = omf.SPACEWARE_UNITS[stem]
    code = bytearray(unit.size)
    code[0], code[-1] = 0x68, 0xc3
    for f in unit.bindings:
        if f.kind == "rel32":
            code[f.offset-1] = 0xe8
    return replace(unit, digest=hashlib.sha256(code).hexdigest()), bytes(code)


class SpaceWareTests(unittest.TestCase):
    def test_complete_objects(self):
        self.assertEqual(sum(u.size for u in omf.SPACEWARE_UNITS.values()), 1408)
        for stem in omf.SPACEWARE_UNITS:
            unit, code = fixture(stem)
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            self.assertEqual(entry, build_c.spaceware_entry(stem))
            self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-4r", "-mf", "-od"))
            self.assertNotIn("inline_ranges", entry)
            self.assertEqual(unit.bindings[0].symbol, "__CHK")
            self.assertEqual(unit.bindings[0].offset, 6)
            self.assertEqual(unit.bss_size is None, stem.startswith("driver_function_"))
            with self.subTest(stem=stem), patch.dict(omf.SPACEWARE_UNITS, {stem: unit}):
                shape = omf.flat_unit_records(unit, code)
                public = unit.publics[0][0]
                fragment = omf.extract_mixed_leaf(module(shape), public, entry["mixed32"])
                self.assertEqual((fragment.stem, fragment.data), (stem, code))
                for record in (0x8c, 0x91, 0x99, 0x9d, 0xa1):
                    bad = list(shape)
                    i = next(i for i, (t, _) in enumerate(shape) if t == record)
                    tag, body = bad[i]
                    bad[i] = tag, body[:-1] + bytes([body[-1] ^ 1])
                    with self.assertRaises(ValueError):
                        omf.extract_spaceware(module(bad), public, unit.bindings)
                with self.assertRaises(ValueError):
                    omf.extract_spaceware(module(shape), public, unit.bindings[1:])
                with self.assertRaises(ValueError):
                    omf.extract_spaceware(module(shape)[:-1], public, unit.bindings)

    def test_same_operands_do_not_identify_an_entry(self):
        for left, right in (("copy_to_driver", "copy_from_driver"), ("driver_function_1f", "driver_function_20")):
            unit, code = fixture(left)
            other = omf.SPACEWARE_UNITS[right]
            self.assertEqual(unit.bindings, other.bindings)
            self.assertNotEqual(omf.SPACEWARE_UNITS[left].digest, other.digest)
            with patch.dict(omf.SPACEWARE_UNITS, {right: fixture(right)[0]}), self.assertRaises(ValueError):
                omf.extract_spaceware(module(omf.flat_unit_records(unit, code)), other.publics[0][0], unit.bindings)

    def test_manifest_destinations(self):
        manifest = json.loads((ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"]:
            sources = {manifest["assemblies"][p["assembly"]]["source"]: p for p in image["pieces"]}
            if image["program"] == "75.EXE":
                continue
            key = image["version"], image["program"]
            for stem in omf.SPACEWARE_UNITS:
                path = f"src/game/{stem}.asm"
                piece = sources[path]
                args = manifest["assemblies"][piece["assembly"]]["defines"]
                unit, code = fixture(stem)
                fragment = omf.SpaceWareFragment(code, unit.bindings, stem)
                with self.subTest(stem=stem, key=key), patch.dict(omf.SPACEWARE_UNITS, {stem: unit}):
                    bound = fragment.bind(args)
                    for f in unit.bindings:
                        v = int.from_bytes(bound[f.offset:f.offset+4], "little", signed=f.kind == "rel32")
                        if f.kind == "rel32":
                            self.assertEqual(piece["offset"] + f.offset + 4 + v, sources[f.target_source]["offset"])
                        elif f.define == "DRIVER_BUFFER_SEGMENT":
                            self.assertEqual(v, qc.MAP_LOAD_LAYOUT[key][6] + 0x117c)
                        elif f.define == "DRIVER_INTERRUPT":
                            self.assertEqual(v, qc.ENGINE_DATA_LAYOUT[key][0] + 948)
                        else:
                            data = sources["src/game/engine_data.asm"]["offset"] - qc.ENGINE_DATA_LAYOUT[key][0]
                            self.assertEqual(data + v, sources[f.target_source]["offset"] + qc.SPACEWARE_MESSAGES[f.define][0])
                    for bad in (args[1:], args + args, args + ["-DOTHER=0"]):
                        with self.assertRaises(ValueError):
                            fragment.bind(bad)
                    with self.assertRaises(ValueError):
                        replace(fragment, bindings=unit.bindings[1:]).bind(args)
                    with self.assertRaises(ValueError):
                        replace(fragment, data=code[:-1]).bind(args)
        with self.assertRaises(ValueError):
            qc.qualify_spaceware(None, {"src/game/copy_to_driver.asm": object()})
