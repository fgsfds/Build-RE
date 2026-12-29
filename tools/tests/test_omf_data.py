"""Use the pinned members to exercise data-only placement and ownership."""
from copy import deepcopy
import json
from pathlib import Path
from struct import unpack
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_restoration as cr
from link_omf import INPUTS, link_section


class DataMemberTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        cls.units = {u['name']: u for u in cr.registrations()}

    def member(self, name='globals', target='retail-1.0'):
        p = self.units[name]['targets'][target]
        r, data = cr.omf_original(p, self.manifest, target)
        path = INPUTS / 'omf' / self.manifest['inputs'][r['sha256']]['file']
        return r, data, path.read_bytes(), self.versions[target]['objects']

    def test_port_state_and_tables_have_no_instructions_or_operands(self):
        for target in self.versions:
            values = {}
            for name in ('globals', 'divisor', 'voltab', 'gf1scale'):
                r, data, blob, objects = self.member(name, target)
                payload, records = data.bind(blob, r, objects)
                self.assertEqual(records, ())
                self.assertEqual(link_section(r, data.module, objects), (payload, {}))
                self.assertNotIn('instruction_ranges', self.units[name]['targets'][target])
                values[name] = payload
            self.assertEqual(sum(map(len, values.values())), 716)
            self.assertEqual(unpack('<19H', values['divisor']), tuple(617400 // i for i in range(14, 33)))
            self.assertEqual(values['globals'][-8:], bytes([0, 1, 0, 2, 0, 3, 4, 5]))
            self.assertEqual(values['voltab'], bytes(sorted(values['voltab'])))
            scale = unpack('<128i', values['gf1scale'])
            self.assertEqual((scale[69], scale[127]), (440000, 0))
            self.assertTrue(all(abs(value - 440000 * 2 ** ((i - 69) / 12)) < 2
                                for i, value in enumerate(scale[:127])))

    def test_byte_visibility_bss_and_group_changes_fail(self):
        r, data, blob, objects = self.member()
        for kind in ('byte', 'public', 'bss', 'group', 'fixup'):
            module, publics, layout = deepcopy((data.module, data.publics, data.layout))
            if kind == 'byte':
                module[0][4]['data'][0] ^= 1
            elif kind == 'public':
                publics.pop()
            elif kind == 'bss':
                module[0][5]['data'].append(0)
            elif kind == 'group':
                layout.pop()
            else:
                module[3].append(None)
            with self.subTest(kind=kind), patch('omf_data.inspect_module', return_value=(module, publics, layout)):
                with self.assertRaisesRegex(ValueError, 'complete original'):
                    data.bind(blob, r, objects)

    def test_inconsistent_import_and_missing_base_fail(self):
        p = self.units['globals']['targets']['update']
        names = self.member()[1].publics
        for erase in (False, True):
            manifest = deepcopy(self.manifest)
            for row in manifest['targets']['update']:
                bindings = row['bindings']
                if erase:
                    for _, _, name in names:
                        bindings.pop(name, None)
                elif '_gf1_flags' in bindings:
                    bindings['_gf1_flags'][1] += 1
                    break
            with self.subTest(erase=erase), self.assertRaisesRegex(ValueError, 'Inconsistent|Unproven'):
                cr.omf_original(p, manifest, 'update')

    def test_wrong_address_and_bss_in_initialized_pages_fail(self):
        r, data, blob, objects = self.member()
        with self.assertRaisesRegex(ValueError, 'initialized placement'):
            data.bind(blob, dict(r, address=r['address'] + 1), objects)
        wrong = deepcopy(objects)
        wrong[2][4] = wrong[2][0] // 4096
        with self.assertRaisesRegex(ValueError, 'zero storage'):
            data.bind(blob, r, wrong)
