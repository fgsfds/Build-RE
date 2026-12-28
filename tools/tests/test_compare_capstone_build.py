"""Keep independent Build witnesses distinct from byte and fixup coverage."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import compare_capstone_build as check


def placement(address, names=('head', 'tail'), bases=(300, 400), local=False):
    fields = [dict(site=1+4*i, target=dict(external=name, local=local),
                   object=2, inferred_base=base, addend=0)
              for i, (name, base) in enumerate(zip(names, bases, strict=True))]
    return dict(address=address, offset=address, bindings=fields)


def public(name, *places):
    scope = dict(first=name, last=name, start=0, end=10, segment_size=12, unbound_sha256='literal')
    return dict(segment={'class': 'CODE', 'size': 10, 'public_scope': scope}, placements=places)


def compare(matches):
    return check.review(check.select(matches))


class Comparisons(unittest.TestCase):
    def test_ambiguous_placement_needs_independent_targets(self):
        known = public('caller_', placement(0))
        a, b = placement(10), placement(20, bases=(300, 500))
        ambiguous = public('callee_', b, a)
        _, result = compare({'a': [known, ambiguous]})
        self.assertEqual([r['address'] for r in result], ['0x0', '0xa'])
        for other in (placement(20), placement(20, local=True),
                      placement(20, names=('head', 'head'), bases=(300, 300)),
                      placement(20, names=('head',), bases=(300,))):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, 'Unresolved'):
                compare({'a': [known, public('callee_', other, a if other == placement(20) else b)]})
        with self.assertRaisesRegex(ValueError, 'Contradictory'):
            compare({'a': [known, public('other_', b)]})
        with self.assertRaisesRegex(ValueError, 'Missing placement'):
            compare({'a': [public('absent_')]})

    def test_private_symbols_are_scoped_to_the_object(self):
        local = placement(10, local=True)
        control = public('caller_', placement(0, local=True))
        ambiguous = public('callee_', local, placement(20, local=True, bases=(300, 500)))
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            compare({'a': [control], 'b': [ambiguous]})
        self.assertEqual(compare({'a': [control, ambiguous]})[0]['ranges'], 2)

    def test_only_the_reviewed_multi_pair_can_coincide(self):
        item = public('comoff_', placement(0))
        a, b = 'tekwar/MULTI.OBJ', 'whaven/MULTI.OBJ'
        totals, rows = compare({a: [item], b: [item]})
        self.assertEqual((totals['ranges'], totals['code_bytes'], totals['fields']), (1, 10, 2))
        self.assertEqual(check.public_names(rows), {a: ['comoff_'], b: ['comoff_']})
        other = public('comoff_', placement(0))
        other['placements'][0]['bindings'][0]['addend'] = 1
        for invalid in ({a: [item, item]}, {a: [item], b: [item, item]}, {a: [item], b: [other]},
                        {a: [item], 'engine': [item]}, {a: [item], b: [public('comoff_', placement(9))]}):
            with self.subTest(inputs=list(invalid)), self.assertRaises(ValueError):
                compare(invalid)

    def test_addresses_fields_addends_and_interval_are_bound(self):
        item = public('helper_', placement(0))
        base = compare({'a': [item]})[0]
        place, = item['placements']
        for key in ('addend', 'inferred_base', 'site'):
            place['bindings'][1][key] += 1
            self.assertNotEqual(compare({'a': [item]})[0]['bindings_sha256'], base['bindings_sha256'])
            place['bindings'][1][key] -= 1
        for bad in (-1, 4, 7):
            place['bindings'][1]['site'] = bad
            with self.assertRaisesRegex(ValueError, 'field'):
                compare({'a': [item]})
        place['bindings'][1]['site'] = 5
        item['segment']['size'] = 11
        with self.assertRaisesRegex(ValueError, 'interval'):
            compare({'a': [item]})
        with self.assertRaisesRegex(ValueError, 'No public'):
            compare({})

    def test_pin_original_bytes_and_unique_pragmas(self):
        def pragma(i):
            return f'#pragma aux h{i} =\\\n "nop"\\\n parm [eax]\\\n\n'
        source = ''.join(pragma(i) for i in range(14))
        self.assertEqual(len(check.pragmas(source)), 14)
        for changed in (source + pragma(0), source.replace('h13', 'h0'), source[:-len(pragma(13))]):
            with self.assertRaisesRegex(ValueError, 'pragma'):
                check.pragmas(changed)
        with TemporaryDirectory() as temp:
            path = Path(temp) / 'file.c'
            path.write_bytes(b'word\r\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected source'):
                check.checked(path, sha256(b'word\n').hexdigest())
