import unittest
from pathlib import Path
from unittest.mock import patch

import code_attribution as attribution
from coverage_report import object_spans
import link_enginera as build
from rdh import OBJECTS, ROOT
from verify_control import CODE, C_CODE_PATCHES


class RasterizerTests(unittest.TestCase):
    directory = ROOT / "tools/inputs/rides-again/enginera"
    module = next(m for m in build.MODULES if m.name == "A")

    @classmethod
    def setUpClass(cls):
        cls.original = (cls.directory / "A.OBJ").read_bytes()

    def mutate(self, kinds, before, after):
        """Alter one record, retaining a valid OMF checksum."""
        data = bytearray(self.original)
        pos = 0
        while pos < len(data):
            end = pos + 3 + int.from_bytes(data[pos + 1:pos + 3], "little")
            start = data.find(before, pos + 3, end - 1)
            if data[pos] in kinds and start >= 0:
                self.assertEqual(len(before), len(after))
                data[start:start + len(before)] = after
                data[end - 1] = -sum(data[pos:end - 1]) & 255
                return bytes(data)
            pos = end
        self.fail("Expected OMF test record not found")

    def test_compare_segment_before_linking(self):
        code, fixups, publics, _ = build.qualify_raster(self.original, self.original)
        self.assertEqual((len(code), len(fixups), len(publics)), (6995, 483, 50))
        for issue, mutation in [
            ("instructions", self.mutate((0xa0, 0xa1), b"\xa2\x52\x02", b"\xa2\x53\x02")),
            ("entries", self.mutate((0x90, 0x91), b"hlineasm4_", b"hlineasm5_")),
            ("external", self.mutate((0x8c,), b"_pow2char", b"_pow3char")),
            ("fixups", self.mutate((0x9d,), b"\xe4\x01\x54\x01", b"\xe4\x01\x44\x01")),
            ("layout", self.mutate((0x96,), b"DATA", b"CODE")),
        ]:
            with self.subTest(issue=issue), self.assertRaisesRegex(ValueError, issue):
                build.qualify_raster(self.original, mutation)

    def test_build_selects_source_and_refuses_to_fall_back(self):
        with patch.object(build, "assemble_raster", side_effect=ValueError("bad source")) as assemble:
            with self.assertRaisesRegex(ValueError, "bad source"):
                build.read_module(self.directory, self.module, nasm=Path("nasm"))
            assemble.assert_called_once_with(Path("nasm"), ROOT / "src/enginera/raster.asm",
                                             self.original)
        with self.assertRaisesRegex(ValueError, "requires NASM"):
            build.verify(None, self.directory, {}, None, collect=lambda *args: None)

    def test_line_setup_inline_instructions(self):
        code, _, publics, _ = build.qualify_raster(self.original, self.original)
        offsets = {name: offset for offset, name in publics}
        for name, total in (("sethlinesizes", 2), ("prosethlinesizes", 4),
                            ("setuphlineasm4", 3), ("setupvlineasm", 4),
                            ("prosetupvlineasm", 4), ("setupslopevlin", 4),
                            ("setupslopevlin2", 4), ("setupqrhlineasm4", 16)):
            with self.subTest(name=name):
                offset = offsets[name + "_"]
                size, instructions = attribution.LINE_SETUP[name]
                source = attribution.attribution_source(name)
                payload = code[offset:offset + size]
                measure = attribution.line_setup_inline_bytes
                self.assertFalse(C_CODE_PATCHES.get(name))
                self.assertEqual(measure(name, source, payload), total)
                for pos, helper, ops, code_bytes in instructions:
                    for cursor in range(pos, pos + len(code_bytes)):
                        changed = bytearray(payload)
                        changed[cursor] ^= 1
                        with self.assertRaisesRegex(ValueError, helper):
                            measure(name, source, changed)
                    for instruction in ops:
                        with self.assertRaisesRegex(ValueError, "assembly"):
                            measure(name, source.replace(instruction, "nop"), payload)
                        with self.assertRaisesRegex(ValueError, "assembly"):
                            measure(name, source.replace(f'"{instruction}"', f'"{instruction}" 0x90'), payload)
                    with self.assertRaisesRegex(ValueError, "call count"):
                        measure(name, source + f"\n{helper}();\n", payload)
                with self.assertRaisesRegex(ValueError, "assembly"):
                    measure(name, source + '\n#pragma aux extra = 0x90\n', payload)

    def test_assembly_ownership_excludes_registered_overlays(self):
        c, asm = build.module_coverage(self.module, CODE)
        self.assertEqual(c + asm, self.module.size)
        self.assertGreater(asm, 0)
        self.assertGreater(c, 0)
        self.assertEqual(build.module_coverage(self.module, ()), (0, self.module.size))
        first = ("first", self.module.base, 4, {})
        with self.assertRaisesRegex(ValueError, "coverage"):
            build.module_coverage(self.module, [first, first])

    def test_stored_payload_spans_tile_each_object_once(self):
        import json
        manifest = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
        spans = list(object_spans(manifest))
        for number, obj in enumerate(OBJECTS, 1):
            cursor = obj.base
            for address, length in sorted((a, n) for i, a, n in spans if i == number):
                self.assertEqual(address, cursor)
                self.assertGreater(length, 0)
                cursor += length
            self.assertEqual(cursor - obj.base, min(obj.size, obj.pages * 4096))
