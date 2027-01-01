"""Small loader-order and branch regressions independent of the DOS toolchain."""
from struct import pack
import unittest

from check_group import direct_call
from check_group_order import page_order


class GroupTests(unittest.TestCase):
    def test_reverse_fields_only_within_a_record(self):
        order = {12: (0, 4, 0), 16: (0, 4, 1), 4: (0, 9, 2),
                 8: (1, 1, 0), 0: (1, 1, 1)}
        page = dict.fromkeys(sorted(order), 4)
        self.assertEqual(page_order(page, order), [16, 12, 4, 0, 8])

    def test_next_target_width_determines_flush(self):
        # 67 short and four long targets use 505 bytes. Exactly one
        # short target would still fit. A long one must start a block.
        order = {i: (i, 0, 0) for i in range(73)}
        page = dict.fromkeys(range(67), 2)
        page.update(dict.fromkeys(range(67, 73), 4))
        self.assertEqual(page_order(page, order), [71, 72, *range(71)])
        page[71] = 2
        self.assertEqual(page_order(page, order), [72, *range(72)])

    def test_reverse_multiple_blocks(self):
        order = {i: (i, 0, 0) for i in range(119)}
        self.assertEqual(page_order(dict.fromkeys(order, 4), order),
                         [*range(112, 119), *range(56, 112), *range(56)])

    def test_reject_wrong_width(self):
        with self.assertRaisesRegex(ValueError, 'target width'):
            page_order({0: 1}, {0: (0, 0, 0)})

    def test_direct_call(self):
        direct_call(b'\xe8' + pack('<i', -5), 0x10001, 0x10000)
        direct_call(b'\xe8' + pack('<i', 3), 0x10001, 0x10008)
        for code in (b'\xe9' + pack('<i', -5), b'\xe8' + pack('<i', -4), b'\xe8\xfb\xff\xff'):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, 'direct call'):
                direct_call(code, 0x10001, 0x10000)


if __name__ == '__main__':
    unittest.main()
