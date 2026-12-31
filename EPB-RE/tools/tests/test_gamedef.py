"""Pin the five GAMEDEF.C helpers, incoming calls and parser split."""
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
from restoration_coverage import assemble_audit, retained_counts


class GameDefTests(unittest.TestCase):
    def test_helpers(self):
        entries = ('getincangle_', 'ispecial_', 'isaltok_', 'getglobalz_', 'makeitfall_')
        ranges = [[0, 76], [80, 40], [128, 54], [192, 511], [704, 455]]
        calls = {
            'getzrange_': (0x15c, 0x38c),
            'badguy_': (0x195, 0x1ec),
            'ssp_': (0x1d1, 0x224),
            'floorspace_': (0x2d9,),
            'ceilingspace_': (0x2ee,),
        }
        # The caller lists follow the order of the five entry points.
        cases = {
            'retail-1.0': (
                '2381549d11206dddf0a1b799c149f3120aa3b4889a3a2e8ed7a0f96ea0cee899',
                '3ae24a57acc76b43203241019fbbb25c5a8ba9cd275ce2b679e6511341b1325a',
                (
                    0x1e1b5, 0x29b67, 0x2e3e2, 0x2e4b6, 0x2eb99, 0x2ed34, 0x2ef34, 0x2f29f,
                    0x2fc5c, 0x32948, 0x33de8, 0x33e70, 0x3625e, 0x3a1d9, 0x3a391, 0x3a460,
                    0x3a54d, 0x3db96, 0x3e8e5, 0x4d7f7,
                ),
                (0x3798a,),
                (
                    0x379dc, 0x379f8, 0x37a61, 0x37aa6, 0x37c61, 0x37ca2, 0x386c4, 0x38703,
                    0x3876d, 0x387ab, 0x387fd, 0x38837,
                ),
                (0x1be05, 0x2a5c8, 0x2c6ce, 0x2e76c, 0x2e919, 0x2efae, 0x2f90f, 0x31e1e,),
                (
                    0x16eb4, 0x1a53b, 0x1bc9f, 0x1c0c3, 0x1d655, 0x29c1b, 0x2acb5, 0x2bc40,
                    0x2bf0f, 0x2c2f3, 0x2dfbf, 0x2e0eb, 0x2f13d, 0x2f8eb, 0x2f926, 0x2fbaf,
                    0x2fd76, 0x2ff06, 0x3185d, 0x31bba, 0x356e6, 0x35bc2,
                ),
            ),
            'update': (
                'f9d8810070f116dffc3cfd18b3a6ca9195216f2ccbf56ee1509284090079ae48',
                'f2ee451cb6aacec2b2fff03faebd7a5ccea1f64e292cea4d10bf8162eeb7c162',
                (
                    0x1e525, 0x29f37, 0x2feb8, 0x31358, 0x313e0, 0x337ce, 0x37785, 0x3781d,
                    0x3ae62, 0x3ba90, 0x4a9bc,
                ),
                (0x34efa,),
                (
                    0x34f4c, 0x34f68, 0x34fd1, 0x35016, 0x351d1, 0x35212, 0x35c34, 0x35c73,
                    0x35cdd, 0x35d1b, 0x35d6d, 0x35da7,
                ),
                (0x17103, 0x1c165, 0x2a998, 0x2caae, 0x2f38e,),
                (
                    0x170fc, 0x1a89b, 0x1bfff, 0x1c423, 0x1d9b5, 0x29feb, 0x2b085, 0x2c010,
                    0x2c2df, 0x2c6c3, 0x2edcd, 0x2f12a, 0x32c56, 0x33132,
                ),
            ),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        unit, = [u for u in units if u['name'] == 'gamedef']
        self.assertEqual(unit['source'], 'game/gamedef')
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                base = 0x34a20 if update else 0x374b0
                origin = base - 0x10000
                code_hash, sites_hash, *callers = cases[target]
                cache = {}

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                def check_call(pc, dest):
                    part, = [r for r in parts if r['address'] <= pc < r['address'] + r['size']]
                    off = pc - part['address']
                    image = assemble(part)
                    self.assertEqual(image[off], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', image, off + 1)[0], dest)

                place = unit['targets'][target]
                symbols = place['bindings']
                source = 'game_sector_handlers'
                head, body, lead, tokens, end = sorted(
                    (r for r in parts if r['source'] == source), key=lambda r: r['address'])
                self.assertEqual((place['source'], place['address']), (source, base))
                self.assertEqual(place['instruction_ranges'], ranges)
                self.assertEqual(head['relocations'], [])
                self.assertEqual(assemble(head), bytes(10))
                for part, at, size, instructions in ((head, base - 10, 10, 0),
                                                     (body, base, 1159, 1136),
                                                     (lead, base + 1159, 9, 0),
                                                     (tokens, base + 1168, 1230, 1219),
                                                     (end, base + 2398, 2, 0)):
                    self.assertEqual((part['address'], part['size']), (at, size))
                    tally = assemble_audit(nasm, scratch, part['source'], part['bindings'])
                    self.assertEqual(tally['assembly'], instructions)
                    self.assertEqual(tally['data_or_padding'], size - instructions)

                code = assemble(body)
                sites = body['relocations']
                self.assertEqual((len(code), len(sites)), (1159, 28))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                tail = assemble(lead) + assemble(tokens) + assemble(end)
                remainder = dict(tokens['bindings'], START_ADDRESS=hex(base + 1159), PART=3)
                self.assertEqual(build_epb.assemble(nasm, scratch, source, remainder), tail)
                original = dict(body['bindings'], **tokens['bindings'])
                original.update(START_ADDRESS=hex(base - 10), PART=0)
                self.assertEqual(build_epb.assemble(nasm, scratch, source, original),
                                 assemble(head) + code + tail)
                self.assertEqual(code[76:80].hex(), '8d442000')
                self.assertEqual(code[120:128].hex(), '8d80000000008bd2')
                self.assertEqual(code[182:192].hex(), '8d80000000008d542200')
                self.assertEqual(code[703], 0x90)
                self.assertEqual(tail[:9].hex(), '8d80000000008d5200')

                self.assertEqual(sum(map(len, callers)), 43 if update else 63)
                for name, (off, size), refs in zip(entries, ranges, callers, strict=True):
                    self.assertEqual(symbols[name], [1, origin + off])
                    self.assertEqual(code[off + size - 1], 0xc3)
                    for pc in refs:
                        check_call(pc, base + off)
                for name, positions in calls.items():
                    obj, offset = symbols[name]
                    self.assertEqual(obj, 1)
                    for pc in positions:
                        check_call(base + pc, offset + 0x10000)

                helper = 'src/game/actabs.h:klabs'
                self.assertEqual(retained_counts(place, {'authored_inline_assembly': 6}), {helper: 6})
                self.assertEqual(place['inline_assembly']['ranges'],
                                 [dict(offset=18, declaration=helper, bytes='85c07902f7d8')])
                self.assertEqual(code[18:24].hex(), '85c07902f7d8')
                for game in units:
                    if target not in game['targets'] or not game['source'].startswith('game/'):
                        continue
                    related = game['targets'][target]['bindings']
                    for key in related.keys() & symbols.keys():
                        self.assertEqual(symbols[key], related[key], (game['name'], key))
                    if game['name'] in ('ssret', 'ssupd'):
                        self.assertEqual(related['sprite_action_a_'], symbols['makeitfall_'])
                        if update:
                            self.assertEqual(related['sprite_action_b_'], symbols['getglobalz_'])


if __name__ == '__main__':
    unittest.main()
