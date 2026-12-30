"""Independent checks on HMI driver placement and relocations."""
from copy import deepcopy
import unittest

from hmi_hardware import MODULES
from hmi_bridges import BRIDGES, check_procedure, ranges, verify_calls


class DriverBindings(unittest.TestCase):
    def setUp(self):
        self.demo = bytes.fromhex('a1 10 00 01 00 c3')
        self.native = bytes.fromhex('a1 20 02 00 00 c3')
        self.data = {'_flag': (0x90010, 0x220), '_neighbor': (0x90014, 0x224)}
        self.field = dict(site=1, object=2, target={'external': '_flag'}, relative=False,
                          inferred_base=0x220, offset=0x220, addend=0)

    def check(self, original=None, native=None, fields=None, sites=None):
        check_procedure(self.demo if original is None else original,
                        self.native if native is None else native,
                        {1: 0x90010} if sites is None else sites,
                        [self.field] if fields is None else fields, self.data)

    def test_both_pointer_encodings_and_every_instruction_byte(self):
        self.check()
        for side, code in [('original', self.demo), ('native', self.native)]:
            for offset in range(len(code)):
                bad = bytearray(code)
                bad[offset] ^= 1
                with self.subTest(side=side, offset=offset), self.assertRaises(ValueError):
                    self.check(**{side: bad})

    def test_missing_extra_or_shifted_sites(self):
        for sites in ({}, {1: 0x90010, 2: 0x90010}, {1: 0x90014}, {2: 0x90010}):
            with self.subTest(sites=sites), self.assertRaises(ValueError):
                self.check(sites=sites)
        with self.assertRaises(ValueError):
            self.check(fields=[self.field, self.field])

    def test_wrong_name_object_width_or_addend(self):
        for change in (dict(target={'external': '_neighbor'}), dict(object=1),
                       dict(relative=True), dict(addend=1), dict(offset=0x224),
                       dict(inferred_base=0x224), dict(site=0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(fields=[dict(self.field, **change)])
        with self.assertRaises(ValueError):
            self.check(original=self.demo[:4], native=self.native[:4])

    def test_complete_and_scattered_publics(self):
        self.assertEqual(len(ranges()), 22)
        self.assertEqual(sum(size for _, size, _ in ranges()), 953)
        self.assertEqual(sum(count for _, _, count in ranges()), 14)
        occupied = {i for start, size, _ in ranges() for i in range(start, start + size)}
        self.assertEqual(len(occupied), 953)
        self.assertIn((0x64d6f, 70, 1), ranges())
        self.assertIn((0x6654a, 54, 0), ranges())

    def test_same_call_sites_in_both_layouts(self):
        calls = []
        for native, entries in BRIDGES.values():
            for symbol, original, size, _ in entries:
                calls.append((symbol, native, original))
                native += size
        # A synthetic set with the same number of distinct and repeated calls.
        selected = calls[:17]
        native, entries = MODULES['hmiprot']
        for symbol, original, size, _ in entries:
            if symbol != 'timer_irq_':
                selected.append((symbol, native, original))
            native += size
        selected.extend([('query_extender_', 0x1647c, 0x669a0),
                         ('release_exchange_block_', 0x16499, 0x669fe),
                         ('read_driver_image_', 0x16b0c, 0x6e666)])
        self.assertEqual(len(selected), 37)
        selected = selected * 3 + selected[:13]
        sites = []
        for demo in (True, False):
            fields = [dict(target={'external': k}, relative=True, object=1, addend=0,
                           inferred_base=(src if demo else dst) - 0x10000, site=5 * n)
                      for n, (k, dst, src) in enumerate(selected)]
            for field in fields:
                field['offset'] = field['inferred_base']
            sites.append(verify_calls({'driver': {'bindings': fields}}, demo))
            for n in range(len(fields)):
                wrong = deepcopy(fields)
                wrong[n]['inferred_base'] += 1
                with self.subTest(demo=demo, n=n), self.assertRaisesRegex(ValueError, 'call target'):
                    verify_calls({'driver': {'bindings': wrong}}, demo)
            with self.assertRaisesRegex(ValueError, 'set of HMI'):
                verify_calls({'driver': {'bindings': fields[1:]}}, demo)
            duplicate = [dict(fields[0], site=fields[1]['site']), *fields[1:]]
            with self.assertRaisesRegex(ValueError, 'set of HMI'):
                verify_calls({'driver': {'bindings': duplicate}}, demo)
            for change in [dict(offset=1), dict(addend=1), dict(object=2), dict(relative=False)]:
                invalid = [dict(fields[0], **change), *fields[1:]]
                with self.assertRaisesRegex(ValueError, 'call target'):
                    verify_calls({'driver': {'bindings': invalid}}, demo)
        self.assertEqual(*sites)
