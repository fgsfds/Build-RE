"""Check the original GAME.C tail and EPB file routine boundaries."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import instruction_count, registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit, retained_counts


class EffectsTests(unittest.TestCase):
    def test_clock_and_joystick_callbacks(self):
        # Command setup installs GetTime and five calibration callbacks by
        # pointer. A scan of direct call targets misses all six entries.
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        row, = [u for u in registrations() if u['source'] == 'game/effects']
        prompts = ('CenterCenter', 'UpperLeft', 'LowerRight', 'CenterThrottle', 'CenterRudder')
        for target, top, clock in (('retail-1.0', 0x21fab, 0x21852), ('update', 0x22300, 0x21bc2)):
            with self.subTest(target=target):
                bindings = row['targets'][target]['bindings']
                records = {part['address'] + pos: site for part in layout[target]
                           for pos, *site in part.get('relocations', [])}
                self.assertEqual(records[clock], [7, 16, *bindings['GetTime_']])
                for index, name in enumerate(prompts):
                    self.assertEqual(records[top - 5 * index], [7, 16, *bindings[name + '_']])

    def test_original_spans_and_loader_records(self):
        # Pre-split NASM spans and their ordered LE records.
        hashes = {
            'retail-1.0': (
                ('45bfb7bafbf2b8eb962529b98372198320ccf21066d70e3af2cc97df316ddb78',
                 '0fcb772e1931c9767879931d6800074e8633ea68db5759e98f300ecd99dffb7d'),
                ('0e26f176a0e9b211015181a99ae41601539c6af20d4dd8beb20555de9dd7b218',
                 'f779055a6f645bb2bc53fffc5b6cb52d4e857fb679c4d0b8340f27569be8fbc5')),
            'update': (
                ('cfacce82e932d40d9ded90dddf24f3fc906d128b98fb20b28804065c18585446',
                 '476a081603aee60e63ac005fcd4f63c9e338dbf6064e2e0d2c9b554eed30d50a'),
                ('0625746ef93602c5ba34d746147cb4acf9d77df34c7b0596bddb2215519fa4f3',
                 '7239791f4bdac83f5e3ec48b7489db9032ad8cb6c57b71a0ca488d135f244301')),
        }
        effects = ('cameratext vglass lotsofglass spriteglass ceilingglass lotsofcolourglass '
                   'SetupGameButtons GetTime CenterCenter UpperLeft LowerRight '
                   'CenterThrottle CenterRudder').split()
        files = ('save_results', 'read_game_data', 'read_menu_palettes')
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        versions = json.loads((INPUTS / 'versions.json').read_bytes())
        for target, (fx_hashes, io_hashes) in hashes.items():
            retail = target == 'retail-1.0'
            io = (975, 33, 33, 949) if retail else (1103, 17, 43, 1090)
            for source, unit, names, digests, sizes, original_part in (
                    ('game_menu_helpers', 'game/effects', effects, fx_hashes, (3214, 2, 83, 3156), 0),
                    ('game_sprite_state_setup', 'game/matchio', files, io_hashes, io, 1)):
                with self.subTest(target=target, source=source), TemporaryDirectory() as directory:
                    scratch = Path(directory)
                    size, rest, nsites, instructions = sizes
                    body, tail = [s for s in layout[target] if s['source'] == source]
                    self.assertEqual((body['size'], tail['size']), (size, rest))
                    self.assertEqual(tail['address'], body['address'] + size)
                    self.assertEqual(len(body['relocations']), nsites)
                    self.assertEqual(tail['relocations'], [])

                    whole = dict(body['bindings'], PART=str(original_part))
                    original = build_epb.assemble(nasm, scratch, source, whole)
                    self.assertEqual(sha256(original).hexdigest(), digests[0])
                    sites = [body['address'], size + rest, body['relocations']]
                    packed = json.dumps(sites, separators=(',', ':')).encode('ascii')
                    self.assertEqual(sha256(packed).hexdigest(), digests[1])
                    code = build_epb.assemble(nasm, scratch, source, body['bindings'])
                    padding = build_epb.assemble(nasm, scratch, source, tail['bindings'])
                    self.assertEqual((len(code), len(padding)), (size, rest))
                    self.assertEqual(code + padding, original)

                    counts = assemble_audit(nasm, scratch, source, body['bindings'])
                    self.assertEqual(counts, {'assembly': instructions,
                                              'data_or_padding': size - instructions})
                    self.assertEqual(assemble_audit(nasm, scratch, source, tail['bindings']),
                                     {'data_or_padding': rest})
                    row, = [u for u in registrations() if u['source'] == unit
                            and target in u['targets']]
                    place = row['targets'][target]
                    self.assertEqual((place['source'], place['address']), (source, body['address']))
                    base = versions[target]['objects'][0][1]
                    for name, (offset, _) in zip(names, place['instruction_ranges'], strict=True):
                        self.assertEqual(place['bindings'][name + '_'],
                                         [1, body['address'] - base + offset])
                    self.assertEqual(instruction_count(place, size), instructions)
                    if unit == 'game/effects':
                        for span in place['inline_assembly']['ranges']:
                            pos = span['offset']
                            data = bytes.fromhex(span['bytes'])
                            self.assertEqual(code[pos:pos + len(data)], data)
                        kept = retained_counts(place, {'authored_inline_assembly': 28})
                        self.assertEqual(kept, {'src/game/actsign.h:ksgn': 16,
                                                'src/game/actabs.h:klabs': 12})
                        self.assertEqual(instructions - sum(kept.values()), 3128)
                    else:
                        self.assertNotIn('inline_assembly', place)


if __name__ == '__main__':
    unittest.main()
