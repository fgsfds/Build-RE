"""Negative tests for HMI compiler evidence without proprietary tools."""
from pathlib import Path
from struct import pack
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import c_restoration
import hmi_debug as hmi
from omf_sections import read_object
import watcom_demand as demand


def record(op, payload):
    body = bytes([op]) + pack("<H", len(payload) + 1) + payload
    return body + bytes([-sum(body) & 255])


class HMIDebugTests(unittest.TestCase):
    def setUp(self):
        _, blocks = hmi.catalog("powerslave-us-retail")
        self.source = next(b["records"] for b in blocks.values()
                           if b["module_name"].endswith("\\ipx.c"))
        self.items = [x for x in self.source if x["kind"] in ("near_routine_386", "local_variable")]

    def check(self, items):
        hmi.check_frames([demand.record_bytes(demand.LOCAL, row) for row in items], self.source)

    def test_debug_unit_coverage(self):
        names = {u["name"] for u in c_restoration.load_manifest()["units"] if "/d2" in u["flags"].split()}
        self.assertEqual(names, {"ipx", "ipx_mono", "vinit", "profile", "netbios", "netnow"})
        for release in c_restoration.RELEASE_DEFINES:
            _, blocks = hmi.catalog(release)
            rows = [r for b in blocks.values() for r in b["records"]]
            self.assertEqual(sum(r["kind"] == "near_routine_386" for r in rows), 77)
            self.assertEqual(sum(r["kind"] == "local_variable" for r in rows), 300)

    def test_hex_pointer_against_each_release_loader(self):
        for release in c_restoration.RELEASE_DEFINES:
            model = hmi.hex_fields(release)
            layout = c_restoration.restored_layout(release)
            page = layout.image.objects[2][3] - 1
            actual = c_restoration.module_records(
                c_restoration.loader_records(release), page * c_restoration.PAGE + model.origin, len(model.body))
            self.assertEqual(actual, [row[:5] + [row[5] + page] for row in model.relocations])

    def test_local_type_renumbering_and_order(self):
        changed = [dict(r, type_index=0x123) for r in self.items]
        changed[1], changed[2] = changed[2], changed[1]
        self.check(changed)

    def test_local_identity_and_scope(self):
        first, local, *tail = self.items
        location = dict(form="single", operations=[dict(kind="bp_offset_byte", offset=-8)])
        for case in ([first, *tail], [first, local, local, *tail], [local, first, *tail],
                     [first, dict(local, name="other"), *tail],
                     [first, dict(local, location=location), *tail]):
            with self.assertRaises(ValueError):
                self.check(case)

    def test_routine_contract(self):
        first, *tail = self.items
        for field in ("code_size", "start_offset", "prolog_size", "epilog_size", "return_address_offset"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check([dict(first, **{field: first[field] + 1}), *tail])
        with self.assertRaises(ValueError):
            self.check([dict(first, register_parameters=[first["return_value"]]), *tail])

    def test_invalid_record_lengths_and_type_indices(self):
        for invalid in (b"\0", b"\1", b"\4\x11\0"):
            with self.assertRaises(ValueError):
                list(hmi.records(invalid))
        for invalid in (b"\x24", b"\x11\x10\xfc\x80", b"\x11\x10\xfc\0name", b"\x11\x10\xfc\1"):
            with self.assertRaises(ValueError):
                hmi.without_type(invalid)

    def test_state_type_and_field_widths(self):
        header = b"\x06\x13" + bytes(4) + b"\x08\x60" + pack("<HI", 2, 300)
        first = b"\x07\x62" + pack("<H", 288) + b"\x80\x81y"
        second = b"\x05\x61\0\1x"
        self.assertEqual(hmi.state_layout(header + first + second, 1), (300, {"x": 0, "y": 288}))
        for bad in (first, first + first, first + second[:-1], b"\x05\x61\0\0x" + second):
            with self.assertRaises(ValueError):
                hmi.state_layout(header + bad, 1)
        with self.assertRaises(ValueError):
            hmi.state_layout(header + first + second, 2)

    def test_omf_local_publics_remain_private(self):
        prefix = b"\x01\x01\x02_x"
        obj = (record(0xb6, prefix + pack("<H", 8) + b"\0")
               + record(0xb7, prefix + pack("<I", 0x10101) + b"\0")
               + record(0x91, prefix + pack("<I", 4) + b"\0"))
        local = []
        _, public = read_object(obj, local_publics=local)
        self.assertEqual(public, [(1, 4, "_x")])
        self.assertEqual(local, [(1, 8, "_x"), (1, 0x10101, "_x")])
        self.assertEqual(read_object(obj)[1], public)
        with self.assertRaises(ValueError):
            read_object(record(0xb7, prefix + b"\0"))
