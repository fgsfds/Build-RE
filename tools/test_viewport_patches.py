from dataclasses import replace
import unittest
from unittest.mock import patch

from omf_fixups import Fixup
from verify_control import C_CODE_PATCHES, apply_c_code_patches


class ViewportPatchTests(unittest.TestCase):
    def relocation(self, offset, target):
        return Fixup(segment=1, offset=offset, width=4, location=9,
                     relative=False, frame=(1, 2), target=(2, target), displacement=0)

    def test_viewport_needs_no_operand_patches(self):
        self.assertNotIn('resize_view', C_CODE_PATCHES)

    def test_resize_preserves_mapped_operands_and_later_calls(self):
        for old_size, new_size, offsets in ((22, 20, {4: 4, 12: 15}), (27, 28, {9: 10, 14: 15})):
            with self.subTest(offsets=offsets):
                old, new = bytes(range(old_size)), bytes(new_size)
                fixes = [self.relocation(3 + site, i + 1) for i, site in enumerate(offsets)]
                tail = replace(self.relocation(3 + len(old), 3), relative=True)
                fixes.append(tail)
                with patch.dict(C_CODE_PATCHES, {'sample': ((old, new, offsets),)}):
                    result, adjusted = apply_c_code_patches('sample', b'abc' + old + bytes(4), fixes)
                    self.assertEqual(result, b'abc' + new + bytes(4))
                    self.assertEqual([fix.offset for fix in adjusted],
                                     [3 + site for site in offsets.values()] + [3 + len(new)])
                    for before, after in zip(fixes, adjusted):
                        self.assertEqual(replace(before, offset=after.offset), after)

    def test_expansion_cannot_hide_an_unmapped_operand(self):
        mapping = (b'old' * 5, b'new' * 21)
        old, new = mapping
        self.assertEqual(len(new) - len(old), 48)
        later = self.relocation(len(old), 1)
        with patch.dict(C_CODE_PATCHES, {'clear': (mapping,)}):
            result, adjusted = apply_c_code_patches('clear', old + bytes(4), [later])
            self.assertEqual(result, new + bytes(4))
            self.assertEqual(adjusted, [replace(later, offset=len(new))])
            with self.assertRaisesRegex(ValueError, 'overlaps relocation'):
                apply_c_code_patches('clear', old, [self.relocation(1, 1)])
            with self.assertRaisesRegex(ValueError, 'Expected one'):
                apply_c_code_patches('clear', old + old, [])


if __name__ == '__main__':
    unittest.main()
