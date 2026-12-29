"""Recheck the isolated Build clear bodies in the Deer gameplay units."""
from unittest import TestCase

import code_attribution as coverage
import verify_control as control


class GameClearTests(TestCase):
    def test_two_kinds_of_clear_keep_disjoint_offsets(self):
        total = 0
        for name, (size, byte_sites, dword_sites) in coverage.GAME_CLEARS.items():
            with self.subTest(name=name):
                self.assertNotIn(name, control.C_CODE_PATCHES)
                text = coverage.attribution_source(name)
                code = bytearray(size)
                used = set()
                for sites, body in ((byte_sites, coverage.RENDER_CLEAR_BYTE_SEQUENCE),
                                    (dword_sites, b"\xf3\xab")):
                    for pos in sites:
                        self.assertTrue(used.isdisjoint(range(pos, pos + len(body))))
                        used.update(range(pos, pos + len(body)))
                        code[pos:pos + len(body)] = body
                self.assertEqual(coverage.game_clear_bytes(name, text, code), len(used))
                total += len(used)
                for pos in byte_sites + dword_sites:
                    code[pos] ^= 1
                    with self.assertRaisesRegex(ValueError, "instructions"):
                        coverage.game_clear_bytes(name, text, code)
                    code[pos] ^= 1
                for bad in (text.replace("rep stosd", "rep stosw"),
                            text + "\nclearbufbyte(p, 1, 0);\n", text + "\n__asm { nop }\n"):
                    with self.assertRaisesRegex(ValueError, "clear helper"):
                        coverage.game_clear_bytes(name, bad, code)
        self.assertEqual(total, 675)
