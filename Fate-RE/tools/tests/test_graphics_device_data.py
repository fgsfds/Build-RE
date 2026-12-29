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


class GraphicsStateTests(unittest.TestCase):
    def setUp(self):
        from verify_runtime_tables import state_pointers
        self.bind = state_pointers
        self.data = bytearray(181)
        self.names = [None, '__StdFont', '__ConfigBuffer']
        self.fields = [SimpleNamespace(segment=4, width=4, location=9, relative=False,
                                       frame=(5, None), target=(2, i), displacement=0, offset=site)
                       for i, site in enumerate((77, 177), 1)]

    def test_default_font_and_configuration(self):
        data, targets = self.bind(self.data, self.names, self.fields)
        self.assertEqual(len(data), 181)
        self.assertEqual(targets, {77: 0x1749c, 177: 0x2891fc})
        for site, value in targets.items():
            self.assertEqual(data[site:site + 4], value.to_bytes(4, 'little'))

    def test_require_ordered_and_unadjusted_targets(self):
        for fields in (self.fields[::-1], self.fields[:1], self.fields + self.fields):
            with self.assertRaises(ValueError):
                self.bind(self.data, self.names, fields)
        with self.assertRaises(ValueError):
            self.bind(self.data, [None, '__ConfigBuffer', '__StdFont'], self.fields)
        for site in (77, 177):
            data = self.data.copy()
            data[site] = 1
            with self.assertRaises(ValueError):
                self.bind(data, self.names, self.fields)


class ModeMapTests(unittest.TestCase):
    def setUp(self):
        from verify_runtime_tables import mode_map
        self.bind = mode_map
        self.data = bytearray(138)
        self.data[132:134] = b'\xff\xff'
        self.externals = [None]
        self.fields = []
        for index, mode in enumerate([*range(8), 11, *range(13, 20), *range(0x100, 0x106)]):
            if mode in (0, 1, 2, 3, 7):
                name = '__TextDevice'
            elif mode <= 6:
                name = '__GrCGA_6' if mode == 6 else '__GrCGA_4'
            elif mode == 11:
                name = '__GrHGC_11'
            elif mode < 17:
                name = f'__GrEGA_{mode}'
            elif mode <= 19:
                name = f'__GrVGA_{mode}'
            else:
                name = f'__GrSVGA_{0x100 if mode == 0x101 else mode:x}'
            self.externals.append(name)
            pos = 6 * index
            self.data[pos:pos+2] = mode.to_bytes(2, 'little')
            self.fields.append(SimpleNamespace(segment=4, width=4, location=9, relative=False,
                                               frame=(5, None), target=(2, index + 1),
                                               displacement=0, offset=pos + 2))

    def test_shared_devices_and_alignment(self):
        data, targets = self.bind(self.data, self.externals, self.fields)
        self.assertEqual(data[-8:], b'\xff\xff' + bytes(6))
        self.assertEqual(len(targets), 22)
        self.assertEqual(targets[50], 0x16e70)
        self.assertEqual(targets[26], targets[32])
        self.assertEqual(targets[98], targets[104])

    def test_rejects_wrong_order_modes_devices_and_addends(self):
        fields = self.fields
        for fixes in (fields[1:], [fields[0], *fields], [fields[1], fields[0], *fields[2:]]):
            with self.assertRaises(ValueError):
                self.bind(self.data, self.externals, fixes)
        for off in (0, 2, 132, 134):
            self.data[off] ^= 1
            with self.assertRaises(ValueError):
                self.bind(self.data, self.externals, fields)
            self.data[off] ^= 1
        self.externals[9] = '__GrEGA_EO'
        with self.assertRaises(ValueError):
            self.bind(self.data, self.externals, fields)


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

    def test_rejects_bad_callback_kinds_and_order(self):
        self.fixups[0], self.fixups[1] = self.fixups[1], self.fixups[0]
        with self.assertRaisesRegex(ValueError, 'reordered'):
            self.bind()
        self.fixups[0], self.fixups[1] = self.fixups[1], self.fixups[0]
        for key, value in (('relative', True), ('target', (2, 4)), ('offset', 4)):
            previous = getattr(self.fixups[0], key)
            setattr(self.fixups[0], key, value)
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.bind()
            setattr(self.fixups[0], key, previous)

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
