"""Check displayrest, both frame callers and its retained fixed-point instructions."""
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
from restoration_coverage import assemble_audit, retained_counts


class FrameTests(unittest.TestCase):
    def test_frame_boundaries_calls_and_loader_records(self):
        # Hash the entire original span including alignment, then its ordered LE records.
        cases = {
            'retail-1.0': (
                0x22400, 0x22e27,
                'f820bc9ff06fc43392c46fd992467448d16960eb477160ed7e11c6d37725fc58',
                '2193fdcb5c20e38775a4091a787eb9ca9c8dcf6b0e0e047b792e6f0317974ac6'),
            'update': (
                0x22747, 0x23167,
                '90b4240f2e2fedeb1447fb3f0564a513727a4927306df743602a0138b9d3c81a',
                '64d29550c90c3bb159a6c4e8a746e5322c40cd4dfefa9c0cce1c5e6ad15ad347'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (action_call, menu_call, block_hash, sites_hash) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)

                def placement(name):
                    row, = [r for r in units if r['source'] == 'game/' + name
                            and target in r['targets']]
                    return row['targets'][target]

                def assemble(part):
                    return build_epb.assemble(nasm, scratch, part['source'], part['bindings'])

                def destination(section, code, offset):
                    self.assertEqual(code[offset], 0xe8)
                    disp, = struct.unpack_from('<i', code, offset + 1)
                    return section['address'] + offset + 5 + disp

                place = placement('frame')
                source = place['source']
                start = place['address']
                symbols = place['bindings']
                body, tail = [s for s in layout[target] if s['source'] == source]
                self.assertEqual((body['address'], body['size']), (start, 2053))
                self.assertEqual((tail['address'], tail['size'], tail['relocations']),
                                 (start + 2053, 11, []))
                self.assertEqual(symbols['displayrest_'], [1, start - 0x10000])
                self.assertEqual(place['instruction_ranges'], [[0, 2053]])
                code = assemble(body)
                alignment = assemble(tail)
                original = dict(body['bindings'])
                del original['PART']
                self.assertEqual(build_epb.assemble(nasm, scratch, source, original), code + alignment)
                self.assertEqual(sha256(code + alignment).hexdigest(), block_hash)
                self.assertEqual(code[-1], 0xc3)
                records = body['relocations']
                self.assertEqual(len(records), 117)
                serial = json.dumps([start, 2064, records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(assemble_audit(nasm, scratch, source, body['bindings']),
                                 {'assembly': 2053})
                self.assertEqual(assemble_audit(nasm, scratch, source, tail['bindings']),
                                 {'data_or_padding': 11})

                spans = place['inline_assembly']['ranges']
                self.assertEqual([span['offset'] for span in spans],
                                 [0x2fb, 0x31b, 0x34a, 0x372, 0x393, 0x3c2])
                for span in spans:
                    self.assertEqual(span['bytes'], 'f7ea0facd010')
                    at = span['offset']
                    self.assertEqual(code[at:at + 6], bytes.fromhex(span['bytes']))
                kept = retained_counts(place, {'authored_inline_assembly': 36})
                self.assertEqual(kept, {'src/game/actmul.h:mulscale16': 36})
                self.assertEqual(instruction_count(place, 2053) - sum(kept.values()), 2017)

                for name, address in [('game_command_actions', action_call),
                                      ('game_menu_flow', menu_call)]:
                    caller, = [s for s in layout[target] if s['source'] == name
                               and s['address'] <= address < s['address'] + s['size']]
                    offset = address - caller['address']
                    self.assertEqual(destination(caller, assemble(caller), offset), start)

                # Direct calls must still reach the corresponding registered entry.
                for at, name, unit, index in [
                        (0x127, 'gameexit', 'session', 1),
                        (0x237, 'cameratext', 'effects', 0),
                        (0x24f, 'show_teams', 'flags', 0),
                        (0x274, 'moveclouds', 'clouds', 0),
                        (0x2aa, 'dointerpolations', 'combat', 3),
                        (0x495, 'restoreinterpolations', 'combat', 4),
                        (0x4d8, 'mini_text', 'display', 6),
                        (0x506, 'mini_text', 'display', 6),
                        (0x53b, 'operatefta', 'quotes', 0)]:
                    callee = placement(unit)
                    entry = callee['address'] + callee['instruction_ranges'][index][0]
                    self.assertEqual(destination(body, code, at), entry, name)
                    self.assertEqual(symbols[name + '_'], [1, entry - 0x10000])
                for name in ('_myconnectindex', '_ps', '_screenpeek', '_multimode', '_screen_size'):
                    self.assertEqual(symbols[name], placement('quotes')['bindings'][name])
                self.assertEqual(symbols['_escape_pressed'],
                                 placement('display')['bindings']['_escape_pressed'])


if __name__ == '__main__':
    unittest.main()
