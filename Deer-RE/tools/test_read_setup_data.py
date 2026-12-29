from dataclasses import replace
import struct
import unittest

from omf_fixups import Fixup
from verify_control import C_CODE_PATCHES, split_read_setup_data


class SetupReaderDataTests(unittest.TestCase):
    def fixture(self):
        code = bytearray(1899)
        code[:16] = b'RedneckMacro# \0\x90'
        fixes = []
        for index, target in enumerate((0x14f9, 0x150f, 0x1505, 0x152d, 0x150f, 0x150f)):
            site = 16 + 4 * index
            struct.pack_into('<I', code, site, target - 0xe08 + 40)
            fixes.append(self.fixup(site))
        fixes.extend((self.fixup(55), self.fixup(1813)))
        struct.pack_into('<I', code, 1813, 16)
        return code, fixes, [None], [None, {'cls': 'CODE'}], [(1, 40, 'read_setup_')]

    def fixup(self, offset):
        return Fixup(segment=1, offset=offset, width=4, location=9,
                     relative=False, frame=(1, 2), target=(0, 1), displacement=0)

    def test_binds_both_data_references_and_discards_verified_prefix(self):
        args = self.fixture()
        code, fixes, externals = split_read_setup_data(*args)
        self.assertEqual(len(code), 1859)
        self.assertEqual([fix.offset for fix in fixes], [15, 1773])
        self.assertEqual([fix.target for fix in fixes], [(2, 1), (2, 2)])
        self.assertEqual(externals, [None, '_reader_macro_template', '_reader_dispatch_table'])
        for fix in fixes:
            self.assertEqual(code[fix.offset:fix.offset + 4], bytes(4))
            self.assertEqual(fix.frame, (1, 2))

    def test_rejects_changed_template_and_table_targets(self):
        for site in (0, 16, 20, 24, 28, 32, 36):
            with self.subTest(site=site):
                args = self.fixture()
                args[0][site] ^= 1
                with self.assertRaises(ValueError):
                    split_read_setup_data(*args)

    def test_rejects_changed_table_fixup_and_unexpected_internal_reference(self):
        for index, change in ((0, {'relative': True}), (0, {'target': (0, 2)}),
                              (6, {'offset': 56}), (7, {'displacement': 4})):
            with self.subTest(index=index, change=change):
                args = self.fixture()
                args[1][index] = replace(args[1][index], **change)
                with self.assertRaises(ValueError):
                    split_read_setup_data(*args)

    def test_switch_targets_need_no_name_option_adjustment(self):
        self.assertNotIn('read_setup', C_CODE_PATCHES)
        args = self.fixture()
        for offset in range(16, 40, 4):
            raw, = struct.unpack_from('<I', args[0], offset)
            struct.pack_into('<I', args[0], offset, raw - 1)
        with self.assertRaisesRegex(ValueError, 'table target'):
            split_read_setup_data(*args)


if __name__ == '__main__':
    unittest.main()
