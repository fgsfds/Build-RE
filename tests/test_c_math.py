"""Watcom x87 calling convention, complete objects and diagnostic pointers."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


def extract(stem):
    return build_c.extract_compiled(module(omf.math_records(stem)), build_c.math_entry(stem))


class MathRuntime(unittest.TestCase):
    def test_small_model_members_and_support_externals(self):
        self.assertEqual(set(omf.MATH_UNITS), set(qc.MATH_INCOMING))
        for stem, (code, bindings) in omf.MATH_UNITS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-3r", "-ms", "-fpi", "-s", "-or"))
                self.assertEqual(extract(stem), omf.MathFragment(code, bindings))
                self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code))
                records = omf.math_records(stem)
                for i, (kind, body) in enumerate(records):
                    changed = list(records)
                    changed[i] = (kind, body[:-1] + bytes([body[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                for field, wrong in (("offset", True), ("symbol_addend", 0.0), ("define", "BAD"),
                                     ("symbol", "_other"), ("target_source", "other.asm")):
                    bad = deepcopy(entry)
                    bad["mixed32"][0][field] = wrong
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(records), bad)

    def test_calls_to_second_public_cannot_be_redirected(self):
        for stem, site, dest in (("math_error_dispatch", 4, 10), ("runtime_binary64_helpers", 142, 175)):
            fragment = extract(stem)
            defs = {b.define: 0 for b in fragment.bindings if b.define != "LOCAL_PUBLIC"}
            raw = fragment.bind(defs)
            qc.direct_transfer(raw, [[]], 0, site - 1, b"\xe8", dest)
            with self.assertRaises(ValueError):
                qc.direct_transfer(raw, [[]], 0, site - 1, b"\xe8", dest + 1)
            with self.assertRaises(ValueError):
                fragment.bind(dict(defs, LOCAL_PUBLIC=dest))
            with self.assertRaises(ValueError):
                fragment.bind([f"-D{x}=0" for x in defs] + [f"-DLOCAL_PUBLIC={dest}"])

    def test_stack_cleanup_and_x87_result(self):
        code = extract("runtime_binary64_helpers").data
        self.assertEqual(code[111:114], b"\xc2\x0c\0")
        self.assertEqual(code[172:175], b"\xc2\x10\0")
        self.assertEqual(code[-3:], b"\xc2\x0c\0")
        self.assertTrue(extract("runtime_math_error_callback").data.endswith(b"\xdd\x43\x18\x5a\x5b\xc3"))
        for stem, words in (("power_error_dispatch", 5), ("math_error_stack_entry", 3)):
            self.assertEqual(extract(stem).data[-3:], bytes([0xc2, 4 * words, 0]))

    def test_absolute_targets_already_include_signed_addends(self):
        manifest = json.loads((ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"]:
            key = image["version"], image["program"]
            if key not in qc.MATH_ANCHORS:
                continue
            _, constants, names, stderr = qc.MATH_ANCHORS[key]
            for stem, sites in (("math_error_dispatch", {120: names - 4, 195: constants - 8}),
                                ("runtime_binary64_helpers", {211: constants + 44, 240: constants + 52}),
                                ("runtime_math_error_callback", {17: stderr, 39: stderr, 49: stderr, 67: stderr})):
                rows = [manifest["assemblies"][p["assembly"]] for p in image["pieces"]]
                row, = [r for r in rows if r["source"] == f"src/game/{stem}.asm"]
                bound = extract(stem).bind(row["defines"])
                for site, value in sites.items():
                    self.assertEqual(bound[site:site+4], value.to_bytes(4, "little"))

    def test_diagnostic_addresses_text_object_and_width(self):
        blob = b"pow\0log\0" + bytes(4) + b"\4\0\0\0"
        first, second = (8, 2, 0, 2), (12, 2, 4, 2)

        def check(data, records):
            qc.math_strings(data, [records], 0, 0, 8, 0, ("pow", "log"))

        check(blob, [first, second])
        for altered in ((12, 2, 4, 4), (12, 1, 4, 2), (12, 2, 3, 2), (13, 2, 4, 2)):
            with self.assertRaises(ValueError):
                check(blob, [first, altered])
        for data in (b"Pow" + blob[3:], blob[:12] + bytes(4)):
            with self.assertRaises(ValueError):
                check(data, [first, second])


if __name__ == "__main__":
    unittest.main()
