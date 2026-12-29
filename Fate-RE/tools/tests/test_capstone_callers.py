"""Keep the Build caller proof specific to complete, measured inline sites."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import capstone_callers as callers


def row(raw, size, obj, kind='inline assembly'):
    return dict(raw_offset=hex(raw), bytes=size, object=obj+'.obj', region='CODE', implementation=kind)


class Ownership(unittest.TestCase):
    def setUp(self):
        self.image = bytearray(0x90000)
        sites = set()
        for name, objects in callers.SITES.items():
            code, marker = callers.BODIES[name]
            self.assertEqual(len(code), len(marker))
            self.assertNotEqual(code, marker)
            for offsets in objects.values():
                for raw in offsets:
                    entered = set(range(raw, raw+len(code)))
                    self.assertFalse(entered & sites)
                    sites.update(entered)
                    self.image[raw:raw+len(code)] = code

    def test_only_the_division_is_inline(self):
        prefix = row(0x66352, 8, 'cacheunt', 'compiler instructions')
        div = row(0x6635a, 2, 'cacheunt')
        padding = row(0x6635a, 2, 'cacheunt', 'assembly table or alignment')
        before, after, untouched = callers.partition([prefix.copy(), div, padding.copy()], self.image, {})
        self.assertEqual((before, untouched), (prefix, padding))
        self.assertEqual((after['historical_helper'], after['bytes']), ('divscale4', 2))
        for pos in (0x66352, 0x6635b):
            broken = self.image.copy()
            broken[pos] ^= 1
            with self.assertRaises(ValueError):
                list(callers.partition([div], broken, {}))
        for pos in (0x66352-3, 0x66359, 0x6635b):
            with self.assertRaises(ValueError):
                list(callers.partition([div], self.image, {pos-callers.RAW_BIAS: 1}))

    def test_page_clears_require_the_grouped_switch_owner(self):
        for raw in (0x82700, 0x82714, 0x827e3, 0x8280d, 0x82836):
            placed, = callers.partition([row(raw, 2, 'vpclear')], self.image, {})
            self.assertEqual(placed['historical_helper'], 'clearbuf')
            with self.assertRaises(ValueError):
                list(callers.partition([row(raw, 2, 'pagefill')], self.image, {}))

    def test_wall_clears_follow_the_placed_public(self):
        for raw in (0x6b07f, 0x6b6bb):
            for owner in ('videoun', 'wall100'):
                site = row(raw, 2, owner)
                if owner == 'wall100':
                    site['compiler'] = 'Watcom 10.0a'
                found, = callers.partition([site], self.image, {})
                self.assertEqual(found['historical_helper'], 'clearbuf')
            with self.assertRaises(ValueError):
                list(callers.partition([row(raw, 2, 'wallbnch')], self.image, {}))

    def test_adjacent_latches_and_mixed_owner(self):
        joined = row(0x7a1e9, 4, 'editor16')
        older = dict(row(0x70761, 2, 'mode100'), compiler='Watcom 10.0a')
        out = list(callers.partition([joined, older], self.image, {}))
        self.assertEqual([(r['raw_offset'], r['bytes'], r['historical_helper']) for r in out],
                         [('0x7a1e9', 2, 'readpixel'), ('0x7a1eb', 2, 'drawpixel'),
                          ('0x70761', 2, 'clearbuf')])
        self.assertTrue(all(r['historical_assembly'] for r in out))
        for bad in (dict(joined, bytes=3), dict(joined, bytes=5), dict(joined, object='other.obj'),
                    dict(older, object='setdisp.obj'), row(0x70761, 2, 'mode100')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(callers.partition([bad], self.image, {}))


class Probes(unittest.TestCase):
    def test_multiline_body_only_and_register_list(self):
        pragma = '#pragma aux mulscale7 =\\\n "imul ebx",\\\n "shrd eax,edx,7",\\\n parm [eax][ebx]\\\n'
        original = '#pragma aux mulscale7 = "imul ebx" "shrd eax,edx,7" parm [eax][ebx];'
        marked = callers.substitute(original, 'encspawn.c', 'mulscale7', [pragma], True)
        self.assertEqual(marked.count('0xcc'), 6)
        self.assertIn('parm [eax][ebx]', marked)
        self.assertNotIn('shrd', marked)
        with self.assertRaises(ValueError):
            callers.substitute(original+'\n'+original, 'encspawn.c', 'mulscale7', [pragma], True)

    def test_equal_size_is_insufficient(self):
        def parsed(blob):
            return ((None, dict(data=blob[:3]), dict(data=blob[3:4])), (), (), (), blob[4:])

        raw = 0x40000
        base = b'\xee\xee\x90\x01\x02'
        good = b'\xee\xf1\x90\x01\x02'
        sites = [(raw+1, 'koutp')]
        with patch('omf_identity.content_digest', side_effect=lambda b: b), patch(
                'verify_c_leaf.parsed_leaf_object', side_effect=parsed):
            module = SimpleNamespace(raw=raw)
            callers.verify_pair(base, base, good, sites, [], module)
            for bad in (base, b'\xf1\xee' + good[2:], b'\xf1'+good[1:],
                        good[:3]+b'\xff\x02', good[:-1]+b'\xff'):
                with self.subTest(probe=bad), self.assertRaises(ValueError):
                    callers.verify_pair(base, base, bad, sites, [], module)
            with self.assertRaises(ValueError):
                callers.verify_pair(base, good, good, sites, [], module)
