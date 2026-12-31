"""Check map initialization, buffer clears, calls and the two split release spans."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit


class PrelevelTests(unittest.TestCase):
    def test_prelevel(self):
        cases = {
            'retail-1.0': (
                0x51570, 0x52f69,
                '6557c49b463f9d2928394a7122f3ef6bfd7b78a7262fdc1dd92d31ff8274bc60',
                'b8cf10025f971902f9c79d3e9dac37f8abd9766ab4737d60224bd65a787f8460',
                'c4e9b642bcc455ba7672bb86ed2a264da1f054a716b3f31d64c4e2a0da57f484',
                '6bed1f302135e339dff88399e876ff4eb287aa7d0e1ff55611534013f45e05e9'),
            'update': (
                0x4e920, 0x5030e,
                '9ef2a5f4c269d0bbaf324bf127011a7a651c65bb6871c1f29219d922ccf0432d',
                '927fadc119aee431f877135593b32d6b79b0e370d52316925b7d635543ca3fec',
                'b98a1a6eac30331d600ec0736a8b4aacd62639bed27b42f7392f745fb6bb879a',
                'cc9291b32af2b8eead26d1ad1e1a12b2121d5517ffe82c067d42c7e1bc993cf5'),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            base, caller, code_hash, sites_hash, full_hash, full_sites_hash = case
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)

                def place(name):
                    row, = [r for r in units if r['source'] == 'game/' + name
                            and target in r['targets']]
                    return row['targets'][target]

                def assemble(part):
                    return build_epb.assemble(nasm, scratch, part['source'], part['bindings'])

                def check_span(code, sites, digest, ordered):
                    self.assertEqual(sha256(code).hexdigest(), digest)
                    serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                    self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), ordered)

                def check_call(code, at, dest):
                    self.assertEqual(code[at], 0xe8)
                    self.assertEqual(base + at + 5 + struct.unpack_from('<i', code, at + 1)[0], dest)

                pre = place('prelevel')
                symbols = pre['bindings']
                self.assertEqual(pre['address'], base)
                self.assertEqual(symbols['prelevel_'], [1, base - 0x10000])
                body, = [r for r in layout[target] if r['address'] == base]
                combined = assemble(body)
                code = combined[:2485]
                records = [r for r in body['relocations'] if r[0] < 2485]
                self.assertEqual((len(code), len(records), code[-1]), (2485, 126, 0xc3))
                check_span(code, records, code_hash, sites_hash)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': 5106, 'data_or_padding': 54})
                for symbol, positions in [
                        ('resetprestat_', (0xf1,)), ('setupbackdrop_', (0x1fb,)),
                        ('tloadtile_', (0x1d5, 0x7fb, 0x8c9)), ('deletesprite_', (0x3fc,)),
                        ('spawn_', (0x445, 0x480)), ('gameexit_', (0x34c, 0x612, 0x6c6, 0x73c))]:
                    for pos in positions:
                        check_call(code, pos, symbols[symbol][1] + 0x10000)

                # Watcom inlines all three Build clearbufbyte bodies. The
                # compiler supplies the size, destination and zero pattern.
                ranges = pre['inline_assembly']['ranges'][:3]
                self.assertEqual([s['offset'] for s in ranges], [26, 99, 172])
                sizes = (128, 1024, 512)
                fields = ('_show2dsector', '_show2dwall', '_show2dsprite')
                for span, size, field in zip(ranges, sizes, fields, strict=True):
                    pos = span['offset']
                    self.assertEqual(code[pos:pos + 61].hex(), span['bytes'])
                    self.assertEqual(code[pos - 12], 0xb9)
                    self.assertEqual(struct.unpack_from('<I', code, pos - 11)[0], size)
                    self.assertIn([pos - 6, 7, 16, 3, symbols[field][1]], records)
                self.assertEqual(pre['instruction_ranges'][0], [0, 2485])
                self.assertEqual(len(code) - sum(len(bytes.fromhex(s['bytes'])) for s in ranges),
                                 2302)

                for name, names in [
                        ('premap', ('_ps', 'resetprestat_', 'setupbackdrop_', '_numanimwalls')),
                        ('actors', ('_sprite', '_hittype', '_headspritestat', '_nextspritestat',
                                    '_cyclers', '_numcyclers', 'deletesprite_', 'spawn_')),
                        ('overhead', ('_wall', '_sector', '_numsectors', '_show2dsector')),
                        ('animplay', ('_waloff',)), ('clouds', ('_clouds', '_numclouds')),
                        ('frame', ('gameexit_',))]:
                    for symbol in names:
                        self.assertEqual(symbols[symbol], place(name)['bindings'][symbol])

                strings = build_epb.assemble(nasm, scratch, 'game_strings',
                                             {'UPDATE': int(target == 'update')})
                for key, message in [('cyclers', b'cycling sectors'), ('switches', b'switches'),
                                     ('mirrors', b'mirrors'), ('walls', b"'anim' walls")]:
                    offset = symbols['_too_many_' + key][1]
                    self.assertTrue(strings.startswith(b'\nToo many ' + message, offset))

                # Rejoin the previous section. The level entry caller is in its tail.
                pieces = sorted((r for r in layout[target] if r['source'] in (body['source'], 'game_sector')
                                 and base <= r['address'] < base + 8260), key=lambda r: r['address'])
                sites = [[r['address'] - base + k, *rest]
                         for r in pieces for k, *rest in r['relocations']
                         if r['address'] - base + k < 8260]
                self.assertEqual(pieces[-1]['address'], base + 7344)
                joined = b''.join(map(assemble, pieces[:-1])) + assemble(pieces[-1])[:916]
                self.assertEqual(len(joined), 8260)
                check_span(joined, sites, full_hash, full_sites_hash)
                check_call(joined, caller - base, base)


if __name__ == '__main__':
    unittest.main()
