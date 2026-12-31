"""Pin the team setup scopes, original callers and roster field addresses."""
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


class TeamTests(unittest.TestCase):
    def test_original_sections_and_bindings(self):
        # Full pre-split NASM block, then its address, size and ordered LE sites.
        cases = {
            'retail-1.0': (
                [[0, 30], [32, 29], [64, 1152]], 0x46, 16, 75,
                '9fc8b5868b961de06bf0b7d95c955d35c71dfca60442d9444b59711e6b47067e',
                '36cb7bbb6d1b76f4e1d94824000c902843a0e25c25dbdb59be59216d23cdabf2'),
            'update': (
                [[0, 37], [48, 39], [96, 1605]], 0x8c, 44, 119,
                '5f6a7cbfdaf9a2a87a67bd93ef9024bd2d7a62c76f642bcdbf95f8983d061c20',
                '09e61e44927b9692ec444c06b7919ad4347d451e78560e594df470fc7c8fa0ba'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (ranges, caller, stride, count, digest, le_digest) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                rows = [u for u in units if target in u['targets']]

                def placement(source):
                    entry, = [u['targets'][target] for u in rows if u['source'] == source]
                    return entry

                team = placement('game/teams')
                bindings = team['bindings']
                start = team['address']
                source = team['source']
                parts = [s for s in layout[target] if s['source'] == source]
                code = parts[0]
                self.assertEqual(len(parts), 1 if stride == 16 else 2)
                self.assertEqual(code['address'], start)
                self.assertEqual(team['instruction_ranges'], ranges)
                self.assertEqual(code['size'], sum(ranges[-1]))
                self.assertEqual(len(code['relocations']), count)
                measured = instruction_count(team, code['size'])
                self.assertEqual(assemble_audit(nasm, scratch, source, code['bindings']),
                                 {'assembly': measured, 'data_or_padding': code['size'] - measured})
                if stride == 44:
                    gap = parts[1]
                    self.assertEqual((gap['address'], gap['size'], gap['relocations']),
                                     (start + 1701, 11, []))
                    self.assertEqual(assemble_audit(nasm, scratch, source, gap['bindings']),
                                     {'data_or_padding': 11})
                original = dict(code['bindings'])
                original.pop('PART', None)
                full = build_epb.assemble(nasm, scratch, source, original)
                self.assertEqual(sha256(full).hexdigest(), digest)
                self.assertEqual(b''.join(build_epb.assemble(nasm, scratch, source, p['bindings'])
                                          for p in parts), full)
                serial = json.dumps([start, len(full), code['relocations']], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), le_digest)

                def call(image, base, pos):
                    self.assertEqual(image[pos], 0xe8)
                    return base + pos + 5 + struct.unpack_from('<i', image, pos + 1)[0]

                for name, (offset, size) in zip(('next_player_', 'reset_teams_', 'setup_teams_'),
                                                ranges):
                    self.assertEqual(bindings[name], [1, start + offset - 0x10000])
                    self.assertEqual(full[offset + size - 1], 0xc3)
                self.assertEqual(call(full, start, ranges[2][0] + 6), start + ranges[1][0])
                flags = placement('game/flags')
                effect, = [s for s in layout[target] if s['source'] == flags['source']
                           and s['address'] == flags['address']]
                self.assertEqual(flags['bindings']['setup_teams_'], bindings['setup_teams_'])
                image = build_epb.assemble(nasm, scratch, effect['source'], effect['bindings'])
                self.assertEqual(call(image, effect['address'], caller), start + ranges[2][0])

                # Roster files use 71 bytes per entry in both games. The
                # active flag and owner are one and two dwords into a slot.
                files = placement('game/matchio')['bindings']
                actors = placement('game/actors')['bindings']
                self.assertEqual(bindings['next_player_'], actors['next_player_'])
                for field in ('_game_mode', '_home_roster', '_away_roster'):
                    self.assertEqual(bindings[field], files[field])
                self.assertEqual(bindings['_away_roster'][1] - bindings['_home_roster'][1], 8 * 71)
                self.assertEqual(bindings['_home'][1] - bindings['_away'][1], 8 * stride)
                for family, team in (('a', '_home'), ('b', '_away')):
                    key = '_sound_slots_' + family
                    lookup, = [u['targets'][target]['bindings'] for u in rows
                               if u['source'] == 'game/sound_owner'
                               and key in u['targets'][target]['bindings']]
                    self.assertEqual(lookup[key], [3, bindings[team][1] + 8])
                    self.assertEqual(actors['_slots_' + family], [3, bindings[team][1] + 4 - stride])
                    amount = '_sound_count_' + family
                    self.assertEqual(lookup[amount], bindings[amount])


if __name__ == '__main__':
    unittest.main()
