import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import graphics_device_data as graphics


class GraphicsDeviceDataTests(unittest.TestCase):
    def test_link_checks_decoded_table_and_callback_count(self):
        import build_object_images as images
        payload = b'graphics data'
        row = dict(object='grcga.obj', raw_offset='0x1234', bytes=len(payload),
                   object_sha256='different metadata', le_targets=1,
                   payload_sha256=sha256(payload).hexdigest())
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'grcga.obj').write_bytes(b'host-specific metadata')
            with patch.object(images, 'read_inventory', return_value=[row]), \
                 patch.object(images, 'load_fonts', return_value=[]), \
                 patch.object(graphics, 'bind_table', return_value=(payload, {0: 123})) as bind:
                self.assertEqual(list(images.data_images(path, path, b'')), [(0x1234, payload)])
                bind.return_value = (payload, {})
                with self.assertRaises(ValueError):
                    list(images.data_images(path, path, b''))
                bind.return_value = (b'changed data', {0: 123})
                with self.assertRaises(ValueError):
                    list(images.data_images(path, path, b''))

    def setUp(self):
        self.segment = {'cls': 'DATA', 'data': bytes(80)}
        self.fix = SimpleNamespace(segment=1, width=4, location=9, relative=False,
                                   frame=(1, 2), target=(2, 1), displacement=0, offset=0)

    def bind(self, fixups, externals):
        with patch.object(graphics, 'read_object', return_value=([None, self.segment],
                                                                [(1, 0, '_graphics_hercules_device')])), \
             patch.object(graphics, 'read_fixups', return_value=fixups), \
             patch.object(graphics, 'read_externals', return_value=externals):
            return graphics.bind_table('gfxherc.obj', b'object')

    def test_callback_is_bound_to_code_relative_offset(self):
        data, targets = self.bind([self.fix], [None, 'gfx_cb_70293_'])
        self.assertEqual(data[:4], (0x60293).to_bytes(4, 'little'))
        self.assertEqual(targets, {0: 0x70293})

    def test_rejects_unsupported_and_duplicate_fixups(self):
        for fixups, names in (([self.fix, self.fix], [None, 'gfx_cb_70293_']),
                              ([self.fix], [None, 'unknown'])):
            with self.assertRaises(ValueError):
                self.bind(fixups, names)
        self.fix.relative = True
        with self.assertRaises(ValueError):
            self.bind([self.fix], [None, 'gfx_cb_70293_'])


class CGADeviceTests(unittest.TestCase):
    def setUp(self):
        self.code = bytearray(389)
        self.code[123] = 0xc3
        self.data = bytearray(240)
        self.private = [(1, 0, '_CGAInit_'), (1, 123, '_NoOp_'), (1, 124, '_Setup6_'),
                        (1, 250, '_Setup4_'), (1, 359, '_TextInit_')]
        self.publics = [(4, 0, '__GrCGA_4'), (4, 80, '__GrCGA_6'), (4, 160, '__TextDevice')]
        self.local = {2, 3}
        self.fixups = [SimpleNamespace(segment=4, width=4, location=9, relative=False,
                                       frame=(5, None), target=(2, 1 + i % 3), displacement=0, offset=4*i)
                       for i in range(44)]

    def bind(self):
        def read_object(blob, *, local_symbols):
            local_symbols.extend(self.private)
            return [None, dict(name='graph_text', cls='CODE', data=self.code), None, None,
                    dict(name='_DATA', cls='DATA', data=self.data)], self.publics

        def read_externals(blob, *, local_indices):
            local_indices.update(self.local)
            return [None, '_MoveUp_', '_NoOp_', '_Setup4_']

        with patch.object(graphics, 'read_object', read_object), \
             patch.object(graphics, 'read_externals', read_externals), \
             patch.object(graphics, 'read_fixups', return_value=self.fixups):
            return graphics.bind_table('grcga.obj', b'object')

    def test_external_private_and_shared_return_callbacks(self):
        data, targets = self.bind()
        self.assertEqual(len(targets), 44)
        for offset, address in ((0, 0x71e08), (4, 0x700df), (8, 0x7015e)):
            self.assertEqual(targets[offset], address)
            self.assertEqual(int.from_bytes(data[offset:offset+4], 'little'), address - 0x10000)
        self.assertEqual(data[176:], bytes(64))

    def test_rejects_incomplete_or_excess_callbacks(self):
        last = self.fixups.pop()
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            self.bind()
        last.offset = 176
        self.fixups.append(last)
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            self.bind()

    def test_rejects_visibility_layout_and_padding_changes(self):
        for target, index, value in ((self.code, 123, 0x90), (self.data, 176, 1),
                                     (self.private, 1, (1, 124, '_NoOp_')),
                                     (self.publics, 1, (4, 84, '__GrCGA_6'))):
            original = target[index]
            target[index] = value
            with self.assertRaises(ValueError):
                self.bind()
            target[index] = original
        self.local.remove(2)
        with self.assertRaisesRegex(ValueError, 'visibility'):
            self.bind()
