from copy import deepcopy
import json
from pathlib import Path
import shutil
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from watcom_demand import (CATALOG, build_demand, encode_block,
                           field_bytes, operation_bytes, restored_demand)


class WatcomDemand(unittest.TestCase):
    def test_reference_free_catalog_matches_all_historical_pins(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            shutil.copyfile(CATALOG, root / "inputs/debug-demand.json")
            shutil.copyfile(CATALOG.parents[1] / "watcom_demand.py", root / "watcom_demand.py")
            script = (f"import sys, json; sys.path.insert(0, {str(root)!r}); "
                      "from hashlib import sha256; from watcom_demand import restored_demand, EXPECTED; "
                      "print(json.dumps({r: [len(restored_demand(r)), sha256(restored_demand(r)).hexdigest()] "
                      "for r in EXPECTED}))")
            result = json.loads(subprocess.check_output([sys.executable, "-I", "-B", "-c", script]))
        self.assertEqual(result, {
            "powerslave-us-retail": [48342, "f54226e815fd4ecaba4f41ddccf991ff3aea5db64cce983139eadb59dc494374"],
            "exhumed-eu-retail": [48342, "5ceb726b4a5a4031602565e4928e94f290cd631f30ea469d38a5fc195f7a487f"],
            "powerslave-1996-09-24-modified": [48342, "002c4514fc490da8e098edcd44e0becb75f75b21c710f7556c852913acaf14e7"],
        })

    def test_omf_index_boundaries_and_canonical_encoding(self):
        for value, encoded in ((127, b"\x7f"), (128, b"\x80\x80"), (32767, b"\xff\xff")):
            self.assertEqual(field_bytes("x", value), encoded)
        for value in (-1, 32768, True, 1.5):
            with self.assertRaisesRegex(ValueError, "OMF index"):
                field_bytes("x", value)

    def test_location_expression_length_includes_its_prefix(self):
        value = dict(form="list", operations=[dict(kind="register", register=0),
                     dict(kind="constant_word", value=-2), dict(kind="add")])
        self.assertEqual(field_bytes("l", value), b"\x86\x40\x23\xfe\xff\x69")
        value["form"] = "single"
        with self.assertRaisesRegex(ValueError, "single location"):
            field_bytes("l", value)
        with self.assertRaisesRegex(ValueError, "Register tuple"):
            operation_bytes(dict(kind="register_tuple", registers=[38]))
        with self.assertRaisesRegex(ValueError, "Compact register"):
            operation_bytes(dict(kind="register", register=16))

    def test_lengths_and_links_are_synthesized(self):
        blocks = [dict(module=0, module_name="a.c", **{"class": "locals"},
                       records=[dict(kind="set_base_386", offset=0, selector=1)]),
                  dict(module=0, module_name="a.c", **{"class": "types"},
                       records=[dict(kind="scalar", scalar_type=5, name="int")])]
        encoded = build_demand(blocks, {})
        self.assertEqual(encoded[:12], pack("<III", 30, 38, 44))
        self.assertEqual(len(encoded), 26)  # Section-relative end minus 18-byte header.
        blocks[1]["records"][0]["name"] = "x" * 253
        with self.assertRaisesRegex(ValueError, "out of range"):
            build_demand(blocks, {})

    def test_owning_module_range_and_descriptor_are_checked(self):
        block = dict(module=0, module_name="a.c", **{"class": "lines"}, records=[
            dict(address_range_offset=8, entries=[dict(source_line=12, code_offset=8)])])
        metadata = SimpleNamespace(modules=[((0, 0, 0, 0, 0, 18, 1), b"a.c")],
                                   segments=((0, 1, 1, ((8, 0),)),))
        build_demand([block], {}, metadata)
        bad = deepcopy(block)
        bad["records"][0]["entries"][0]["code_offset"] = 9
        with self.assertRaisesRegex(ValueError, "owning address range"):
            build_demand([bad], {}, metadata)
        metadata.segments = ((0, 1, 1, ((8, 1),)),)
        with self.assertRaisesRegex(ValueError, "owning address range"):
            build_demand([block], {}, metadata)
        metadata.modules = [((0, 0, 0, 0, 0, 22, 1), b"a.c")]
        with self.assertRaisesRegex(ValueError, "link/owner"):
            build_demand([block], {}, metadata)

    def test_unknown_fields_and_source_file_cues_rejected(self):
        block = dict(module=0, module_name="a.c", **{"class": "types"},
                     records=[dict(kind="opaque", payload="00")])
        with self.assertRaisesRegex(ValueError, "Unknown demand record"):
            encode_block(block, {})
        block["records"] = [dict(kind="scalar", scalar_type=5, name="int", raw="00")]
        with self.assertRaisesRegex(ValueError, "Unexpected demand record fields"):
            encode_block(block, {})
        block["class"] = "lines"
        block["records"] = [dict(address_range_offset=8, entries=[dict(source_line=0x8000, code_offset=0)])]
        with self.assertRaisesRegex(ValueError, "source-file cue"):
            encode_block(block, {})

    def test_changed_release_binding_fails_independent_pin(self):
        catalog = json.loads(CATALOG.read_text())
        catalog["address_adjustments"]["exhumed-eu-retail"]["globals"] += 1
        with self.assertRaisesRegex(ValueError, "pinned verification"):
            restored_demand("exhumed-eu-retail", catalog=catalog)

    def test_unknown_address_group_rejected(self):
        catalog = json.loads(CATALOG.read_text())
        record = next(record for block in catalog["blocks"] if block["class"] == "locals"
                      for record in block["records"] if isinstance(record.get("offset"), dict))
        record["offset"]["adjustment"] = "opaque"
        with self.assertRaisesRegex(ValueError, "local address binding"):
            restored_demand("powerslave-us-retail", catalog=catalog)
