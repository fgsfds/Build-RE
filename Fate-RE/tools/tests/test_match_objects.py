import unittest
from match_objects import index, read_object, scan


def record(kind, payload):
    prefix = bytes([kind])+(len(payload)+1).to_bytes(2, 'little')+payload
    return prefix+bytes([-sum(prefix) & 255])


class ObjectMatching(unittest.TestCase):
    def fixture(self):
        code = bytes(range(32))
        blob = record(0x96, b'\x05_TEXT\x04CODE')
        blob += record(0x99, b'\x69'+len(code).to_bytes(4, 'little')+b'\x01\x02\x00')
        blob += record(0xa1, b'\x01\x00\x00\x00\x00'+code)
        blob += record(0x91, b'\x00\x01\x04test\x00\x00\x00\x00\x00')
        return blob, code

    def test_local_memory_writers_are_scoped_to_their_modules(self):
        from match_objects import read_code_object
        body, _ = self.fixture()
        local = record(0xb7, b'\0\1\x09mem_putc_' + bytes(5))
        for module in (b'sprintf', b'vsprintf'):
            blob = record(0x80, bytes([len(module)]) + module) + body + local
            self.assertEqual(read_object(blob)[1], [(1, 0, 'test')])
            self.assertEqual(read_code_object(blob)[1][-1], (1, 0, module.decode() + '_putc_'))

    def test_module_private_entries_do_not_become_exports(self):
        from match_objects import read_code_object
        body, code = self.fixture()
        for module, name in ((b'outtextr', b'OutputString_'),
                             (b'scrollwr', b'GrShift_'), (b'scrollwr', b'TxtShift_'),
                             (b'setvideor', b'SelectMode_'), (b'setvideor', b'_InitVariables_'),
                             (b'grhgcr', b'GraphicsMode_'), (b'grhgcr', b'_HercSetup_'),
                             (b'gregar', b'_EGAResetEO_'), (b'grvgar', b'_Setup19_'),
                             (b'grcgar', b'_CGAInit_'), (b'grcgar', b'_Setup6_'),
                             (b'grcgar', b'_Setup4_'), (b'grcgar', b'_TextInit_'),
                             (b'grsvgar', b'SuperVGASetMode_'), (b'grsvgar', b'_SuperVGAInit_'),
                             (b'grsvgar', b'_NoOp_'), (b'grsvgar', b'_SetPage_'),
                             (b'grsvgar', b'_SVGAReset_'), (b'grsvgar', b'_SVGAReset16_'),
                             (b'grsvgar', b'_Setup100_'), (b'grsvgar', b'_Setup128_'),
                             (b'grsvgar', b'_Setup640_'), (b'grsvgar', b'_Setup800_'),
                             (b'grsvgar', b'_Setup1024_'), (b'rand', b'initrandnext_'),
                             (b'sysmtyper', b'DCCEmulate_'), (b'sysmtyper', b'CheckMONO_'),
                             (b'sysmtyper', b'CheckCGA_'), (b'sysmtyper', b'ChkCursorReg_'),
                             (b'setrowsr', b'TextModeRows_'), (b'setrowsr', b'GrModeRows_'),
                             (b'setrowsr', b'Load_25_'), (b'setrowsr', b'Load_VGA_'),
                             (b'setrowsr', b'Load_EGA_'), (b'setrowsr', b'Load_MCGA_'),
                             (b'prtf', b'formstring_'), (b'prtf', b'getprintspecs_'),
                             (b'fprtf', b'file_putc_'), (b'noefgfmt', b'_no_support_loaded_'),
                             (b'initargv', b'_SplitParms_'), (b'chk8087', b'__save_8087_'),
                             (b'chk8087', b'__rest_8087_'), (b'grownear', b'__unlink_'),
                             (b'grownear', b'__LinkUpNewMHeap_'), (b'grownear', b'RationalAlloc_'),
                             (b'grownear', b'__CreateNewNHeap_'), (b'grownear', b'__AdjustAmount_')):
            header = record(0x80, bytes([len(module)]) + module)
            entry = b'\0\1' + bytes([len(name)]) + name
            for tag, width in ((0xb6, 2), (0xb7, 4)):
                local = record(tag, entry + bytes(width + 1))
                blob = header + body + local
                self.assertEqual(read_object(blob)[1], [(1, 0, 'test')])
                self.assertEqual(read_code_object(blob)[1], [(1, 0, 'test'), (1, 0, name.decode())])
                other = record(0x80, b'\5other') + body + local
                self.assertEqual(read_code_object(other)[1], [(1, 0, 'test')])
                past = record(tag, entry + len(code).to_bytes(width, 'little') + b'\0')
                with self.assertRaisesRegex(ValueError, 'outside CODE'):
                    read_code_object(header + body + past)

    def test_indices(self):
        self.assertEqual(index(b'\x81\x23', 0), (291, 2))

    def test_records_and_anchor(self):
        blob, code = self.fixture()
        segments, publics = read_object(blob)
        self.assertEqual(bytes(segments[1]['data']), code)
        self.assertEqual(publics, [(1, 0, 'test')])
        self.assertEqual(scan(blob, b'abcdef'+code)[0]['candidate_address'], '0x10006')

    def test_repeated_anchor_is_not_unique(self):
        blob, code = self.fixture()
        self.assertEqual(scan(blob, code+code), [])

    def test_truncation(self):
        blob, _ = self.fixture()
        with self.assertRaises(ValueError):
            read_object(blob[:-1])

    def test_bad_checksum(self):
        blob, _ = self.fixture()
        changed = bytearray(blob)
        changed[4] ^= 1
        with self.assertRaises(ValueError):
            read_object(changed)


def scalar_module(width=4, *, start=1, count=5, leaf=b'\0\0\1Z',
                  extent=7, extra=b'', segment=1):
    """A complete scalar initializer: one literal, a short fill and a literal."""
    wide = int(width == 4)

    def field(value):
        return value.to_bytes(width, 'little')

    return (record(0x80, b'\x01s') +
            record(0x96, b'\x05_DATA\x04DATA') +
            record(0x98 + wide, b'\x69' + field(extent) + b'\x01\x02\0') +
            record(0xa0 + wide, b'\x01' + field(0) + b'A') +
            record(0xa2 + wide, bytes([segment]) + field(start) + field(count) + leaf) +
            record(0xa0 + wide, b'\x01' + field(6) + b'B') +
            extra + record(0x8a, b'\0'))


class InitializedData(unittest.TestCase):
    def test_single_byte_leaf_16_and_32(self):
        for width in (2, 4):
            for fill in (b'\0', b'Z'):
                with self.subTest(width=width, fill=fill):
                    blob = scalar_module(width, leaf=b'\0\0\1' + fill)
                    segments, publics = read_object(blob, scalar_size=7)
                    self.assertEqual(segments[1]['data'], b'A' + 5 * fill + b'B')
                    self.assertEqual(publics, [])
                    segments, publics = read_object(blob)
                    self.assertEqual(segments[1]['data'], b'A' + 5 * fill + b'B')
                    self.assertEqual(publics, [])

    def test_nested_and_adjacent_iterated_data(self):
        for width in (2, 4):
            field = lambda value: value.to_bytes(width, 'little')
            nested = (field(2) + b'\x01\x00' + field(3) + b'\x00\x00\x02AB')
            adjacent = field(1) + b'\x00\x00\x03xyz'
            blob = (record(0x96, b'\x05_TEXT\x04CODE') +
                    record(0x99, b'\x69\x10\x00\x00\x00\x01\x02\0') +
                    record(0xa0 + int(width == 4), b'\x01' + field(0) + b'!') +
                    record(0xa2 + int(width == 4), b'\x01' + field(1) + nested + adjacent))
            segments, _ = read_object(blob)
            self.assertEqual(bytes(segments[1]['data']), b'!ABABABABABABxyz')

    def test_iterated_data_rejects_truncation_and_expansion(self):
        width = 2
        field = lambda value: value.to_bytes(width, 'little')
        prefix = (record(0x96, b'\x05_TEXT\x04CODE') +
                  record(0x98, b'\x69\x04\x00\x01\x02\0'))
        for payload in (field(1), field(1) + b'\x00',
                        field(0xffff) + b'\x00\x00\x01Z',
                        field(1) + b'\x01\x00' + field(1) + b'\x00\x00'):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                read_object(prefix + record(0xa2, b'\x01' + field(0) + payload))

    def test_iterated_data_nesting_limit(self):
        width = 2
        field = lambda value: value.to_bytes(width, 'little')
        block = field(1) + b'\x00\x00\x01Z'
        for _ in range(32):
            block = field(1) + b'\x01\x00' + block
        prefix = (record(0x96, b'\x05_TEXT\x04CODE') +
                  record(0x98, b'\x69\x01\x00\x01\x02\0'))
        with self.assertRaisesRegex(ValueError, 'nesting'):
            read_object(prefix + record(0xa2, b'\x01' + field(0) + block))

    def test_bounds_before_repeat_and_storage_allocation(self):
        for params in [dict(count=0), dict(count=0xffffffff), dict(extent=0xffffffff),
                       dict(extent=0), dict(segment=2)]:
            with self.subTest(params=params), self.assertRaises(ValueError):
                read_object(scalar_module(**params), scalar_size=7)
        for limit in (0, -1, True, 0xffffffff):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, 'extent'):
                read_object(scalar_module(), scalar_size=limit)

    def test_reject_implicit_zeros_overlaps_and_multiple_leaves(self):
        for params in [dict(start=0), dict(start=2), dict(count=4), dict(count=6),
                       dict(leaf=b'\0\0\1'), dict(leaf=b'\0\0\2ab'),
                       dict(leaf=b'\1\0\1Z'), dict(leaf=b'\0\0\1Z\0'*2)]:
            with self.subTest(params=params), self.assertRaises(ValueError):
                read_object(scalar_module(**params), scalar_size=7)
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            read_object(scalar_module(extent=8), scalar_size=8)

    def test_reject_fixups_externals_and_extra_storage(self):
        for kind in (0x8c, 0x9c, 0x9d, 0xb0, 0xc2, 0xc3):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'Unexpected'):
                read_object(scalar_module(extra=record(kind, b'\x01a\0')), scalar_size=7)
        extra = record(0x99, b'\x69\x07\0\0\0\x01\x02\0')
        with self.assertRaisesRegex(ValueError, 'storage'):
            read_object(scalar_module(extra=extra), scalar_size=7)

    def test_module_boundaries_and_checksum(self):
        module = scalar_module()
        for blob in (module[:-1], module + module, module[6:], module[:-5],
                     module[:4] + b'X' + module[5:]):
            with self.subTest(length=len(blob)), self.assertRaises(ValueError):
                read_object(blob, scalar_size=7)
