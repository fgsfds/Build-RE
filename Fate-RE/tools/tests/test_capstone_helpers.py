"""Exercise the VGA boundary, historical object pins and port-read ownership."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import capstone_helpers as helpers


def digest(blob):
    return sha256(blob).hexdigest()


def row(address, count, obj='vgapal.obj', kind='inline assembly'):
    return dict(raw_offset=hex(address + helpers.RAW_BIAS), region='CODE', bytes=count,
                implementation=kind, object=obj)


class OriginalAssembly(unittest.TestCase):
    def setUp(self):
        self.video, self.network = helpers.VIDEO, helpers.MULTI
        self.read = self.network + 1324 + 369
        image = bytearray(helpers.RAW_BIAS + self.network + helpers.SIZE)
        image[self.read + helpers.RAW_BIAS] = 0xec
        self.image = bytes(image)
        member = dict(package='multi', member='multi.obj', member_sha256=helpers.donors.WHAVEN['MULTI.OBJ'],
                      address=hex(self.network), size=helpers.SIZE, references=623)
        self.history = dict(members=[member])
        self.pointers = {self.network: 0x10000}
        self.enterContext(patch.multiple(helpers, VIDEO_SHA=digest(bytes(50)),
                                        MULTI_SHA=digest(self.image[-helpers.SIZE:]),
                                        POINTERS=helpers.signature([[3, 0x10000]])))

    def test_only_existing_inline_instructions(self):
        before = row(self.video-1, 1, kind='assembly table or alignment')
        first = row(self.video, 9, kind='compiler instructions')
        read = dict(row(self.read, 1, 'initnet.obj'), alternatives=['multi/multi.obj'])
        rows = [before.copy(), first.copy(), row(self.video+9, 13), row(self.video+40, 9), read.copy()]
        helpers.tag(rows, self.image, self.pointers, self.history)
        self.assertEqual(rows[:2], [before, first])
        self.assertEqual([r['historical_helper'] for r in rows[2:]], ['asmwaitvrt', 'asmsetpalette', 'kinp'])
        self.assertTrue(all(r['historical_assembly'] for r in rows[2:]))
        for bad in (row(self.video+22, 2), row(self.video+49, 2), row(self.video, 1, 'other.obj'),
                    dict(read, bytes=2), dict(read, object='other.obj'), dict(read, alternatives=[])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                helpers.tag([bad], self.image, self.pointers, self.history)

    def test_network_boundaries_stop_before_compiler_output(self):
        image = bytearray(self.image)
        rows = []
        for offset, obj, body in (
                (0x164, 'initnet', b'\xcd\x7a'), (0x18e, 'initnet', b'\xcd\x2f'),
                (0x265, 'initnet', b'\xcd\x7a'), (0x277, 'initnet', b'\xcd\x7a'),
                (0x1b8f, 'netinitc', b'\xfc\x66\x8c\xd8'),
                (0x2238, 'ipxsock', b'\xcd\x7a'), (0x224d, 'ipxsock', b'\xcd\x7a'),
                (0x225f, 'ipxsock', b'\xcd\x7a')):
            address = self.network + offset
            start = address + helpers.RAW_BIAS
            image[start:start+len(body)] = body
            rows.append(dict(row(address, len(body), obj+'.obj'), alternatives=['multi/multi.obj']))
        move = row(self.network + 0x1b93, 2, 'netinitc.obj', 'compiler instructions')
        image[0x686bd:0x686bf] = b'\x8e\xc0'
        with patch.object(helpers, 'MULTI_SHA', digest(image[-helpers.SIZE:])):
            checked = [r.copy() for r in rows] + [move.copy()]
            helpers.tag(checked, image, self.pointers, self.history)
            self.assertEqual(checked[-1], move)
            self.assertEqual(sum(r['bytes'] for r in checked if r.get('historical_assembly')), 18)
            self.assertEqual([r['historical_helper'] for r in checked[:-1]],
                             ['ipx_socket', 'ipx_detect', 'ipx_socket', 'ipx_socket',
                              'forward_data_selector', 'ipx_socket', 'ipx_socket', 'ipx_socket'])
            for change in (dict(bytes=6), dict(object='ipxsock.obj'), dict(alternatives=[])):
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'MULTI helper'):
                    helpers.tag([dict(rows[4], **change)], image, self.pointers, self.history)
        image[0x66cb9] = 0x7a
        with patch.object(helpers, 'MULTI_SHA', digest(image[-helpers.SIZE:])), \
                self.assertRaisesRegex(ValueError, 'MULTI helper'):
            helpers.tag(rows, image, self.pointers, self.history)

    def test_linked_bytes_and_intersecting_pointers(self):
        for addr in (self.video-4, self.video-3, self.video+49, self.network-3, self.network+helpers.SIZE-1):
            with self.subTest(site=addr), self.assertRaises(ValueError):
                helpers.linked_ranges(self.image, {**self.pointers, addr: 0x10000}, self.history)
        for addr in (self.video-1, self.video, self.network+1):
            modified = bytearray(self.image)
            modified[addr+helpers.RAW_BIAS] ^= 1
            with self.assertRaises(ValueError):
                helpers.linked_ranges(modified, self.pointers, self.history)
        self.history['members'][0]['member_sha256'] = helpers.donors.TEKWAR['MULTI.OBJ']
        with self.assertRaisesRegex(ValueError, 'MULTI'):
            helpers.linked_ranges(self.image, self.pointers, self.history)

    def test_same_vga_code_does_not_imply_the_same_alignment(self):
        from test_match_objects import record

        def member(attributes, code=bytes(50)):
            return (record(0x96, b'\x05_TEXT\x04CODE') +
                    record(0x99, bytes([attributes]) + len(code).to_bytes(4, 'little') + b'\x01\x02\x00') +
                    record(0xa1, b'\x01' + bytes(4) + code))

        word, byte = member(0x49), member(0x29)
        helpers.verify_video_alignment(word, byte)
        for donor, local in ((byte, byte), (word, word), (member(0x69), byte), (word, member(0x28))):
            with self.subTest(), self.assertRaisesRegex(ValueError, 'alignment'):
                helpers.verify_video_alignment(donor, local)
        with self.assertRaisesRegex(ValueError, 'layout'):
            helpers.verify_video_alignment(word, member(0x29, bytes(51)))
        with self.assertRaisesRegex(ValueError, 'replacement'):
            helpers.verify_video_alignment(word, member(0x29, bytes(49) + b'!'))

    def test_tekwar_is_an_independent_width_control(self):
        labels = ((1, 0, 'asmwaitvrt_'), (1, 23, 'asmsetpalette_'))
        left = bytes(36) + bytes.fromhex('66 b9 00 01') + bytes(10)
        right = bytes(36) + bytes.fromhex('b9 00 01 00 00') + bytes(10)

        def parsed(data):
            names = labels if data is left else labels + ((1, 51, 'asmoverscan_'),)
            return [None, dict(data=data)], names, (), (), ()

        with patch('verify_c_leaf.parsed_leaf_object', side_effect=parsed), patch.object(
                helpers, 'VIDEO_SHA', digest(left)):
            helpers.verify_video(left, right)
            for control in (left, right[:-1]+b'!', right[:36]+bytes(5)+right[41:]):
                with self.assertRaisesRegex(ValueError, 'ECX'):
                    helpers.verify_video(left, control)
