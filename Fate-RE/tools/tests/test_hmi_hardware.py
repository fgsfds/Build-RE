"""Independent controls for the HMI IRQ, driver and DOS service bindings."""
import unittest

from hmi_hardware import check_entry, destinations, ranges


def word(value):
    return (value & 0xffffffff).to_bytes(4, 'little')


class HardwareBindings(unittest.TestCase):
    def test_only_new_entries_count_toward_native_coverage(self):
        self.assertEqual(len(ranges()), 18)
        occupied = {i for start, size, _ in ranges() for i in range(start, start + size)}
        self.assertEqual(len(occupied), 1595)
        self.assertEqual(sum(fixups for _, _, fixups in ranges()), 47)
        self.assertEqual(sum(size for _, size, _ in ranges(include_shared=True)), 1595 + 49 + 19)
        self.assertNotIn(0x6e666, occupied)
        self.assertNotIn(0x6e78e, occupied)
        self.assertEqual(destinations()['timer_irq_'], (0x64cfd, 0x16909))
        self.assertEqual(destinations()['_dos_read_'], (0x6e666, 0x16b0c))

    def test_irq_vector_in_both_dos_and_dpmi_paths(self):
        demo = bytearray(187)
        native = bytearray(187)
        fields = []
        sites = {0x61: 0x64cfd, 0x8d: 0x64cfd}
        for site in sites:
            demo[site - 1:site + 4] = b'\xba' + word(0x54cfd)
            native[site - 1:site + 4] = b'\xba' + word(0x6909)
            fields.append(dict(site=site, object=1, relative=False, target={'name': '_TEXT', 'segment': 1},
                               addend=0x439, inferred_base=0x64d0, offset=0x6909))

        def check(rows, original=demo, linked=native, pointers=sites):
            check_entry('install_timer_vector_', original, linked, rows, pointers, {}, {})

        check(fields)
        for index, site in enumerate(sites):
            for change in (dict(target={'name': '_DATA', 'segment': 1}), dict(addend=0),
                           dict(inferred_base=0x64d1), dict(offset=0x690a),
                           dict(target={'name': '_TEXT', 'segment': 2}), dict(object=2)):
                bad = fields.copy()
                bad[index] = dict(bad[index], **change)
                with self.subTest(index=index, change=change), self.assertRaises(ValueError):
                    check(bad)
            with self.assertRaises(ValueError):
                check(fields, pointers={**sites, site: 0x64cfe})
            # Omitting the binding and its LE site must fail even with identical bytes.
            other = native.copy()
            other[site:site + 4] = demo[site:site + 4]
            with self.assertRaisesRegex(ValueError, 'Missing HMI vector'):
                check([fields[1 - index]], linked=other, pointers={k: v for k, v in sites.items() if k != site})
        with self.assertRaises(ValueError):
            check(fields[::-1])

    def test_irq_call_and_data_references(self):
        runtime = {'__GETDS': (0x601d4, 0x174f0)}
        data = {'_flag': (0x90010, 0x220)}
        call = dict(site=1, object=1, relative=True, target={'external': '__GETDS'},
                    addend=0, inferred_base=0x74f0, offset=0x74f0)
        pointer = dict(site=6, object=2, relative=False, target={'external': '_flag'},
                       addend=0, inferred_base=0x220, offset=0x220)
        demo = b'\xe8' + word(0x601d4 - 0x64d02) + b'\xa1' + word(0x10010) + b'\xc3'
        native = b'\xe8' + word(0x174f0 - 0x1690e) + b'\xa1' + word(0x220) + b'\xc3'

        def check(original=demo, linked=native, first=call, second=pointer):
            check_entry('timer_irq_', original, linked, [first, second], {6: 0x90010}, data, runtime)

        check()
        for side, code in [('original', demo), ('linked', native)]:
            for offset in range(len(code)):
                bad = bytearray(code)
                bad[offset] ^= 1
                with self.subTest(side=side, offset=offset), self.assertRaises(ValueError):
                    check(**{side: bad})
        for change in (dict(addend=1), dict(offset=0), dict(inferred_base=1),
                       dict(target={'external': 'unknown'}), dict(relative=False),
                       dict(site=-1), dict(site=11)):
            for side, row in [('first', call), ('second', pointer)]:
                if row == dict(row, **change):
                    continue
                with self.subTest(side=side, change=change), self.assertRaises(ValueError):
                    check(**{side: dict(row, **change)})
        with self.assertRaises(ValueError):
            check(original=demo[:9], linked=native[:9])
        with self.assertRaises(ValueError):
            check_entry('timer_irq_', demo, demo, [], {}, {}, runtime)

    def test_dos_error_call_uses_the_expected_runtime(self):
        field = dict(site=1, object=1, relative=True, target={'external': 'set_dos_errno_'},
                     addend=0, inferred_base=0x6b7d, offset=0x6b7d)
        demo = b'\xe8' + word(0x6571d - 0x6e793)
        linked = b'\xe8' + word(0x16b7d - 0x16b42)
        for address in (0x16b7d, 0x16b7c):
            runtime = {'set_dos_errno_': (0x6571d, address)}
            args = ('dos_search_status_', demo, linked, [field], {}, {}, runtime)
            if address == 0x16b7d:
                check_entry(*args)
            else:
                with self.assertRaises(ValueError):
                    check_entry(*args)
