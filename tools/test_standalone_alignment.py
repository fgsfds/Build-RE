"""Standalone Watcom and link alignment remain independently verifiable."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import restore
import standalone_alignment as alignment
import verify_control as control


class AlignmentTests(unittest.TestCase):
    def test_exact_compiler_nops_and_link_fill(self):
        for size, expected in enumerate(("90", "8bc0", "8d4000"), 1):
            row = alignment.watcom_align("pad", 0x12004 - size)
            self.assertEqual(row.payload, bytes.fromhex(expected))
            self.assertEqual(row.span(), ("pad", 0x12004 - size, size, {}))
        for boundary in (2, 4, 16):
            row = alignment.link_align("gap", 0x12001, boundary)
            self.assertEqual(row.payload, bytes(boundary - 1))
        for row in (alignment.link_align("pad", 0x12004, 4),
                    alignment.link_align("pad", 0x12003, 3),
                    alignment.Alignment("pad", 0x12001, 16, True)):
            with self.assertRaises(ValueError):
                row.span()

    def test_source_collisions_or_relocations_rejected(self):
        row = alignment.watcom_align("pad", 0x12003)
        with TemporaryDirectory() as folder:
            c, asm = Path(folder) / "pad.c", Path(folder) / "pad.asm"
            self.assertEqual(row.generate(0x12003, {}, c, asm), b"\x90")
            for address, fields in ((0x12002, {}), (0x12003, {0x12003: None})):
                with self.assertRaisesRegex(ValueError, "Conflicting"):
                    row.generate(address, fields, c, asm)
            for source in (asm, c):
                source.touch()
                with self.assertRaisesRegex(ValueError, "Conflicting"):
                    row.generate(0x12003, {}, c, asm)
                source.unlink()

    def test_fallthrough_changed_bytes_or_references_rejected(self):
        row = alignment.watcom_align("pad", 0x10007)
        image = SimpleNamespace(blob=bytes(6) + b"\xc3\x90", fixups={},
                                file_offset=lambda a: a - 0x10000)
        self.assertEqual(alignment.verify(image, [row]), 1)
        for at in (6, 7):
            broken = bytearray(image.blob)
            broken[at] = 0
            with self.assertRaises(ValueError):
                alignment.verify(SimpleNamespace(**{**vars(image), "blob": broken}), [row])
        for site, target in ((0x10007, 4), (0x10000, 7)):
            image.fixups = {site: SimpleNamespace(target_object=1, target_offset=target)}
            with self.assertRaisesRegex(ValueError, "Relocation"):
                alignment.verify(image, [row])

    def test_named_context_and_multiplayer_delimiters(self):
        image = SimpleNamespace(fixups={}, file_offset=lambda a: a - 0x10000)
        for name, kind, boundary in (("actor_interpolation", "Watcom NOP", 4),
                                    ("code_5ab31", "zero", 2),
                                    ("heapen_alignment", "zero", 16),
                                    ("cinit_alignment", "zero", 16),
                                    ("cdrom_stub_2fde8_padding", "zero", 4)):
            info = restore.context(name, image)
            self.assertEqual((info["alignment"], info["fill"]), (boundary, kind))
            self.assertEqual(info["flags"], [])
            self.assertEqual(info["source"], "tools/verify_control.py")
        gap = control.ALIGNMENTS["cdrom_stub_2fde8_padding"]
        start, size, sites = restore.REGISTERED["init_multiplayers"]
        self.assertEqual((start, size), (gap.address + len(gap.payload), 324))
        self.assertEqual(control.MMULTI_DELIMITERS, b"\\-/\0")
        self.assertFalse(any(pos <= start < pos + len(data)
                             for _, pos, data, _ in control.static_data_spans()))
        self.assertNotIn("_network_delimiters", control.C_SYMBOL_BINDINGS["init_multiplayers"])
        self.assertEqual(sites[0x2fe05], (7, 16, 1, start - 0x10000))
