"""Select complete projectile code and its original ordered loader records."""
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


class WeaponTests(unittest.TestCase):
    def test_projectile_boundaries_and_exit(self):
        # The two hashes cover the original standalone NASM block with its
        # alignment, and [address, size, ordered relocations] before joining.
        versions = {
            'retail-1.0': (
                0x2c610, 1640, 8, 42,
                '3094112cdc31436008ffee62e63cc959900b9dc89623a460a143aa88fa45e86e',
                '4b9b76c3beafcc37772ff79806ee8e57fb34a16584b962d1b85dd5ec43733666'),
            'update': (
                0x2c9e0, 2038, 10, 56,
                '35f1b6bf7a56bc3a81ccae99fde2c715600949b5b0a7abc2c9d34cb282f5c545',
                'd7b3a4ad0ba1d2e225f3cabfdad967cb1cb2de8a58da167dd5ea844986e056e8'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (start, size, padding, count, digest, le_digest) in versions.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                row, = [u for u in units if u['source'] == 'game/actors' and target in u['targets']]
                place = row['targets'][target]
                code, = [s for s in layout[target] if s['source'] == 'game_actor_helpers']
                tail, = [s for s in layout[target] if s['source'] == 'game_world_sprite_updates']
                self.assertEqual(code['address'], start - 16080)
                self.assertEqual((place['address'], place['source']), (code['address'], code['source']))
                self.assertEqual((code['size'], tail['size']), (16080 + size, padding))
                self.assertEqual((tail['address'], tail['relocations']), (start + size, []))
                self.assertEqual(place['bindings']['moveweapons_'], [1, start - 0x10000])
                self.assertEqual(len(place['instruction_ranges']), 21)
                self.assertEqual(place['instruction_ranges'][-1], [16080, size])
                self.assertEqual(instruction_count(place, code['size']), 15964 + size)
                self.assertEqual(assemble_audit(nasm, scratch, code['source'], code['bindings']),
                                 {'assembly': 15964 + size, 'data_or_padding': 116})
                self.assertEqual(assemble_audit(nasm, scratch, tail['source'], tail['bindings']),
                                 {'data_or_padding': padding})

                original = dict(tail['bindings'], START_ADDRESS=hex(start))
                del original['PART']
                block = build_epb.assemble(nasm, scratch, tail['source'], original)
                self.assertEqual(sha256(block).hexdigest(), digest)
                sites = [[pos - 16080, *data] for pos, *data in code['relocations'] if pos >= 16080]
                self.assertEqual(len(code['relocations']), 483 + count)
                self.assertEqual(len(sites), count)
                self.assertTrue(all(0 <= pos <= size - 4 for pos, *_ in sites))
                serial = json.dumps([start, size + padding, sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), le_digest)
                joined = build_epb.assemble(nasm, scratch, code['source'], code['bindings'])
                gap = build_epb.assemble(nasm, scratch, tail['source'], tail['bindings'])
                self.assertEqual(joined[16080:] + gap, block)

                # Empty status list. Retail jumps into ms, the update has its
                # own return. Both unwind six saved registers and the frame.
                self.assertEqual(block[19:21], b'\x0f\x8c')
                offset = 16080 + 25 + struct.unpack_from('<i', block, 21)[0]
                frame = 16 if target == 'retail-1.0' else 20
                self.assertEqual(offset, 0x701 if frame == 16 else len(joined) - 10)
                self.assertEqual(joined[offset:offset + 10],
                                 bytes([0x83, 0xc4, frame]) + bytes.fromhex('5d 5f 5e 5a 59 5b c3'))

                # The slot lookup sees the owner just after the active
                # flag. Each indexed view includes its preceding record.
                stride = 16 if target == 'retail-1.0' else 44
                for family in ('a', 'b'):
                    lookup = 'find_sound_owner_' + family + '_'
                    helper, = [u['targets'][target]['bindings'] for u in units
                               if u['source'] == 'game/sound_owner' and target in u['targets']
                               and lookup in u['targets'][target]['bindings']]
                    self.assertEqual(place['bindings'][lookup], helper[lookup])
                    obj, address = place['bindings']['_slots_' + family]
                    self.assertEqual((obj, helper['_sound_slots_' + family]),
                                     (3, [3, address + stride + 4]))


if __name__ == '__main__':
    unittest.main()
