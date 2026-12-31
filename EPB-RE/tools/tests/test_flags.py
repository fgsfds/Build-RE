"""Check both flag display spans, their game loop calls and their data views."""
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


class FlagTests(unittest.TestCase):
    def test_display_entries_and_original_records(self):
        # Full original spans and ordered [address, size, loader records].
        cases = {
            'retail-1.0': (
                1006, 2, 57,
                '98ef28feee02925023dca7d4fe647c2d296af0742d1344770198fed5da46b96a',
                'beba2d3f1e98f02c506a613b343655ac7e3a3f39c64631f6b67bf9e2546e526e'),
            'update': (
                1160, 8, 74,
                '27e011ccc2471f8a78e8a95ca97ec600739bebabfcf0093ae4a333d056ec5d3c',
                'aa5d73b17d575951e78371fdbfaafb687579a1c27501cafffe83664ee10223b2'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (size, padding, count, block_hash, sites_hash) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)

                def placement(source):
                    row, = [r for r in units if r['source'] == source and target in r['targets']]
                    return row['targets'][target]

                def entry(place, index=0):
                    offset = place['instruction_ranges'][index][0] if index else 0
                    return [1, place['address'] + offset - 0x10000]

                place = placement('game/flags')
                source = place['source']
                start = place['address']
                bindings = place['bindings']
                body, tail = [s for s in layout[target] if s['source'] == source]
                self.assertEqual((body['address'], body['size']), (start, size))
                self.assertEqual((tail['address'], tail['size'], tail['relocations']),
                                 (start + size, padding, []))
                self.assertEqual(bindings['show_teams_'], entry(place))
                self.assertEqual(place['instruction_ranges'], [[0, size]])
                self.assertEqual(instruction_count(place, size), size)
                self.assertEqual(assemble_audit(nasm, scratch, source, body['bindings']),
                                 {'assembly': size})
                self.assertEqual(assemble_audit(nasm, scratch, source, tail['bindings']),
                                 {'data_or_padding': padding})
                code = build_epb.assemble(nasm, scratch, source, body['bindings'])
                alignment = build_epb.assemble(nasm, scratch, source, tail['bindings'])
                original = dict(body['bindings'])
                del original['PART']
                self.assertEqual(build_epb.assemble(nasm, scratch, source, original), code + alignment)
                self.assertEqual(sha256(code + alignment).hexdigest(), block_hash)
                self.assertEqual(code[-1], 0xc3)
                records = body['relocations']
                self.assertEqual(len(records), count)
                serial = json.dumps([start, size + padding, records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                # The frame calls the display directly at the same offset
                # in each build. Its panel and roster helpers move with it.
                frame_place = placement('game/frame')
                frame, = [s for s in layout[target] if s['address'] == frame_place['address']]
                self.assertEqual(frame_place['bindings']['show_teams_'], entry(place))
                caller = build_epb.assemble(nasm, scratch, frame['source'], frame['bindings'])
                self.assertEqual(caller[0x24f], 0xe8)
                self.assertEqual(frame['address'] + 0x254 +
                                 struct.unpack_from('<i', caller, 0x250)[0], start)
                self.assertEqual(bindings['draw_scaled_tile_'], entry(placement('game/hudtiles'), 1))
                self.assertEqual(bindings['scan_sound_sprites_'], entry(placement('game/sndscan')))
                team = placement('game/teams')['bindings']
                fields = ['setup_teams_', '_home', '_away', '_home_x', '_home_y', '_away_x',
                          '_away_y', '_myconnectindex', '_ps', '_sprite', '_needs_teams',
                          '_game_mode', '_deleted']
                if target == 'retail-1.0':
                    self.assertEqual(bindings['gameexit_'], entry(placement('game/session'), 1))
                    trigger = placement('game/sprite_trigger')['bindings']
                    self.assertEqual(bindings['gameexit_'], trigger['trigger_handler_'])
                    self.assertEqual(bindings['_finish'], trigger['_trigger_message'])
                else:
                    fields.extend(('_team_icon', '_numplayers', 'deletesprite_'))
                    actors = placement('game/actors')['bindings']
                    self.assertEqual(bindings['match_message_'], actors['match_message_'])
                    self.assertEqual(bindings['tag_number_'], actors['tag_number_'])
                for key in fields:
                    self.assertEqual(bindings[key], team[key], key)
                self.assertEqual(bindings['_results'], placement('game/matchio')['bindings']['_results'])


if __name__ == '__main__':
    unittest.main()
