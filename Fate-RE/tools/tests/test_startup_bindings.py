"""Negative controls for the startup callbacks, DOS EXEC state and service fixups."""
from copy import deepcopy
from struct import pack, pack_into
import unittest

from startup_bindings import check_file_storage, check_hooks, check_service_order, check_storage, stored_data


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


class FileData(unittest.TestCase):
    def setUp(self):
        self.data = bytearray(0x1414)
        self.data[0x13a4:0x13b8] = bytes.fromhex('00 09 01 01 0b 06 04 05 05 05 02 03 ff ff 07 08 06 08 01 ff')
        pack_into('<6I', self.data, 0x13bc, 20, 1, 2, 2, 3, 2)
        pack_into('<I', self.data, 0x1410, 0x13c0)
        self.field = dict(object=2, object_offset=0x1410, width=4, kind='LE:7', addend=0,
                          target=dict(object=2, offset=0x13c0))
        symbols = {'___nheapbeg': 0x1344, '___MiniHeapRover': 0x1348,
                   '___LargestSizeB4MiniHeapRover': 0x134c, '_xlat': 0x13a4,
                   '___NFiles': 0x13bc, '__iomode': 0x1410, '___iob': 0x10d8}
        self.refs = [dict(target=dict(external=k), object=2, inferred_base=v) for k, v in symbols.items()]

    def verify(self, records, refs):
        check_file_storage(self.data, records, {'files': dict(bindings=refs)}, False)

    def test_heap_error_table_descriptor_count_and_modes(self):
        self.verify([self.field], self.refs)
        for pos in (0x1344, 0x134f, 0x13a4, 0x13b7, 0x13bc, 0x13c0, 0x140f, 0x1410, 0x1413):
            self.data[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaisesRegex(ValueError, 'Wrong CRT storage'):
                self.verify([self.field], self.refs)
            self.data[pos] ^= 1

    def test_descriptor_pointer_requires_one_matching_field(self):
        for bad in ([], [self.field] * 2, [dict(self.field, width=2)], [dict(self.field, addend=1)],
                    [self.field, dict(self.field, object_offset=0x1341)],
                    [dict(self.field, target=dict(object=2, offset=0x13bc))]):
            with self.assertRaisesRegex(ValueError, 'descriptor mode pointer'):
                self.verify(bad, self.refs)

    def test_all_file_symbols_must_bind_their_own_target(self):
        for bad in (self.refs[1:], self.refs + [dict(self.refs[0], object=1)],
                    self.refs + [dict(self.refs[-1], inferred_base=0x10dc)]):
            with self.assertRaises(ValueError):
                self.verify([self.field], bad)


class ServiceOrder(unittest.TestCase):
    def setUp(self):
        self.callbacks = [dict(site=0x20000 + address, object=2, object_offset=address,
                               width=4, kind='LE:7', target=dict(object=1, offset=400), addend=0)
                          for address in (96, 100)]
        self.positions = {'noefgfmt': dict(offset=400, address=0x10190,
                                         bindings=[dict(site=4, relative=False, object=2, offset=96)],
                                         fixup_order=dict(unique_sites=1, pages=[
                                             dict(fields=1, compatible=['input', 'reverse_within_blocks'],
                                                  interleaved=0)]))}

    def test_loader_callback_order_depends_on_linker(self):
        for demo, legacy in ((False, False), (True, True), (False, True)):
            rows = self.callbacks[::-1] if demo or legacy else self.callbacks
            check_service_order(rows, self.positions, 96, demo=demo, legacy=legacy)
            for bad in (rows[::-1], rows[:1], rows + rows[:1], [dict(rows[0], width=2), rows[1]],
                        [dict(rows[0], target=dict(object=1, offset=401)), rows[1]]):
                with self.assertRaises(ValueError):
                    check_service_order(bad, self.positions, 96, demo=demo, legacy=legacy)

    def test_reject_unexplained_interleaving_and_incomplete_heap_fields(self):
        page = self.positions['noefgfmt']['fixup_order']['pages'][0]
        for change in (dict(fields=0), dict(interleaved=1), dict(compatible=['reverse_within_blocks'])):
            bad = deepcopy(self.positions)
            bad['noefgfmt']['fixup_order']['pages'][0] = dict(page, **change)
            with self.assertRaises(ValueError):
                check_service_order(self.callbacks, bad, 96, demo=False, legacy=False)
        self.positions['grownear'] = dict(self.positions['noefgfmt'], fixup_order=dict(
            unique_sites=1, pages=[dict(page, interleaved=57)]))
        with self.assertRaisesRegex(ValueError, 'interleaved grownear'):
            check_service_order(self.callbacks, self.positions, 96, demo=False, legacy=False)

    def test_105_heap_fields_follow_source_archive_page_order(self):
        offsets = [1084, 1100, 1116, 1125, 1177, 1345, 1354, 1363, 1393, 4, 17, 23, 36,
                   70, 173, 421, 459, 536, 553, 572, 588, 594, 691, 701, 720, 829, 842,
                   862, 1004, 1013, 1022, 1044, 1060]
        page = dict(fields=33, interleaved=55, compatible=[])
        self.positions['grownear'] = dict(address=0x138a7, bindings=[
            dict(site=i, relative=False, object=2, offset=3*i) for i in sorted(offsets)],
            fixup_order=dict(unique_sites=33, pages=[page]))
        fields = [dict(site=0x138a7+i, object=1, kind='LE:7', width=4, addend=0,
                       target=dict(object=2, offset=3*i)) for i in offsets]
        check_service_order(fields + self.callbacks, self.positions, 96, demo=False, legacy=False)
        for bad in (fields[-3:] + fields[:-3], fields[:-1], fields + fields[:1],
                    [dict(fields[0], target=fields[1]['target'])] + fields[1:]):
            with self.assertRaises(ValueError):
                check_service_order(bad + self.callbacks, self.positions, 96, demo=False, legacy=False)
        page['interleaved'] = 57
        with self.assertRaisesRegex(ValueError, 'interleaved grownear'):
            check_service_order(fields + self.callbacks, self.positions, 96, demo=False, legacy=False)

    def test_interleaved_x87_targets_must_follow_demo_order(self):
        offsets = [13, 126, 120, 111, 81, 71, 60, 46, 38, 32, 26, 21]
        self.positions['chk8087'] = dict(address=0x13000, bindings=[
            dict(site=i, relative=False, object=2, offset=3*i) for i in sorted(offsets)],
            fixup_order=dict(unique_sites=12, pages=[dict(fields=12, interleaved=99, compatible=[])]))
        fields = [dict(site=0x13000+i, object=1, kind='LE:7', width=4, addend=0,
                       target=dict(object=2, offset=3*i)) for i in offsets]
        rows = fields + self.callbacks[::-1]
        check_service_order(rows, self.positions, 96, demo=True, legacy=True)
        for changed in (rows[1:2] + rows[:1] + rows[2:], rows[1:],
                        [dict(rows[0], target=rows[1]['target'])] + rows[1:]):
            with self.assertRaises(ValueError):
                check_service_order(changed, self.positions, 96, demo=True, legacy=True)
