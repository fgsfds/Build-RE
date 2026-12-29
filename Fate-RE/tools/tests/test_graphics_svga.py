import unittest
from types import SimpleNamespace
from unittest.mock import patch

import graphics_svga as svga


class SuperVGADeviceTests(unittest.TestCase):
    def setUp(self):
        self.publics = [(4, 180 + 80*i, '__GrSVGA_' + mode)
                        for i, mode in enumerate(('100', '102', '103', '104', '105'))]
        self.private = [(4, 0, '__SuperVGAModes'), (4, 132, '__VGAPageFunc')]
        self.private.extend((1, start, name) for start, _, name, _, _ in svga.PARTS if name)
        self.locals = {2}
        self.fixups = [SimpleNamespace(segment=4, width=4, location=9, relative=False,
                                       frame=(5, None), target=(2, 1 if off < 180 else 2),
                                       displacement=0, offset=off) for off in range(132, 580, 4)]

    def bind(self):
        def read_object(blob, *, local_symbols):
            local_symbols.extend(self.private)
            return [None, dict(cls='CODE', data=bytes(1779)), None, None,
                    dict(cls='DATA', name='_DATA', data=bytes(580))], self.publics

        def read_externals(blob, *, local_indices):
            local_indices.update(self.locals)
            return [None, '_PageVESA_', '_SuperVGAInit_']

        with patch.object(svga, 'read_object', read_object), \
             patch.object(svga, 'read_externals', read_externals), \
             patch.object(svga, 'read_fixups', return_value=self.fixups):
            return svga.bind_devices(b'object')

    def test_page_and_private_device_callbacks(self):
        data, targets = self.bind()
        page, init = svga.EXTERNAL['_PageVESA_'], svga.BASE + 986
        self.assertEqual(targets, {off: page if off < 180 else init for off in range(132, 580, 4)})
        self.assertEqual(data, bytes(132) + (page - 0x10000).to_bytes(4, 'little') * 12
                         + (init - 0x10000).to_bytes(4, 'little') * 100)

    def test_rejects_missing_export_and_shifted_private_entry(self):
        last = self.publics.pop()
        with self.assertRaises(ValueError):
            self.bind()
        self.publics.append(last)
        self.private[3] = (1, 987, '_SuperVGAInit_')
        with self.assertRaises(ValueError):
            self.bind()

    def test_rejects_incorrect_reference_visibility(self):
        for indices in (set(), {1, 2}):
            self.locals = indices
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                self.bind()

    def test_rejects_wrong_frame_duplicate_and_missing_callback(self):
        last = self.fixups.pop()
        with self.assertRaises(ValueError):
            self.bind()
        self.fixups.extend([last, last])
        with self.assertRaises(ValueError):
            self.bind()
        self.fixups.pop()
        last.frame = (1, 2)
        with self.assertRaises(ValueError):
            self.bind()
