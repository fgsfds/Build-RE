"""Mutation tests for the privately linked player phases."""
from struct import pack_into
import unittest

import bind_player_activation_sections as use
import bind_player_vertical_pose as pose
import bind_player_weapon_sections as weapon
from player_link import check_bridge, check_storage, check_walk_frame


class PlayerLink(unittest.TestCase):
    def test_large_public_offsets_and_aliases(self):
        models = (pose.DATA, use.DATA, weapon.DATA)
        storage = {'_randomseed': 0}
        groups = {}
        for group in models:
            for name, original in group.items():
                storage[name] = groups.setdefault(original, 4 + 4 * len(groups))
        storage.update(_activation_sprites=0x500, _activation_sectors=0x2c500,
                       _walls_and_sine=0x36500, _activation_walls=0x37500)
        check_storage(storage, 0x2c500, 0x77500, models)
        for name in ('_activation_sectors', '_walls_and_sine', '_activation_walls'):
            wrong = dict(storage)
            wrong[name] &= 0xffff
            with self.assertRaisesRegex(ValueError, 'Wrapped'):
                check_storage(wrong, 0x2c500, 0x77500, models)
        for name in ('_weapon_player_mode', '_activation_latch'):
            wrong = dict(storage)
            wrong[name] += 1
            with self.assertRaisesRegex(ValueError, 'alias'):
                check_storage(wrong, 0x2c500, 0x77500, models)
        wrong = dict(storage, _horizontal_x=storage['_horizontal_y'])
        with self.assertRaisesRegex(ValueError, 'alias'):
            check_storage(wrong, 0x2c500, 0x77500, models)

    def test_event_restore_call_targets_and_frame_cleanup(self):
        entry = 99
        raw = bytearray(entry) + bytearray.fromhex(
            '55 57 56 53 52 e8 00000000 ff 74 24 04 83 ec 08 e8 00000000 '
            '83 ec 08 e8 00000000 83 c4 18 5b 5e 5f 5d c3')
        targets = (14, 55, 73)
        for site, target in zip((6, 18, 26), targets, strict=True):
            pack_into('<i', raw, entry + site, target - (entry + site + 4))
        check_bridge(raw, entry, targets)
        for i in range(entry, len(raw)):
            bad = raw.copy()
            bad[i] ^= 1
            with self.assertRaises(ValueError, msg=i):
                check_bridge(bad, entry, targets)

    def test_walk_calls_deferred_path_tail_and_traps(self):
        raw = bytearray.fromhex(
            '53 51 52 56 57 55 83 ec 14 e8 00000000 83 ec 04 e8 00000000 eb 11 '
            '8b 04 24 89 44 24 10 0f bf c6 89 44 24 08 83 c4 04 e8 00000000 '
            '83 c4 0c e8 00000000 83 ec 18 e8 00000000 eb 03 83 c4 04 83 c4 18 '
            '5d 5f 5e 5a 59 5b c3 cc c2 18 00 cc c2 10 00 cc c2 18 00 cc c3')
        targets = (91, 267, 717, 1044, 878)
        for at, target in zip((10, 18, 42, 50, 58), targets, strict=True):
            pack_into('<i', raw, at, target - (at + 4))
        check_walk_frame(raw, targets)
        for i in range(len(raw)):
            altered = raw.copy()
            altered[i] ^= 1
            with self.subTest(offset=i), self.assertRaises(ValueError):
                check_walk_frame(altered, targets)
        with self.assertRaises(ValueError):
            check_walk_frame(raw, targets[:-1])
