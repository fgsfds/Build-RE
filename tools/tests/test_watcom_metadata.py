from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from watcom_demand import CATALOG as DEMAND_CATALOG
from watcom_metadata import CATALOG, metadata_for, module_links, name_bytes, restored_debug


class WatcomMetadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text())
        cls.demand = json.loads(DEMAND_CATALOG.read_text())

    def test_complete_trailers_build_in_isolation_without_reference_parser(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            for source in (CATALOG, DEMAND_CATALOG):
                shutil.copyfile(source, root / "inputs" / source.name)
            for module in ("watcom_debug.py", "watcom_demand.py", "watcom_metadata.py"):
                shutil.copyfile(CATALOG.parents[1] / module, root / module)
            script = (f"import sys,json; sys.path.insert(0,{str(root)!r}); "
                      "import watcom_debug; "
                      "watcom_debug.read_debug=lambda _: (_ for _ in ()).throw(RuntimeError('reference parser forbidden')); "
                      "from hashlib import sha256; from watcom_metadata import restored_debug,EXPECTED; "
                      "from watcom_debug import encode_debug; "
                      "print(json.dumps({r:[len(encode_debug(restored_debug(r))), "
                      "sha256(encode_debug(restored_debug(r))).hexdigest()] for r in EXPECTED}))")
            result = json.loads(subprocess.check_output([sys.executable, "-I", "-B", "-c", script]))
        self.assertEqual(result, {
            "powerslave-us-retail": [129127, "9e860dec916d69b00e76049a0e73c6a1b326234669720b1f14278298ea70c79d"],
            "exhumed-eu-retail": [130426, "73021d97d019573f78cec6b8ba22b568ab80fc99a1040578eda3ada5c18692cf"],
            "powerslave-1996-09-24-modified": [128334, "ad22550570860306ee8fc21e8a64a46e8b589168e2e66f5873c6b95a1e121703"],
        })

    def test_module_links_are_derived_and_must_be_contiguous(self):
        modules = [dict(path="a.c", language="C")]
        block = dict(module=0, module_name="a.c", records=[], **{"class": "locals"})
        blocks = [block, dict(block), dict(block, **{"class": "lines"})]
        self.assertEqual(module_links(modules, blocks), {(0, "locals"): (18, 2), (0, "lines"): (26, 1)})
        blocks[1], blocks[2] = blocks[2], blocks[1]
        with self.assertRaisesRegex(ValueError, "contiguous"):
            module_links(modules, blocks)
        with self.assertRaisesRegex(ValueError, "path mismatch"):
            module_links(modules, [dict(block, module_name="b.c")])

    def test_invalid_flags_selectors_and_global_owners_rejected(self):
        for field, value in (("static", 1), ("kind", "opaque"), ("selector", 99),
                             ("module", "missing.c"), ("offset", 2 ** 32)):
            candidate = deepcopy(self.catalog)
            candidate["releases"]["powerslave-us-retail"]["global_symbols"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                metadata_for("powerslave-us-retail", candidate, self.demand)

    def test_languages_paths_and_selectors_remain_explicit(self):
        candidate = deepcopy(self.catalog)
        candidate["shared"]["selectors"] = [1, 1, 3]
        with self.assertRaisesRegex(ValueError, "Duplicate debug selector"):
            metadata_for("powerslave-us-retail", candidate, self.demand)
        candidate = deepcopy(self.catalog)
        modules = candidate["releases"]["powerslave-us-retail"]["modules"]
        modules[1]["path"] = modules[0]["path"]
        with self.assertRaisesRegex(ValueError, "Duplicate module path"):
            metadata_for("powerslave-us-retail", candidate, self.demand)
        candidate = deepcopy(self.catalog)
        candidate["releases"]["powerslave-us-retail"]["modules"][0]["language"] = "unknown"
        with self.assertRaisesRegex(ValueError, "unknown language"):
            metadata_for("powerslave-us-retail", candidate, self.demand)

    def test_nonsect_and_range_counts_are_synthesized(self):
        candidate = deepcopy(self.catalog)
        segment = candidate["releases"]["powerslave-us-retail"]["segments"][0]
        segment["nonsect"] = True
        metadata = metadata_for("powerslave-us-retail", candidate, self.demand)
        self.assertEqual(metadata.segments[0][2], 0x8000 | len(segment["ranges"]))
        with self.assertRaisesRegex(ValueError, "independent pinned"):
            restored_debug("powerslave-us-retail", candidate, self.demand)

    def test_address_range_owner_and_extent_rejected(self):
        for mutation in ("owner", "extent", "flag"):
            candidate = deepcopy(self.catalog)
            segment = candidate["releases"]["powerslave-us-retail"]["segments"][0]
            if mutation == "owner":
                segment["ranges"][0]["module"] = "missing.c"
            elif mutation == "extent":
                segment["base_offset"] = 2 ** 32 - 1
            else:
                segment["nonsect"] = 1
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                metadata_for("powerslave-us-retail", candidate, self.demand)

    def test_names_and_opaque_extra_fields_rejected(self):
        for value in ("", "a\0b", "x" * 256):
            with self.assertRaisesRegex(ValueError, "printable ASCII"):
                name_bytes(value)
        self.assertEqual(name_bytes("C:\\PS\\ruins.c"), b"C:\\PS\\ruins.c")
        candidate = deepcopy(self.catalog)
        candidate["releases"]["powerslave-us-retail"]["raw_header"] = "00"
        with self.assertRaisesRegex(ValueError, "Unexpected demand record fields"):
            metadata_for("powerslave-us-retail", candidate, self.demand)

    def test_valid_flag_change_fails_full_trailer_pin(self):
        candidate = deepcopy(self.catalog)
        record = candidate["releases"]["powerslave-us-retail"]["global_symbols"][0]
        record["static"] = not record["static"]
        with self.assertRaisesRegex(ValueError, "independent pinned"):
            restored_debug("powerslave-us-retail", candidate, self.demand)
