"""Adversarial fixtures for the experimental engine marker comparison."""
from dataclasses import replace
import importlib.util
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_build_inline as audit
from omf_fixups import Fixup


def module(marked=False, destination=0):
    code = bytearray.fromhex('cd8040cd81' if marked else '40')
    code += b'\xe9' + struct.pack('<i', destination - len(code) - 5) + b'\x8b\xc0'
    table = len(code)
    sites = list(range(table, table+104, 4))
    code += bytes(104)
    entry = len(code)
    for addend in (0, 32, 68):
        sites.append(len(code)+3)
        code += b'\xff\x24\x85' + struct.pack('<I', table+addend)
    fixups = [Fixup(1, i, 4, 9, False, (1, 2), (0, 1), 0) for i in sites]
    return [None, dict(data=code, name='_TEXT', cls='CODE')], [(1, entry, 'drawvox_')], [], fixups


class InlineRanges(unittest.TestCase):
    def test_data_boundaries_and_missing_base(self):
        obj = module()
        self.assertEqual(audit.split_code(obj)[1:3], (8, 6))
        obj[3].pop()
        with self.assertRaisesRegex(ValueError, 'jump tables'):
            audit.split_code(obj)

    def test_overlap_and_changed_body(self):
        sources = {'h.h': '#pragma aux a = "inc eax"\n/*\n#pragma aux b = "dec eax"\n*/'}
        summary, _ = audit.summarize(sources, module(), [(0, 1, 'h.h:a')])
        self.assertEqual((summary['declarations'], summary['authored_bytes']), (1, 1))
        for second, reason in (((0, 1, 'h.h:a'), 'Overlapping'), ((1, 2, 'h.h:a'), 'encodings'),
                               ((1, 2, 'h.h:b'), 'Unknown active')):
            with self.assertRaisesRegex(ValueError, reason):
                audit.summarize(sources, module(), [(0, 1, 'h.h:a'), second])

    @unittest.skipUnless(importlib.util.find_spec('capstone'), 'Optional research dependency')
    def test_check_targets_tags_and_typed_relocations(self):
        clean = module()
        decoded = audit.decode(clean, {})
        tags = {'cd81': dict(source='math.h', name='step')}

        def compare(obj):
            return audit.examine(clean, obj, tags, decoded)

        self.assertEqual(compare(module(True)), ([(0, 1, 'math.h:step')], 0))
        with self.assertRaisesRegex(ValueError, 'Branch target'):
            compare(module(True, 5))
        bad = module(True)
        bad[3][0] = replace(bad[3][0], frame=(1, 3))
        with self.assertRaisesRegex(ValueError, 'fixups'):
            compare(bad)
        bad = module(True)
        bad[0][1]['data'][4] = 0x82
        with self.assertRaisesRegex(ValueError, 'closing tag'):
            compare(bad)
        bad = module(True)
        bad[0][1]['data'][12] = 5
        with self.assertRaisesRegex(ValueError, 'switch destinations'):
            compare(bad)
