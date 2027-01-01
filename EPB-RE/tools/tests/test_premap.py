"""Check the premap boundaries, dispatch table, callers and ordered loader sites."""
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


class PremapTests(unittest.TestCase):
    def test_premap(self):
        cases = {
            'retail-1.0': (
                0x50b50, 2592, 78,
                '0e7dfec3937c70d436a708b5c7ffc23675c8615653363c89e0d17f2d5a2d9d2d',
                'e18d3d5a3e6943ccd6d4847e797d54794e298818fb2bcc6af1162c3dabb3ebbd',
                (0, 192, 672, 1600, 1856, 2016, 2496),
                (178, 458, 926, 251, 150, 468, 96),
                ((0x3ca19,), (0x50e05,), (0x219a5, 0x5230c),
                 (0x11222, 0x11491, 0x3d0b5, 0x460dd, 0x461f6, 0x514b9, 0x53064),
                 (0x11229, 0x11498, 0x3d0a7, 0x460e4, 0x461fd, 0x514c0, 0x5306b),
                 (0x51661,), (0x5176b,))),
            'update': (
                0x4deb0, 2672, 81,
                '95975992b59485adbc3ca93cc1b8a5ec6ee741abe8aa7edea715a2da4696f3d7',
                '7b007930741fad617fd3f436b071f793fbaa625e057b905c6348001c7dc4ad06',
                (0, 192, 656, 1504, 1936, 2096, 2576),
                (178, 458, 812, 426, 150, 468, 96),
                ((0x39d25,), (0x4e155,), (0x21d15, 0x4f6bc),
                 (0x11222, 0x11491, 0x3a3bb, 0x43609, 0x43723, 0x478fa, 0x4e869, 0x50409),
                 (0x11229, 0x11498, 0x3a3ad, 0x43610, 0x4372a, 0x4e870, 0x50410),
                 (0x4ea11,), (0x4eb1b,))),
        }
        names = ('pickrandomspot_', 'init_roster_', 'resetplayerstats_', 'resetweapons_',
                 'resetinventory_', 'resetprestat_', 'setupbackdrop_')
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            base, size, count, code_hash, sites_hash, offsets, lengths, callers = case
            update = target == 'update'
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                cache = {}

                def place(name):
                    row, = [r for r in units if r['source'] == 'game/' + name
                            and target in r['targets']]
                    return row['targets'][target]

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                prem = place('premap')
                symbols = prem['bindings']
                self.assertEqual(prem['address'], base)
                body, = [r for r in layout[target] if r['address'] == base]
                code = assemble(body)
                sites = body['relocations']
                self.assertEqual((len(code), len(sites)), (size, count))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, size, sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(prem['instruction_ranges'], [list(p) for p in zip(offsets, lengths)])
                self.assertEqual(instruction_count(prem, size), sum(lengths))
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': sum(lengths), 'data_or_padding': size - sum(lengths)})

                for name, off, n, addresses in zip(names, offsets, lengths, callers, strict=True):
                    self.assertEqual(symbols[name], [1, base + off - 0x10000])
                    self.assertEqual(code[off + n - 1], 0xc3)
                    for pc in addresses:
                        caller, = [r for r in layout[target]
                                   if r['address'] <= pc < r['address'] + r['size']]
                        image = assemble(caller)
                        pos = pc - caller['address']
                        self.assertEqual(image[pos], 0xe8)
                        self.assertEqual(pc + 5 + struct.unpack_from('<i', image, pos + 1)[0],
                                         base + off)

                # The switch moves from resetplayerstats to resetweapons.
                # Check all shared destinations and the LE pointer used to index it.
                table, site = (1468, 1830) if update else (652, 1511)
                dest = ((0x3e5da, 0x3e5e9, 0x3e5f8, 0x3e607, 0x3e607, 0x3e607, 0x3e616, 0x3e616)
                        if update else (0x4113b, 0x4114a, 0x41159, 0x41159, 0x41168))
                self.assertEqual(symbols['@segment:_TEXT'], [1, base - 0x10000])
                self.assertEqual(struct.unpack_from(f'<{len(dest)}I', code, table), dest)
                pointers = [[table + 4 * i, 7, 16, 1, v] for i, v in enumerate(dest)]
                pointers.append([site, 7, 16, 1, base + table - 0x10000])
                self.assertEqual([r for r in sites if r[3] == 1], pointers)
                for name, fields in [
                        ('player', ('_ps', '_coop', 'krand_', 'setpal_')),
                        ('frame', ('_multimode', '_show_help', '_level_number', '_screenpeek')),
                        ('quotes', ('_palette', '_status_changed')),
                        ('actors', ('_spriteq', '_spriteqamount', '_myconnectindex')),
                        ('combat', ('_numinterpolations', '_startofdynamicinterpolations'))]:
                    for field in fields:
                        self.assertEqual(symbols[field], place(name)['bindings'][field])
                for i in range(6):
                    self.assertEqual(symbols[f'_stat{i}'], [3, symbols['_member_names'][1] + 72 * (i + 1)])
                self.assertEqual(symbols['_po'], [3, symbols['_ps'][1] - 16 * 16])

                # Both former full sections still assemble at their own origins.
                first = 0x48804 if update else 0x4b214
                left = [r for r in layout[target] if first <= r['address'] < base]
                prefix = b''.join(map(assemble, left))
                self.assertEqual(len(prefix), base - first)
                right, = [r for r in layout[target] if r['address'] == base + size]
                after = table + 4 * len(dest)
                pieces = sorted((r for r in layout[target] if r['source'] in (right['source'], 'game_sector')
                                 and right['address'] <= r['address'] < right['address'] + 8260),
                                key=lambda r: r['address'])
                # The last 916 bytes now start the sector unit.
                self.assertEqual(pieces[-1]['address'], right['address'] + 7344)
                suffix = b''.join(map(assemble, pieces[:-1])) + assemble(pieces[-1])[:916]
                self.assertEqual(len(suffix), 8260)
                for part, start, expected in [
                        (left[0], first, prefix + code[:table]),
                        (right, base + after, code[after:] + suffix)]:
                    self.assertEqual(build_epb.assemble(
                        nasm, scratch, part['source'],
                        {'START_ADDRESS': hex(start), 'GAME_UPDATE': int(update)}), expected)


if __name__ == '__main__':
    unittest.main()
