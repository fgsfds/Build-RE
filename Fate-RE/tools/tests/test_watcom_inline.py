"""Historical Watcom helpers must not displace measured compiler instructions."""
import unittest
from unittest.mock import patch

import component_inventory as inventory
from historical_crt import RAW_BIAS
import watcom_inline as inline


class WatcomInlineTests(unittest.TestCase):
    def test_complete_helpers_require_unchanged_placements_and_callers(self):
        history = inventory.read(inventory.HISTORY)
        rows = inline.member_rows(history)
        self.assertEqual(len(rows), 28)
        image = bytearray(inventory.END)
        helpers = set()
        for key, _, _, calls in inline.CALLS:
            base = int(rows[key]['address'], 16) + RAW_BIAS
            for pos, name, *_ in calls:
                helpers.add(name)
                code = bytes.fromhex(inline.HELPERS[name][1])
                image[base+pos:base+pos+len(code)] = code
        self.assertEqual(helpers, set(inline.HELPERS))
        sites = inline.helper_sites(history, image)
        self.assertEqual((len(helpers), len(sites), sum(b-a for a, b, *_ in sites)), (45, 77, 553))
        for key, value in (('address', '0x10000'), ('member_sha256', 'stale'),
                           ('references', 999), ('status', 'symbol-conflict')):
            with self.subTest(key=key), patch.dict(rows['crt/324'], {key: value}):
                with self.assertRaisesRegex(ValueError, 'member evidence'):
                    inline.member_rows(history)
        # Damage the compiler-generated service number before the interrupt.
        start = next(a for a, _, _, _, name in sites if name == '_nTinyOpen')
        image[start+1] ^= 1
        with self.assertRaisesRegex(ValueError, '_nTinyOpen'):
            inline.helper_sites(history, image)

    def test_compiler_bytes_and_untagged_suffix_survive(self):
        row = dict(region='CODE', object='caller.obj', alternatives=['crt/1'],
                   evidence='OMF comparison', raw_offset='0x100', bytes=2,
                   implementation='compiler instructions')
        tail = dict(row, raw_offset='0x102', bytes=9, implementation='inline assembly')
        sites = [(0x100, 0x104, 'crt/1', 'caller.obj', 'first'),
                 (0x104, 0x108, 'crt/1', 'caller.obj', 'second')]
        parts = list(inline.partition([row, tail], sites))
        self.assertEqual(parts[0], row)
        self.assertEqual([(r['raw_offset'], r['bytes'], r.get('historical_helper')) for r in parts[1:]],
                         [('0x102', 2, 'first'), ('0x104', 4, 'second'), ('0x108', 3, None)])
        self.assertEqual([r.get('historical_assembly', False) for r in parts], [False, True, True, False])
        self.assertEqual(parts[-1], dict(tail, raw_offset='0x108', bytes=3))
        for field, value in (('object', 'wrong.obj'), ('alternatives', ['crt/2']),
                             ('alternatives', ['crt/1', 'crt/2']), ('historical_assembly', True),
                             ('evidence', 'source role only')):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'inline owner'):
                list(inline.partition([dict(tail, **{field: value})], sites))

    def test_source_check_accepts_only_the_reviewed_body(self):
        from verify_watcom_inline import pragma
        text = ('#pragma aux test = 0xb4 0x40 /* flags; parm */ \\\n'
                '  _INT_21 "rcl eax,1" "ror eax,1" parm [bx] value [eax];\n'
                '#pragma aux test = _INT_21 value [dx ax];\n')
        self.assertEqual(pragma(text, 'test'), '0xb4 0x40 _INT_21 "rcl eax,1" "ror eax,1"')
        with self.assertRaisesRegex(ValueError, 'Missing Watcom pragma'):
            pragma(text, 'missing')

    def test_short_member_requires_all_three_callers(self):
        from verify_watcom_inline import verify_enable
        image = bytearray(inventory.END)
        address = 0x60409
        for site in (0x5484f, 0x672ca, 0x6734b):
            image[site:site+5] = b'\xe8' + (address + RAW_BIAS - site - 5).to_bytes(4, 'little')
        verify_enable(image, address)
        image[0x672cb] ^= 1
        with self.assertRaisesRegex(ValueError, '_enable_ target'):
            verify_enable(image, address)
