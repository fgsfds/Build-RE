"""Verify the original standable block and the boundaries of its C replacement."""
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


class StandableTests(unittest.TestCase):
    def test_split_and_loader_records(self):
        # Digests of the pre-split NASM span and its ordered loader records.
        hashes = {
            'retail-1.0': (
                '84dc536a146417b0d9d8ba5d9c21ece5b5e56367f1524ce4cbb4c3fcd120beb7',
                'ddc8559c79fbfd97d07e748c006551759c47311486736da576023b4baa9af415'),
            'update': (
                'b61e10a0ba7995403994011bc299a4ef965536a711395d6cec4428ceeef4a717',
                '04817de1ca08ef6f1aa410aed94e54d2f401d64282f67cd42cc5b34402981da8'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        versions = json.loads((INPUTS / 'versions.json').read_bytes())
        source = 'game_actor_dispatch'
        for target, (digest, sites_digest) in hashes.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                joined, = [s for s in layout[target] if s['source'] == 'game_actor_helpers']
                row, = [u for u in registrations() if u['source'] == 'game/actors'
                        and target in u['targets']]
                start = joined['address'] + 6768
                bindings = dict(joined['bindings'], START_ADDRESS=hex(start))
                del bindings['PART']
                full = build_epb.assemble(nasm, scratch, source, bindings)
                self.assertEqual(sha256(full).hexdigest(), digest)
                sites = [[pos - 6768, *rec] for pos, *rec in joined['relocations']
                         if 6768 <= pos < 16080]
                self.assertEqual(len(sites), 233)
                self.assertEqual(sum(p < 875 for p, *_ in sites), 20)
                self.assertTrue(all(p < 875 or 880 <= p < 9309 for p, *_ in sites))
                original = json.dumps([start, 9312, sites], separators=(',', ':')).encode('ascii')
                self.assertEqual(sha256(original).hexdigest(), sites_digest)

                # Assemble the previous three placements as independent controls.
                parts = [dict(bindings, PART=part, START_ADDRESS=hex(start + offset))
                         for part, offset in (('5', 875), ('2', 880), ('3', 9309))]
                chunks = [build_epb.assemble(nasm, scratch, source, part) for part in parts]
                self.assertEqual([len(b) for b in chunks], [5, 8429, 3])
                actor_code = build_epb.assemble(nasm, scratch, joined['source'], joined['bindings'])
                self.assertEqual(actor_code[6768:16080], full)
                self.assertEqual(b''.join(chunks), full[875:])
                totals = [assemble_audit(nasm, scratch, source, part) for part in parts]
                self.assertEqual(totals, [{'data_or_padding': 5},
                                          {'assembly': 8428, 'data_or_padding': 1},
                                          {'data_or_padding': 3}])
                place = row['targets'][target]
                self.assertEqual((place['source'], place['address']), (joined['source'], joined['address']))
                stand_ranges = place['instruction_ranges'][18:20]
                self.assertEqual(stand_ranges, [[7648, 7919], [15568, 509]])
                base = versions[target]['objects'][0][1]
                for name, offset in (('movestandables_', 0), ('bounce_', 7920)):
                    self.assertEqual(place['bindings'][name], [1, start + 880 - base + offset])

                # Check the Build helpers against the independent NASM baseline.
                ranges = place['inline_assembly']['ranges']
                self.assertEqual(len(ranges), 12)
                for span in ranges:
                    pos = span['offset'] - 7648
                    data = bytes.fromhex(span['bytes'])
                    self.assertEqual(chunks[1][pos:pos + len(data)], data)
                kept = retained_counts(place, {'authored_inline_assembly': 88})
                self.assertEqual(kept, {
                    'src/game/actabs.h:klabs': 18,
                    'src/game/actmath.h:mulscale10': 12,
                    'src/game/actmath.h:mulscale14': 12,
                    'src/game/actmul.h:mulscale16': 18,
                    'src/game/actmath.h:divscale17': 10,
                    'src/game/actmath.h:dmulscale8': 18,
                })
                self.assertEqual(instruction_count({'instruction_ranges': stand_ranges}, 16077) - sum(kept.values()),
                                 8340)


if __name__ == '__main__':
    unittest.main()
