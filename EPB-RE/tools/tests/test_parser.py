"""Pin GAMEDEF.C token readers, command dispatch, parser calls and string pointers."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit


class ParserTests(unittest.TestCase):
    def test_parser(self):
        # Hash pairs cover the linked span followed by its ordered LE records.
        pins = {
            'retail-1.0': (
                '00f63fec0343267157710eaf40df9fe9562538fb92f401be59e0f90b406251ef',
                '89de7a94ac92570ec1c7dc4488105684519969ccf958a09521c880b5b9c281a9',
                'bed7f1e589d93e5132031db6e7f9875db23cedb0e6a8185145bd10c28c0ea55f',
                '9b056cf265c03cb9eddf09a7319bd82077c31bacf90606d3e217c43911836a73',
            ),
            'update': (
                '2bf387ab0204794fa5bd4be604c94fc2d0786e9349dab29693c5436960bfd6c4',
                '8961d7708f3a8bda810073eebc47c803a9ef28bb54637187556e5309b017231b',
                '165f8852c0f15e2d2f2e0e06728059437d68b193aefbb3a2c30d9a5217b96466',
                'd5d32225b6db0de67b3d543c5a7c1309b4eaf32f16e1b133a725340a79feb539',
            ),
        }
        # Instruction offsets within the two compiler objects, before relocation.
        calls = {
            'tokens': {
                'ispecial_': (0x4a,),
                'isaltok_': (0x9c, 0xb8, 0x121, 0x166, 0x321, 0x362,),
                'strcmp_': (0xee, 0x197, 0x3a8, 0x406,),
                'printf_': (0x2ee, 0x3d5, 0x479,),
                'atol_': (0x4a0,),
            },
            'parser': {
                'transword_': (0x209,),
                'printf_': (
                    0x278, 0x37d, 0x400, 0x44a, 0x477, 0x4a4, 0x530, 0x596, 0x6f5,
                    0x75b, 0xa95, 0xaba, 0xbee, 0xc54, 0xdc7, 0xe2d, 0xed1, 0xefd,
                    0x101a, 0x1046, 0x11fd, 0x12e7, 0x13e5, 0x14a7, 0x1574, 0x1708, 0x1782,
                    0x17ed, 0x185e, 0x18d8, 0x19c2, 0x19ef,
                ),
                'getlabel_': (0x2cf, 0x31c, 0x4cf, 0x696, 0xb8f, 0xd68,),
                'strcmp_': (
                    0x346, 0x3ae, 0x4f9, 0x561, 0x6be, 0x726, 0xbb7, 0xc1f, 0xd90,
                    0xdf8,
                ),
                'transnum_': (
                    0x5ab, 0x606, 0x649, 0x65a, 0x7a8, 0x7ec, 0x815, 0x847, 0x879,
                    0xb6d, 0xcbb, 0xcf5, 0xd44, 0xe7d, 0xf31, 0xf7f, 0xfce, 0x107a,
                    0x1090, 0x10e6, 0x1135, 0x116b, 0x1170, 0x1175, 0x117a, 0x117f, 0x1213,
                    0x1218, 0x1224, 0x1371, 0x1432, 0x14f4, 0x150a, 0x175a, 0x1836, 0x1912,
                    0x192f, 0x194c, 0x1966, 0x1980,
                ),
                'keyword_': (
                    0x5fc, 0x650, 0x79f, 0x89a, 0x943, 0xca1, 0xcb1, 0xe74, 0xf75,
                    0xfa7, 0x10dc, 0x110e, 0x1238, 0x1260,
                ),
                'isaltok_': (0x8b4, 0x8f3, 0x95d, 0x99b, 0x9ed, 0xa27,),
                'kopen4load_': (0xa5c,),
                'kfilelength_': (0xaa9,),
                'kread_': (0xb0c,),
                'kclose_': (0xb13,),
                'parsecommand_': (0xb18, 0x11b8, 0x1271, 0x1280, 0x12af, 0x1a31,),
                'toupper_': (0x13b0, 0x1472, 0x16cf,),
                'puts_': (0x18c6, 0x1a55,),
            },
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        rows = {u['name']: u for u in units}
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                tokens = 0x34eb0 if update else 0x37940
                parser = tokens + 1232
                symbols = {}
                code = {}
                sections = {s['address']: s for s in parts}
                hashes = iter(pins[target])

                def assemble(source, defines):
                    return build_epb.assemble(nasm, scratch, source, defines)

                for name, base, size, count, ranges, entries in (
                    ('tokens', tokens, 1230, 111, [[0, 140], [144, 122], [272, 511], [784, 446]],
                     ('getlabel_', 'keyword_', 'transword_', 'transnum_')),
                    ('parser', parser, 6748, 607, [[480, 6215], [6704, 44]],
                     ('parsecommand_', 'passone_')),
                ):
                    unit, part = rows[name], sections[base]
                    place = unit['targets'][target]
                    self.assertEqual(unit['source'], 'game/' + name)
                    self.assertEqual((place['source'], place['address']), (part['source'], base))
                    self.assertEqual(place['instruction_ranges'], ranges)
                    image = code[name] = assemble(part['source'], part['bindings'])
                    sites = part['relocations']
                    self.assertEqual((part['size'], len(image), len(sites)), (size, size, count))
                    self.assertEqual(sha256(image).hexdigest(), next(hashes))
                    serial = json.dumps([base, size, sites], separators=(',', ':'))
                    self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), next(hashes))
                    tally = assemble_audit(nasm, scratch, part['source'], part['bindings'])
                    instructions = sum(length for off, length in ranges)
                    self.assertEqual(tally['assembly'], instructions)
                    self.assertEqual(tally['data_or_padding'], size - instructions)
                    for key, binding in place['bindings'].items():
                        self.assertEqual(symbols.setdefault(key, binding), binding, key)
                    for entry, (off, length) in zip(entries, ranges, strict=True):
                        self.assertEqual(symbols[entry], [1, base + off - 0x10000])
                        self.assertEqual(image[off + length - 1], 0xc3)
                    for key, positions in calls[name].items():
                        obj, dest = symbols[key]
                        self.assertEqual(obj, 1)
                        for off in positions:
                            self.assertEqual(image[off], 0xe8)
                            disp, = struct.unpack_from('<i', image, off + 1)
                            self.assertEqual(base + off + 5 + disp, dest + 0x10000, key)

                self.assertEqual(code['tokens'][140:144].hex(), '8d442000')
                self.assertEqual(code['tokens'][266:272].hex(), '8d8000000000')
                self.assertEqual(code['tokens'][783], 0x90)
                body = code['parser']
                self.assertEqual(body[476:480].hex(), '8d442000')
                self.assertEqual(body[6695:6704].hex(), '8d80000000008d5200')
                self.assertEqual(symbols['@segment:_TEXT'], [1, parser - 0x10000])
                offsets = struct.unpack_from('<119I', body)
                self.assertEqual(len(set(offsets)), 33)
                for i, pointer in enumerate(offsets):
                    self.assertTrue(480 <= pointer + 0x10000 - parser < 6695)
                    self.assertEqual(sections[parser]['relocations'][i], [i * 4, 7, 16, 1, pointer])

                # Reassemble the historical table and fragments separately,
                # then show that both cuts through the old blocks are exact.
                defs = sections[parser]['bindings']
                first = {k: v for k, v in defs.items() if not k.startswith('PARSER_TAIL_')}
                first.update(PART=0, START_ADDRESS=hex(parser + 476))
                self.assertEqual(assemble('game_sector_dispatch_table', first), body[:476])
                self.assertEqual(assemble('game_sector_transitions', first), body[476:2907])
                tail = sections[parser + 6748]
                lead = assemble(tail['source'], tail['bindings'])
                self.assertEqual((tail['size'], lead.hex()), (4, '8d442000'))
                loader = sections[parser + 6752]
                rest = lead + assemble(loader['source'], loader['bindings'])[:176]
                old = dict(loader['bindings'], PART=2, START_ADDRESS=hex(parser + 6748))
                self.assertEqual(assemble('game_sector_interactions', old), rest)
                second = dict(loader['bindings'], PART=0, START_ADDRESS=hex(parser + 2907))
                for k, v in defs.items():
                    if k.startswith('PARSER_TAIL_'):
                        second[k.replace('PARSER_TAIL_', 'LINK_ADDRESS_')] = v
                    elif k in ('STRCMP', 'PRINTF', 'TOUPPER'):
                        second[k] = v
                self.assertEqual(assemble('game_sector_interactions', second), body[2907:] + rest)
                caller = 0x36ff5 if update else 0x39a85
                owner, = [p for p in parts if p['address'] <= caller < p['address'] + p['size']]
                call = assemble(owner['source'], owner['bindings'])
                pos = caller - owner['address']
                self.assertEqual(call[pos], 0xe8)
                disp, = struct.unpack_from('<i', call, pos + 1)
                self.assertEqual(caller + 5 + disp, parser + 6704)

                for unit in units:
                    if target not in unit['targets'] or not unit['source'].startswith('game/'):
                        continue
                    other = unit['targets'][target]['bindings']
                    for key in other.keys() & symbols.keys():
                        if not key.startswith('@'):
                            self.assertEqual(symbols[key], other[key], (unit['name'], key))
                self.check_strings(nasm, scratch, symbols, update)

    def check_strings(self, nasm, scratch, symbols, update):
        strings, tables, *_ = build_epb.game_data_spans(nasm, scratch, 0, update)

        def spelling(address):
            return strings.payload[address:strings.payload.index(0, address)]

        # The last initialized entry joins several words. Four empty slots
        # follow it. The separate incfscore literal is a different address.
        keyw = symbols['_keyw'][1] - tables.offset
        pointers = struct.unpack_from('<118I', tables.payload, keyw)
        self.assertEqual(pointers[114:], (0, 0, 0, 0))
        sites = [rec for rec in tables.fixups if keyw <= rec[0] < keyw + 118 * 4]
        self.assertEqual(sites, [(keyw + index * 4, 7, 0, 3, dest)
                                 for index, dest in enumerate(pointers[:114])])
        self.assertEqual(spelling(pointers[113]), b'respawntimetellhitifcanseeopteamincoscoreincfscore')
        self.assertEqual(spelling(symbols['_incfscore_word'][1]), b'incfscore')
        self.assertNotEqual(symbols['_incfscore_word'], symbols['_tempbuf'])
        words = b'\0'.join(map(spelling, pointers[:114]))
        self.assertEqual(sha256(words).hexdigest(),
                         '5251ceb4897966656fc32ecd3827f1bb59b084bc13787c37374b6b9986e4ac07')
        # Bind every token and parser diagnostic by symbolic name and bytes.
        messages = [(k, spelling(off)) for k, (obj, off) in sorted(symbols.items())
                    if obj == 3 and off < len(strings.payload)]
        self.assertEqual(len(messages), 42)
        blob = b''.join(k.encode() + b'\0' + text + b'\0' for k, text in messages)
        self.assertEqual(sha256(blob).hexdigest(),
                         '9a1beadb6c628f973299095aad9ca1ca9b2e664e5407e28548f95fc8b153c903')


if __name__ == '__main__':
    unittest.main()
