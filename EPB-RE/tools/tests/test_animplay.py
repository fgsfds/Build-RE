"""Pin the EPB animation entries, driver calls and neighboring player tables."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import instruction_count, registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit


class AnimationDriverTests(unittest.TestCase):
    def test_animation_driver_and_player_tables(self):
        cases = {
            'retail-1.0': (
                0x47610, 0x25073, 0x52014, (0x4832f, 0x48f9d, 0x490fc, 0x493de, 0x4952e),
                '872735e031a40a8780e1efef062d0698a4fa26b8411b32b531f21d7e36f874ee',
                '95cd9d58d85b3b42f23bba7df1e330c15bd12ecfe71e89e9076821e072d04eaf'),
            'update': (
                0x44b40, 0x253b3, 0x4f3c4, (0x4567f, 0x4642d, 0x4658c, 0x4686e, 0x469be),
                '78b162cec8d33b1a6184341817c6db4d87e9de44051e311e368801a6df02539a',
                '0a2caa97134f6831939d0665fed89a6c5fd1bcb4abdf50185f1dcff3f1c7a410'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (base, menu, final, reads, code_hash, sites_hash) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                parts = layout[target]
                cache = {}

                def placement(name):
                    row, = [r for r in units if r['name'] == name]
                    return row['targets'][target]

                def destination(addr):
                    part, = [p for p in parts if p['address'] <= addr < p['address'] + p['size']]
                    start = part['address']
                    if start not in cache:
                        cache[start] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    image = cache[start]
                    offset = addr - start
                    self.assertEqual(image[offset], 0xe8)
                    disp, = struct.unpack_from('<i', image, offset + 1)
                    return addr + 5 + disp

                place = placement('animplay')
                self.assertEqual(place['address'], base)
                symbols = place['bindings']
                entries = ('endanimsounds_', 'logoanimsounds_', 'intro4animsounds_',
                           'first4animsounds_', 'intro42animsounds_', 'endanimvol41_',
                           'endanimvol42_', 'endanimvol43_', 'playanm_')
                offsets = (0, 352, 400, 464, 544, 560, 608, 672, 736)
                sizes = (344, 33, 55, 65, 15, 33, 59, 58, 761)
                for name, offset in zip(entries, offsets):
                    self.assertEqual(symbols[name], [1, base - 0x10000 + offset])
                self.assertEqual(place['instruction_ranges'], [list(r) for r in zip(offsets, sizes)])
                self.assertEqual(instruction_count(place, 1497), 1423)
                self.assertNotIn('inline_assembly', place)

                body, = [p for p in parts if p['address'] == base]
                source = body['source']
                code = build_epb.assemble(nasm, scratch, source, body['bindings'])
                self.assertEqual(len(code), 1497)
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                sites = body['relocations']
                self.assertEqual(len(sites), 30)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(assemble_audit(nasm, scratch, source, body['bindings']),
                                 {'assembly': 1423, 'data_or_padding': 74})

                for start, calls in [(menu, (0, 0x13b, 0x156, 0x171, 0x2b5, 0x33e, 0x38b)),
                                     (final, (0, 0x1b, 0x2a))]:
                    for delta in calls:
                        self.assertEqual(destination(start + delta), base + 736)
                at = (0x543, 0x554, 0x562, 0x570, 0x57e, 0x58c, 0x59a, 0x5a8)
                for delta, idx in zip(at, (5, 6, 7, 4, 2, 3, 1, 0)):
                    self.assertEqual(destination(base + delta), base + offsets[idx])
                # intro42animsounds shares the previous function's RET.
                self.assertEqual(code[0x223:0x225], b'\x75\xbe')
                self.assertEqual(code[0x1e3], 0xc3)

                for name, keys in [
                    ('animlib', ('_anim', 'anim_load_', 'anim_num_frames_', 'anim_get_palette_',
                                 'anim_draw_frame_', 'anim_free_')),
                    ('frame', ('_xdim', '_ydim', '_volume_number', '_totalclock', '_ototalclock',
                               'rotatesprite_', 'FX_StopAllSounds_')),
                    ('quotes', ('KB_FlushKeyboardQueue_', 'KB_KeyWaiting_', 'getpackets_', 'nextpage_')),
                    ('overhead', ('_tilesizx', '_tilesizy')),
                ]:
                    other = placement(name)['bindings']
                    for key in keys:
                        self.assertEqual(symbols[key], other[key], key)

                # Both player modules index these five short arrays in the code object.
                tables, = [p for p in parts if p['address'] == base + 1497]
                self.assertEqual(assemble_audit(nasm, scratch, tables['source'], tables['bindings']),
                                 {'data_or_padding': 151})
                references = [(part['address'] + site, value + 0x10000 - base)
                              for part in parts
                              for site, _, _, obj, value in part.get('relocations', [])
                              if obj == 1 and base + 1497 <= value + 0x10000 < base + 1648]
                self.assertEqual(references, list(zip(reads, (1504, 1512, 1536, 1558, 1600))))


if __name__ == '__main__':
    unittest.main()
