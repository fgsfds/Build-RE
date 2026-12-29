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
    def test_math387_assembly_excludes_limits_and_c_wrappers(self):
        from restoration_coverage import KEEP

        groups = omf.MATH387_TEXT
        self.assertEqual({m: sum(n for _, n in spans) for m, spans in groups.items()},
                         {"dosinite": 597, "pow387": 344, "exp387": 200})
        sizes = {"floating_power_stack": 16, "floating_exp_stack": 12}
        retained = 0
        for spans in groups.values():
            for stem, size in spans:
                path = f"src/game/{stem}.asm"
                if stem in sizes:
                    self.assertEqual(build_c.REPLACEMENTS[path]["size"], sizes[stem])
                    self.assertNotIn(path, KEEP)
                elif stem == "runtime_exp_limits":
                    self.assertNotIn(path, KEEP)
                else:
                    self.assertNotIn(path, build_c.REPLACEMENTS)
                    self.assertIn(path, KEEP)
                    retained += size
        self.assertEqual(retained, 1097)

    def test_math387_checks_calls_code_data_and_unrelocated_tail(self):
        from hashlib import sha256

        # The limit address spans two LE pages and points back into CODE.
        # The device type belongs to DATA.
        base, start, target = 23, 4089, 317
        body = b"\xe8" + bytes(12) + b"\xc3"
        digest = sha256(body).hexdigest()
        blob = bytearray(base + start) + body
        blob[-13:-9] = (target-start-5).to_bytes(4, "little", signed=True)
        blob[-9:-5] = (start+8).to_bytes(4, "little")
        blob[-5:-1] = (120).to_bytes(4, "little")
        pages = [[(4094, 1, start+8, 4)], [(-2, 1, start+8, 4), (2, 2, 120, 2)]]

        def check(raw, records):
            qc.check_math387_text(raw, records, base, start, len(body), digest,
                                  {1: target}, {5: (1, start+8, 4), 9: (2, 120, 2)})

        check(blob, pages)
        for pos in range(len(body)):
            bad = blob.copy()
            bad[base+start+pos] ^= 1
            with self.assertRaises(ValueError, msg=pos):
                check(bad, pages)
        for p, items in enumerate(pages):
            for i, (off, obj, addr, width) in enumerate(items):
                for wrong in ([], [items[i]] * 2, [(off, 3-obj, addr, width)], [(off, obj, addr, 6-width)]):
                    changed = deepcopy(pages)
                    changed[p][i:i+1] = wrong
                    with self.assertRaises(ValueError):
                        check(blob, changed)

    def test_small_model_members_and_support_externals(self):
        self.assertEqual(set(omf.MATH_UNITS) | set(omf.NUMERIC_LEAVES), set(qc.MATH_INCOMING))
        for stem, (code, bindings) in omf.MATH_UNITS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                cpu = "-4r" if stem in ("format_floating_argument", "put_string") else "-3r"
                fp = "-fpc" if stem in ("format_floating_argument", "put_string", "math_errno",
                                        "set_math_error_handler") else "-fpi"
                options = (cpu, "-ms", fp, "-s", "-or")
                if stem == "parse_floating_text":
                    options += ("-ol",)
                elif stem == "runtime_float_3af65":
                    options += ("-ol", "-om")
                self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], options)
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

    def test_numeric_object_owns_both_fields_and_their_return(self):
        slices = []
        for stem, (_, public, expected) in omf.NUMERIC_LEAVES.items():
            entry = build_c.numeric_entry(stem)
            records = omf.numeric_records(public)
            raw = build_c.extract_compiled(module(records), entry)
            self.assertEqual(raw, expected)
            if public in omf.FIELD_PUBLICS:
                slices.append((omf.FIELD_PUBLICS[public], raw))
                self.assertEqual(records, omf.numeric_records("lot7p_format_exponent_"))
            for index, (tag, body) in enumerate(records):
                changed = records.copy()
                changed[index] = tag, body[:-1] + bytes([body[-1] ^ 1])
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(changed), entry)
        self.assertEqual(sorted((off, len(raw)) for off, raw in slices), [(0, 162), (162, 103)])
        code = bytearray(b"".join(raw for _, raw in sorted(slices)))
        omf.check_decimal_returns(code)
        with self.assertRaises(ValueError):
            omf.check_decimal_returns(code[:-1])
        for index in (160, 161, 181, 182, 236, 237, 256, 257):
            changed = code.copy()
            changed[index] ^= 1
            with self.assertRaises(ValueError):
                omf.check_decimal_returns(changed)

    def test_field_conversion_uses_x87_logarithm_and_integer_cast(self):
        formatter = extract("runtime_float_3af65")
        self.assertEqual(formatter.data[174:178], b"\xdd\x02\xd9\xe1")  # FLD / FABS
        self.assertEqual(formatter.data[194:200], b"\xd9\xec\xd9\xc9\xd9\xf1")  # log10
        self.assertEqual(formatter.data[203], 0xe8)
        self.assertEqual(formatter.data[208:211], b"\xdb\x5d\xfc")
        self.assertEqual([(b.offset, b.symbol) for b in formatter.bindings
                          if b.symbol in ("__CHP", *omf.FIELD_PUBLICS)], [
            (204, "__CHP"), (452, "lot7p_format_mantissa_"),
            (513, "lot7p_format_exponent_"), (554, "lot7p_format_mantissa_")])
        defs = {b.define: 0 for b in formatter.bindings if b.define != "LOCAL_PUBLIC"}
        qc.direct_transfer(formatter.bind(defs), [[]], 0, 578, b"\xe8", 0)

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

    def test_decimal_entries_and_embedded_string_copy(self):
        self.assertEqual(omf.MATH_EXPORTS["math_errno"], {
            "lot7p_domain_errno_": 0, "lot7p_range_errno_": 7, "lot7p_set_error_number_": 12})
        self.assertEqual(extract("math_errno").data[:12], bytes.fromhex("b80d000000eb05b80e000000"))
        formatter = extract("format_float_decimal")
        self.assertEqual(formatter.data[380:384], b"\xa8\xaa\x5f\x07")
        self.assertEqual(formatter.data[-3:], b"\xc2\x1c\x00")
        self.assertEqual(build_c.c_byte_kinds(build_c.math_entry("format_float_decimal")).count(1), 395)
        far = extract("format_floating_argument")
        self.assertEqual(far.data[24:26], b"\x8c\xdb")
        self.assertEqual(far.data[189:191], b"\x8c\xdb")
        self.assertEqual(far.data[205:208], b"\x66\x89\xda")
        self.assertEqual([b.offset for b in far.bindings], [160, 192])

    def test_numeric_input_exponents_and_handler_storage(self):
        reader = extract("parse_floating_text")
        for marker in b"eEdD":
            self.assertIn(b"\x80\x7d\xfc" + bytes([marker]), reader.data)
        for bound in (308, -325):
            self.assertIn(b"\x81\xfb" + bound.to_bytes(4, "little", signed=True), reader.data)
        for _, _, names, _ in qc.MATH_ANCHORS.values():
            address = names + 92
            code = extract("set_math_error_handler").bind({"STATE_37D8": address})
            self.assertEqual(code, b"\xa3" + address.to_bytes(4, "little") + b"\xc3")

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
