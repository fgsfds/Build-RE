"""Check the whole Build rasterizer, including NASM's folded local branches."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
import build_raster as raster
from link_omf import INPUTS, omf_key
from restoration_coverage import listing_counts


class RasterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        with TemporaryDirectory() as directory:
            cls.module, listing = raster.assemble(nasm, Path(directory))
            cls.listing = listing.read_text()

    def bind(self, module, target='update', replacements=None):
        result = {} if replacements is None else replacements
        raster.bind(module, self.manifest, target, self.versions[target]['objects'], result)
        return result

    def test_complete_section_at_both_addresses(self):
        self.assertEqual(len(self.module[1]), 44)
        self.assertEqual(len(self.module[2][1:]), 17)
        self.assertEqual(len(raster.absolute_operands(self.module)), 402)
        self.assertEqual(listing_counts(self.listing, 6037, raster=True),
                         {'assembly': 5536, 'data_or_padding': 501})
        for target in ('retail-1.0', 'update'):
            row = raster.placement(self.manifest, target)
            result = self.bind(self.module, target)
            code, records = result[omf_key(row)]
            self.assertEqual((len(code), len(records)), (6037, 402))
            self.assertEqual(len({record[0] for record in records}), 402)
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                self.bind(self.module, target, result)

    def test_wrong_symbol_and_wrong_self_modifying_operand(self):
        module = deepcopy(self.module)
        module[1].pop()
        with self.assertRaisesRegex(ValueError, 'symbol mismatch'):
            self.bind(module)
        module = deepcopy(self.module)
        fixup = module[3][0]
        module[3][0] = replace(fixup, displacement=fixup.displacement + 1)
        with self.assertRaisesRegex(ValueError, 'symbolic operand'):
            self.bind(module)
        module[3][0] = replace(fixup, frame=(0, 2))
        with self.assertRaisesRegex(ValueError, 'fixup'):
            self.bind(module)

    def test_wrong_folded_branch_and_missing_member(self):
        module = deepcopy(self.module)
        code = bytearray(module[0][1]['data'])
        code[377] ^= 1  # First local near branch displacement in A.ASM.
        module[0][1]['data'] = code
        with self.assertRaisesRegex(ValueError, 'CODE or LE'):
            self.bind(module)
        with self.assertRaisesRegex(ValueError, 'one rasterizer'):
            raster.placement({'targets': {'update': []}}, 'update')
