"""The two map loaders share a one-based, serialized door registry."""
from struct import unpack_from
import unittest

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32

import check_board_loader as loader


class BoardDoors(unittest.TestCase):
    def test_fresh_map_clears_active_only_on_destination(self):
        for initial, flag in ((True, 0x5a5a), (False, 0)):
            (counts, ids, xy), rows = loader.door_tables(25, initial, False, (9, 61, 17, 163))
            self.assertEqual(unpack_from('<h', counts, 50), (2,))
            self.assertEqual(unpack_from('<4h', ids, 25 * 128 + 4), (1, flag, 3, flag))
            self.assertEqual(unpack_from('<4i', xy, 25 * 256 + 8), (-329, 1117, -387, 1151))
            self.assertEqual([r[1] for r in rows], [61, 163])

    def test_modified_map_preserves_count_and_tables(self):
        (counts, ids, xy), rows = loader.door_tables(1, False, True, (7,) * 32)
        self.assertEqual(unpack_from('<h', counts, 2), (17,))
        self.assertEqual(ids + xy, b'\x5a' * (26 * (128 + 256)))
        self.assertFalse(rows)

    def test_rejected_registration_stops_before_next_board(self):
        (counts, ids, xy), rows = loader.door_tables(0, False, False, (6,) * 32)
        self.assertEqual(unpack_from('<h', counts), (32,))
        self.assertEqual(len(rows), 31)
        self.assertEqual(unpack_from('<2h', ids, 124), (30, 0))
        self.assertEqual(unpack_from('<2i', xy, 248), (-64, 64))
        self.assertEqual(ids[128:132] + xy[256:264], b'\x5a' * 12)

    def test_corruption_in_either_table_or_guards_is_visible(self):
        cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        cpu.mem_map(0, 0x400000)
        expected, _ = loader.door_tables(25, False, False, (8,) * 31)
        for (name, _), payload in zip(loader.DOOR_FIELDS, expected, strict=True):
            cpu.mem_write(loader.d(name), bytes(payload))
        loader.check_door_tables(cpu, expected)
        for (name, stride), payload in zip(loader.DOOR_FIELDS, expected, strict=True):
            for offset in (0, 25 * stride - 1, 25 * stride, len(payload) - 1):
                at = loader.d(name) + offset
                cpu.mem_write(at, bytes([payload[offset] ^ 1]))
                with self.subTest(name=name, offset=offset), self.assertRaises(AssertionError):
                    loader.check_door_tables(cpu, expected)
                cpu.mem_write(at, bytes([payload[offset]]))
