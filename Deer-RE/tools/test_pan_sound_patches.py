"""Protect the unpatched positional sound compiler output and data references."""
from unittest import TestCase

import verify_control as control


class PositionalSoundTests(TestCase):
    def test_no_instruction_or_operand_rewrites(self):
        for name in ("xyz_sound", "pan_3d_sound"):
            with self.subTest(name=name):
                self.assertNotIn(name, control.C_CODE_PATCHES)
                self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
                self.assertIn(("userdefs.h", "USERDEFS.H"), control.C_COMPILE_INCLUDE_FILES[name])
                bindings = control.C_SYMBOL_BINDINGS[name]
                for symbol in ("_ud", "_view_player", "_owners", "_sounds"):
                    self.assertEqual(bindings[symbol], (3, control.GAME_BSS[symbol][0]))

    def references(self, name, symbol):
        obj, address = control.C_SYMBOL_BINDINGS[name][symbol]
        entries = next(refs for key, _, _, refs in control.CODE if key == name)
        return {site: target - address for site, (_, _, o, target) in entries.items() if o == obj}

    def test_game_settings_operands(self):
        # The panner loads the short camera index in the high half of a dword.
        self.assertEqual(self.references("pan_3d_sound", "_ud")[0x2c1fd], 0x58b - 2)
        refs = self.references("xyz_sound", "_ud")
        self.assertEqual([refs[site] for site in (0x2b7fb, 0x2b898, 0x2b8d3)],
                         [0x5e3, 0xa73, 0x5db])

    def test_sector_lotag_is_relative_to_sector_base(self):
        self.assertEqual(self.references("pan_3d_sound", "_sectors")[0x2c38d], 34)
        for site in (0x2b9fa, 0x2bb21):
            self.assertEqual(self.references("xyz_sound", "_sectors")[site], 34)

    def test_channel_registration_uses_two_count_operands(self):
        counts = self.references("xyz_sound", "_sounds")
        self.assertEqual(sorted(site for site, offset in counts.items()
                                if site >= 0x2bdc8 and offset == 9), [0x2bdc8, 0x2bdf4])
        owners = self.references("xyz_sound", "_owners")
        self.assertEqual((owners[0x2bde7], owners[0x2bdee]), (0, 2))
