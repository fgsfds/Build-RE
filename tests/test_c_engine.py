"""Full engine objects, array relocations and independent code references."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


class EngineModules(unittest.TestCase):
    def test_exact_omf_order_and_external_names(self):
        self.assertEqual(set(omf.ENGINE_MODULES), set(qc.ENGINE_SPANS))
        for public, stem in omf.ENGINE_PUBLICS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-4r", "-mf", "-s"))
                shape = omf.engine_record_shape(public)
                raw = module(shape)
                fragment = build_c.extract_compiled(raw, entry)
                self.assertIs(type(fragment), omf.EngineFragment)
                self.assertEqual(omf.template_bytes(fragment), omf.ENGINE_MODULES[stem][0])
                self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(fragment))
                for index, (tag, data) in enumerate(shape):
                    if tag not in (0x91, 0x99, 0x8c, 0xa1, 0x9d):
                        continue
                    changed = shape.copy()
                    changed[index] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                for field, value in (("target_source", "wrong.asm"), ("define", "OTHER"),
                                     ("symbol", "other"), ("offset", 0.25)):
                    wrong = deepcopy(entry)
                    wrong["abs32"][0][field] = value
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(raw, wrong)
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(raw, dict(entry, symbol="unknown_"))

    def test_word_inputs_do_not_authorize_instructions(self):
        entry = build_c.engine_entry("neighbor_height")
        for word in ("di", "si"):
            prefix = f"#pragma aux first = parm [{word}] value [e{word}] modify exact []"
            build_c.validate_inline_assembly(entry, prefix.encode())
            for other in (prefix.replace("= parm", '= "cwde" parm'), prefix + " nop",
                          prefix.replace(f"[{word}]", "[idx]")):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, other.encode())

    def test_all_editions_resolve_their_own_array_members(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"][:4]:
            key = image["version"], image["program"]
            layout = qc.MAP_LOAD_LAYOUT[key]
            for stem, (_, size, sites) in qc.ENGINE_SPANS.items():
                with self.subTest(image=key, stem=stem):
                    assembly = f"src/game/{stem}.asm"
                    position, = [p for p in image["pieces"]
                                 if manifest["assemblies"][p["assembly"]]["source"] == assembly]
                    self.assertEqual((position["start"], position["size"]), (0, size))
                    definitions = manifest["assemblies"][position["assembly"]]["defines"]
                    fragment = omf.EngineFragment(*omf.ENGINE_MODULES[stem])
                    bound = omf.bind_replacement(fragment, definitions)
                    anchors = {"MAP_VERSION": layout[6], "SECTOR_COUNT": layout[8],
                               "SECTORS": layout[-2], "SPRITES": layout[-1]}
                    self.assertEqual(fragment.bind(anchors), bound)
                    for off, symbol, field in sites:
                        anchor, bias = qc.ENGINE_STATE[symbol][:2]
                        self.assertEqual(int.from_bytes(fragment.data[off:off+4], "little"), field)
                        self.assertEqual(int.from_bytes(bound[off:off+4], "little"), anchors[anchor] + bias + field)
                    with self.assertRaises(ValueError):
                        fragment.bind({})
                    with self.assertRaises(ValueError):
                        fragment.bind(definitions + definitions)
                    with self.assertRaises(ValueError):
                        fragment.bind(dict.fromkeys(anchors, -1))

    def test_reject_other_valid_field_in_same_array(self):
        stem = "point_in_sector"
        entry = build_c.engine_entry(stem)
        shape = omf.engine_record_shape(entry["symbol"])
        i = next(i for i, (tag, _) in enumerate(shape) if tag == 0xa1)
        code = bytearray(shape[i][1])
        self.assertEqual(code[5+90], 8)
        code[5+90] = 4
        shape[i] = (0xa1, bytes(code))
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), entry)

    def test_witness_requires_exact_le_record_and_instruction(self):
        blob = b"\x89\x14\xbd\x84\x91\0\0"
        site = 3
        record = (site, 2, 0x9184, 2)

        def check(records, code=blob):
            qc.engine_reference(code, [records], 0, site, blob[:3], 0x9184, 2)

        check([record])
        for bad in ([], [record, record], [(site, 2, 0x9184, 4)], [(site, 1, 0x9184, 2)],
                    [(site, 2, 0x9188, 2)], [(site-1, 2, 0x9184, 2)]):
            with self.assertRaises(ValueError):
                check(bad)
        with self.assertRaises(ValueError):
            check([record], b"\x8b" + blob[1:])


if __name__ == "__main__":
    unittest.main()
