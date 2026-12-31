"""Check the original actor block, registered entry points and alignment."""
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


class ActorTests(unittest.TestCase):
    def test_original_block_and_instruction_ranges(self):
        # Hashes of the contiguous NASM blocks before the C conversion.
        hashes = {
            'retail-1.0': (
                '3ec98b6a0d9f0dbbeb38fea34c884dc2c373001ffc1a338b9d18a746831fa57a',
                'fadb14d48bb433f0e006e84329a46d125f706ccfca4445f5bcfbae5d20c31c2e',
                '4571de198d7a0e5b8c206e5bf8e0ae10c33930e26520650bb1e1252dd6793d09'),
            'update': (
                '916450468682a8babbfb44291257fbba3ab5f25cdf449baa60c00e4e580de958',
                'fa93fc84af72682b48f46817dcc22d2c31a3e820ea1f0b8e2f55231fd14dad03',
                'b9cf721896cce95440914ea8ebc768f9fe8c2fdd8afdb21053fb69b47d8534f7'),
        }
        names = ('ssp insertspriteq lotsofmoney lotsofmail lotsofpaper guts gutsdir '
                 'setsectinterpolate clearsectinterpolate ms movefta ifhitsectors '
                 'ifhitbyweapon movecyclers movedummyplayers moveplayers movefx movefallers').split()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        versions = json.loads((INPUTS / 'versions.json').read_bytes())
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        source, update = 'game_actor_helpers', 'game_actor_update'
        for target, expected in hashes.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                code, = [s for s in layout[target] if s['source'] == source]
                row, = [u for u in registrations() if u['source'] == 'game/actors'
                        and target in u['targets']]
                place = row['targets'][target]
                self.assertEqual((place['source'], place['address']), (source, code['address']))
                self.assertEqual(code['bindings']['PART'], '6')
                self.assertEqual(sum(p < 7648 for p, *_ in code['relocations']), 270)

                full = dict(code['bindings'])
                del full['PART']
                first = build_epb.assemble(nasm, scratch, source, full)
                full['START_ADDRESS'] = hex(code['address'] + len(first))
                second = build_epb.assemble(nasm, scratch, update, full)
                self.assertEqual(tuple(sha256(data).hexdigest() for data in (first, second)),
                                 expected[:2])
                # Check the old boundaries and ordered loader records separately
                # from the joined CODE. Only sites in the second block move.
                self.assertEqual((len(first), len(second)), (4592, 2176))
                sites = code['relocations']
                second_sites = [[pos - 4592, *args] for pos, *args in sites[168:250]]
                original = [[code['address'], 4592, sites[:168]],
                            [code['address'] + 4592, 2176, second_sites]]
                serial = json.dumps(original, separators=(',', ':')).encode('ascii')
                self.assertEqual(sha256(serial).hexdigest(), expected[2])
                # The first 875 bytes of the dispatch span share the
                # movefx return. Reassemble them separately with their
                # original alignment and absolute exit address.
                full['START_ADDRESS'] = hex(code['address'] + 6768)
                full['PART'] = '1'
                third = build_epb.assemble(nasm, scratch, 'game_actor_dispatch', full)
                self.assertEqual(len(third), 880)
                block = first + second + third
                prefix = dict(code['bindings'], PART='4')
                pad = dict(START_ADDRESS=hex(code['address'] + 7643), PART='5')
                previous = build_epb.assemble(nasm, scratch, source, prefix)
                gap = build_epb.assemble(nasm, scratch, 'game_actor_dispatch', pad)
                self.assertEqual((len(previous), len(gap)), (7643, 5))
                self.assertEqual(previous + gap, block)
                joined = build_epb.assemble(nasm, scratch, source, code['bindings'])
                self.assertEqual(joined[:7648], block)
                self.assertEqual(assemble_audit(nasm, scratch, source, prefix),
                                 {'assembly': 7536, 'data_or_padding': 107})
                self.assertEqual(assemble_audit(nasm, scratch, 'game_actor_dispatch', pad),
                                 {'data_or_padding': 5})
                ranges = place['instruction_ranges'][:len(names)]
                self.assertEqual(instruction_count({'instruction_ranges': ranges}, 7643), 7536)
                base = versions[target]['objects'][0][1]
                for name, (offset, length) in zip(names, ranges, strict=True):
                    self.assertEqual(place['bindings'][name + '_'],
                                     [1, code['address'] - base + offset])
                    if name == 'moveplayers':
                        # The empty-list branch goes back into movedummyplayers.
                        op, disp = struct.unpack_from('<Bb', block, offset + 19)
                        self.assertEqual((op, offset + 21 + disp), (0x7c, 0x11db))
                        op, disp = struct.unpack_from('<Bi', block, offset + length - 5)
                        self.assertEqual((op, length + disp), (0xe9, 16))
                    elif name == 'movefallers':
                        self.assertEqual((offset, length), (6768, 875))
                        op, disp = struct.unpack_from('<Bb', block, offset + 26)
                        self.assertEqual((op, offset + 28 + disp), (0x7c, 0x1a57))
                        op, disp = struct.unpack_from('<Bi', block, offset + length - 5)
                        self.assertEqual((op, length + disp), (0xe9, 15))
                    else:
                        self.assertEqual(block[offset + length - 1], 0xc3)


if __name__ == '__main__':
    unittest.main()
