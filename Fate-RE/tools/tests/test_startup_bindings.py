"""Negative controls for the source-built exit hooks and DOS EXEC state."""
from copy import deepcopy
from struct import pack, pack_into
import unittest

from startup_bindings import check_hooks, check_storage, stored_data


class StartupData(unittest.TestCase):
    def test_only_stored_object_two_bytes_are_read(self):
        blob = bytearray(0x3000)
        pack_into('<I', blob, 60, 0x80)
        blob[0x80:0x82] = b'LE'
        pack_into('<I', blob, 0xa8, 4096)
        pack_into('<II', blob, 0xc0, 0xa0, 2)
        pack_into('<I', blob, 0x100, 0x1000)
        pack_into('<6I', blob, 0x138, 6000, 0x20000, 3, 2, 1, 0)
        blob[0x2000] = 1
        self.assertEqual(stored_data(blob), b'\x01' + bytes(4095))
        self.assertEqual(stored_data(blob[:0x2008]), b'\x01' + bytes(7))
        pack_into('<I', blob, 0x138, 3)
        self.assertEqual(stored_data(blob), b'\x01\0\0')
        pack_into('<I', blob, 0x144, 0)
        with self.assertRaises(ValueError):
            stored_data(blob)

    def test_only_three_code_pointers_may_intersect_the_data(self):
        block = bytearray(160)
        block[4:16] = pack('<III', 37, 37, 37)
        block[104:152] = b'Not enough memory to allocate file structures\r\n\0'
        sites = [dict(object=2, object_offset=at, kind='LE:7', width=4, addend=0,
                      target=dict(object=1, offset=37)) for at in (12, 8, 4)]

        def check(rows):
            check_storage(block, rows, 4, 32, 104, 37)

        check(sites)
        check(sites + [dict(sites[0], object_offset=0), dict(sites[1], object_offset=72)])
        for start, end in [(4, 16), (32, 72), (104, 152)]:
            for index in range(start, end):
                block[index] ^= 1
                with self.assertRaises(ValueError):
                    check(sites)
                block[index] ^= 1
            for offset in (start - 3, start, end - 1):
                with self.assertRaises(ValueError):
                    check(sites + [dict(sites[0], object_offset=offset)])
        for key, value in [('object', 1), ('object_offset', 4), ('kind', 'LE:3'), ('width', 2),
                           ('addend', 1), ('target', dict(object=2, offset=37)),
                           ('target', dict(object=1, offset=38))]:
            with self.assertRaises(ValueError):
                check([dict(sites[0], **{key: value}), *sites[1:]])

    def test_private_and_public_exit_names_cannot_be_interchanged(self):
        fields = [dict(section=dict(name='_TEXT')) for _ in range(52)]
        for offset in (0, 4, 8):
            target = '__null_int23_exit_' if offset == 4 else '_null_exit_rtn_'
            fields.append(dict(section=dict(name='_DATA', size=12), member=dict(name='exit'),
                               target=dict(external=target, local=offset != 4), site=offset, frame='target',
                               displacement=0, stored='00000000', relative=False, addend=0, kind='OMF:9', width=4))
        check_hooks(fields)
        for i in (52, 53, 54):
            for key, value in [('site', 3), ('relative', True), ('frame', 'group'), ('displacement', 4),
                               ('stored', '01000000'), ('target', fields[52 if i == 53 else 53]['target'])]:
                bad = deepcopy(fields)
                bad[i][key] = value
                with self.assertRaises(ValueError):
                    check_hooks(bad)
        with self.assertRaises(ValueError):
            check_hooks(fields[:-1])
