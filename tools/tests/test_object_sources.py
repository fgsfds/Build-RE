from copy import deepcopy
import json
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from object_sources import object_source_spans, physical_object_span
from source_modules import module_data_ranges, verify_module_relocations
import restoration_coverage


class ObjectSources(unittest.TestCase):
    def setUp(self):
        self.span = dict(object=2, source="bimo_real.asm", offset=0, size=2240,
                         bindings={}, relocations=[], data_ranges=[
                             dict(offset=140, size=2100, kind="realmode_serial_storage")])
        self.registration = dict(other_object_sizes={"2": 2240}, extra_object_sources=[self.span])

    def test_object_relative_offset_maps_through_page_layout(self):
        image = SimpleNamespace(objects=[(445051,), (2240,), (2597600,)],
                                object_offset=lambda obj: {2: 0x6d000, 3: 0x6e000}[obj])
        object_source_spans(self.registration)
        physical = physical_object_span(self.span, self.registration, image)
        self.assertEqual(physical["offset"], 0x6d000)
        self.assertEqual(self.span["offset"], 0)
        image.objects[1] = (2241,)
        with self.assertRaisesRegex(ValueError, "size differs"):
            physical_object_span(self.span, self.registration, image)

    def test_wrong_object_and_bounds_rejected(self):
        for changes in (dict(object=1), dict(object=4), dict(offset=-1),
                        dict(size=0), dict(offset=1), dict(object=True)):
            candidate = deepcopy(self.registration)
            candidate["extra_object_sources"][0].update(changes)
            with self.assertRaises(ValueError):
                object_source_spans(candidate)

    def test_overlaps_rejected_within_object_and_against_angle_table(self):
        candidate = deepcopy(self.registration)
        candidate["extra_object_sources"].append(dict(self.span, offset=140, size=1))
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            object_source_spans(candidate)
        candidate = dict(other_object_sizes={"3": 100}, bindings=dict(ANG_TABLE=20),
                         **{"angle_table.asm": [20000, 10, "hash"]},
                         extra_object_sources=[dict(self.span, object=3, offset=25, size=10)])
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            object_source_spans(candidate)

    def test_legacy_angle_physical_offset_is_not_object_relative(self):
        candidate = dict(other_object_sizes={"3": 100}, bindings=dict(ANG_TABLE=20),
                         **{"angle_table.asm": [20000, 10, "hash"]},
                         extra_object_sources=[dict(self.span, object=3, offset=40, size=10)])
        object_source_spans(candidate)
        candidate["extra_object_sources"][0]["offset"] = 25
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            object_source_spans(candidate)

    def test_cross_page_fixups_translate_to_physical_pages_without_mutation(self):
        code = b"\0\x34\x12\0\0\0"
        span = dict(object=3, source="fixture.asm", offset=4094, size=6,
                    relocations=[[1, 7, 16, 1, 0x1234, 0], [1, 7, 16, 1, 0x1234, 1]])
        registration = dict(other_object_sizes={"3": 8192})
        image = SimpleNamespace(objects=[(100,), (2240,), (8192,)],
                                object_offset=lambda obj: 8192,
                                payload=bytes(12286) + code,
                                fixup_pages=((), (), ((7, 16, 4095, 1),), ((7, 16, -1, 1),)))
        verify_module_relocations(code, span)
        physical = physical_object_span(span, registration, image)
        self.assertEqual([row[5] for row in physical["relocations"]], [2, 3])
        self.assertEqual([row[5] for row in span["relocations"]], [0, 1])
        verify_module_relocations(code, physical, image)

    def test_data_pointer_cannot_target_object_three_zero_alignment(self):
        code = b"\xc3\0\0"
        span = dict(object=3, source="fixture.asm", offset=4097, size=3, relocations=[],
                    data_ranges=[dict(offset=1, size=2, kind="zero_alignment", boundary=4)])
        image = SimpleNamespace(payload=b"\2\0\0\0" + bytes(4093) + code,
                                object_offset=lambda obj: 4096,
                                fixup_pages=(((7, 0, 0, 3),),))
        with self.assertRaisesRegex(ValueError, "pointer targets declared zero alignment"):
            verify_module_relocations(code, span, image)
        image.fixup_pages = (((7, 0, 0, 1),),)
        verify_module_relocations(code, span, image)

    def test_zero_storage_and_named_offset_exports(self):
        code = bytes(2224) + pack("<8H", 158, 160, 162, 163, 1191, 1193, 1195, 1196)
        module_data_ranges(self.span, code)
        for at in (140, 163, 1196, 2224, 2239):
            bad = bytearray(code)
            bad[at] ^= 1
            with self.assertRaisesRegex(ValueError, "named ring buffers"):
                module_data_ranges(self.span, bad)

    def test_storage_rejects_fixups_and_truncated_exports(self):
        self.span["relocations"] = [[139, 2, 0, 3, 0, 0]]
        with self.assertRaisesRegex(ValueError, "intersects serial storage"):
            module_data_ranges(self.span)
        self.span["relocations"] = []
        self.span["data_ranges"][0]["size"] -= 1
        with self.assertRaisesRegex(ValueError, "named ring buffers"):
            module_data_ranges(self.span)

    def test_object_two_does_not_inflate_primary_instruction_coverage(self):
        registration = dict(self.registration, **{
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [200, 4, "hash"],
            "code_object_size": 100,
        })
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(
                    restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 30)
        other = result["other_object_sources"]["2"]
        self.assertEqual(other["instruction_source_bytes"], 140)
        self.assertEqual(other["data_and_alignment_bytes"], 2100)
        self.assertEqual(other["source_percent"], 100)

    def test_stored_extent_is_checked_separately_from_virtual_bss(self):
        span = dict(self.span, object=3, offset=20, size=4)
        registration = dict(other_object_sizes={"3": 1000}, other_object_stored_sizes={"3": 24}, bindings=dict(ANG_TABLE=0),
                            extra_object_sources=[span], **{"angle_table.asm": [0, 8, "hash"]})
        object_source_spans(registration)
        image = SimpleNamespace(objects=[(100,), (2240,), (1000,)], payload=bytes(8192 + 24),
                                object_offset=lambda obj: {2: 4096, 3: 8192}[obj])
        self.assertEqual(physical_object_span(span, registration, image)["offset"], 8212)
        image.payload += b"\0"
        with self.assertRaisesRegex(ValueError, "Stored LE object size"):
            physical_object_span(span, registration, image)
        registration["other_object_stored_sizes"]["3"] = 23
        with self.assertRaisesRegex(ValueError, "outside its LE object"):
            object_source_spans(registration)

    def test_angle_table_is_counted_once_against_stored_data_not_bss(self):
        span = dict(self.span, object=3, offset=20, size=4,
                    data_ranges=[dict(offset=0, size=4, kind="alignment")])
        registration = dict(other_object_sizes={"3": 1000}, other_object_stored_sizes={"3": 24}, bindings=dict(ANG_TABLE=0),
                            extra_object_sources=[span], **{
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [0, 8, "hash"],
            "code_object_size": 100,
        })
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(
                    restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        other = result["other_object_sources"]["3"]
        self.assertEqual(other["source_bytes"], 12)
        self.assertEqual(other["data_and_alignment_bytes"], 12)
        self.assertEqual(other["source_percent"], 50)
        self.assertEqual(result["instruction_source_bytes"], 30)
