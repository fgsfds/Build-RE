"""Negative controls for the Watcom startup defaults and diagnostics."""
from dataclasses import replace
from struct import pack
import unittest
from unittest.mock import patch

from omf_fixups import Fixup
import verify_startup_data as startup


def record(kind, payload):
    prefix = pack('<BH', kind, len(payload) + 1) + payload
    return prefix + bytes([-sum(prefix) & 255])


def flags_object(symbol=b'_startup_flags', offset=0, payload=b'\1\1\1\0'):
    return b''.join((
        record(0x80, b'\5flags'),
        record(0x96, b'\5_DATA\4DATA'),
        record(0x99, pack('<BI3B', 0x69, 4, 1, 2, 0)),
        record(0x91, bytes([0, 1, len(symbol)]) + symbol + pack('<IB', offset, 0)),
        record(0xa1, b'\1' + bytes(4) + payload),
        record(0x8a, b'\0'),
    ))


class StartupData(unittest.TestCase):
    def test_each_field_has_one_owner(self):
        spans = []
        symbols = []
        uses = 0
        for name, (_, ds, size, fields) in startup.UNITS.items():
            spans.append((ds, ds + size))
            offsets = [offset for _, offset, _ in fields]
            self.assertEqual(offsets, sorted(set(offsets)))
            self.assertEqual(offsets[0], 0)
            self.assertLess(offsets[-1], size)
            symbols.extend(symbol for symbol, _, _ in fields)
            interior = startup.INTERIOR.get(name, {})
            self.assertFalse(set(offsets).intersection(interior))
            self.assertTrue(all(0 < off < size for off in interior))
            uses += sum(n for _, _, n in fields) + sum(interior.values())
        spans.sort()
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])))
        self.assertEqual((len(spans), sum(b - a for a, b in spans)), (21, 3077))
        self.assertEqual((len(symbols), len(set(symbols)), uses), (210, 210, 755))

    def test_no_implicit_zeros_or_moved_exports(self):
        section = startup.sections('gmflags', flags_object())['_DATA']
        self.assertEqual(section[2], b'\1\1\1\0')
        for change in (dict(symbol=b'_other_flags'), dict(offset=1), dict(payload=b'\1\1\1')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                startup.sections('gmflags', flags_object(**change))

    def test_bitmap_callbacks_keep_distinct_signatures_and_order(self):
        names = [None, 'replace_masked_byte_', 'replace_byte_run_']
        first = Fixup(4, 0, 4, 9, False, (1, 2), (2, 1), 0)
        second = replace(first, offset=4, target=(2, 2))

        def bind(fixes, data=bytes(8), externals=names):
            return startup.bind_callbacks('bmpdefs', 4, data, externals, fixes)

        self.assertEqual(bind([first, second]),
                         (pack('<II', 0x63b60, 0x63b6f), {0: 0x63b60, 4: 0x63b6f}))
        for fixes in ([first], [first, first], [second, first],
                      [replace(first, target=(2, 2)), second],
                      [first, replace(second, displacement=4)],
                      [replace(first, segment=3), second],
                      [first, replace(second, frame=(1, 1))],
                      [replace(first, relative=True), second]):
            with self.subTest(fixes=fixes), self.assertRaises(ValueError):
                bind(fixes)
        with self.assertRaises(ValueError):
            bind([first, second], data=pack('<II', 15, 0))
        with self.assertRaises(ValueError):
            bind([first, second], externals=names + ['extra_'])

    def test_each_exit_hook_keeps_its_own_relocation(self):
        fixes = [Fixup(4, off, 4, 9, False, (1, 2), (2, 1), 0) for off in (0, 4, 8)]
        args = ('exithook', 4, bytes(12), [None, '__null_int23_exit_'])
        payload, sites = startup.bind_callbacks(*args, fixes)
        self.assertEqual(payload, pack('<I', 0x50352) * 3)
        self.assertEqual(sites, {0: 0x50352, 4: 0x50352, 8: 0x50352})
        with self.assertRaises(ValueError):
            startup.bind_callbacks(*args, [fixes[0], fixes[2]])

    def test_same_text_does_not_make_the_two_board_errors_interchangeable(self):
        ds = 0x80000 + 0x484
        pointers = {4: ds, 8: ds + 7, 12: ds + 38}
        complete = {
            **pointers, 16: 0x80410, 20: 0x80415, 24: 0x8041a, 28: 0x80421,
            32: 0x80440, 36: 0x8045f, 40: 0x804cc, 44: 0x804dd,
            48: 0x80504, 52: 0x80504, 56: 0x80504, 60: 0x80504, 64: 0x80514,
        }
        self.assertEqual(startup.check_consumers('loadtext', complete), 16)
        complete[12] = complete[8]
        with self.assertRaisesRegex(ValueError, 'incoming DATA'):
            startup.check_consumers('loadtext', complete)

    def test_preserve_interior_pcx_and_selector_consumers(self):
        for name in ('viddefs', 'crtdefs'):
            _, ds, _, fields = startup.UNITS[name]
            expected = {offset: n for _, offset, n in fields}
            expected.update(startup.INTERIOR[name])
            values = [0x80000 + ds + offset for offset, n in expected.items() for _ in range(n)]
            sites = dict(enumerate(values))
            self.assertEqual(startup.check_consumers(name, sites), len(sites))
            sites[len(sites) - 1] -= 1
            with self.assertRaisesRegex(ValueError, 'incoming DATA'):
                startup.check_consumers(name, sites)

    def test_shared_symbol_cannot_claim_the_assembly_selector(self):
        from verify_c_leaf import DATA_OFFSETS
        self.assertEqual(DATA_OFFSETS['_saved_data_selector'], 0x289238)
        with patch.dict(DATA_OFFSETS, {'_exec_saved_data_selector': 0x289238}):
            with self.assertRaisesRegex(ValueError, 'conflicts with the CODE binding'):
                startup.check_consumers('execdefs', {})


if __name__ == '__main__':
    unittest.main()
