"""Pin the release-specific level entry, FIFO, prediction and screen routines."""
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
from restoration_coverage import assemble_audit, retained_counts


class EntryTests(unittest.TestCase):
    def test_entry(self):
        cases = {
            'retail-1.0': (
                0x529a0, 2174, 143, 1724,
                'c165dd74323c40cb6c54558970741076281f10241419851cebce5b0fec0ffbb9',
                '7fb5bea6ad1be1050007d92c6a108cf6ea12967b1f6e2f7239c66527b43c39cc',
                [(0x52e23,), (0x403d9, 0x53132), (0x403c9, 0x530b7),
                 (0x11265, 0x114ca, 0x22151, 0x2233c, 0x22be7, 0x427e8, 0x4371f, 0x45da8,
                  0x46137, 0x46250)],
                [(0x40, 'palto'), (0x5b, 'vscrn'), (0x67, 'clearview'), (0x6c, 'nextpage'),
                 (0x7b, 'palto'), (0x87, 'KB_FlushKeyboardQueue'), (0x9a, 'clearview'),
                 (0xca, 'palto'), (0xfd, 'rotatesprite'), (0x115, 'menutext'), (0x11a, 'nextpage')]),
            'update': (
                0x4fd50, 2163, 142, 1714,
                'a8637d7a2225a14cfe8fbbfb499996227a61222dc8b3887ebb40dc4ca5187ff8',
                'b079aa4393fa260791f7a3549f0dd0e03e57b27bf5a7692b49b1c99e9b579d70',
                [(0x501c3,), (0x3d709, 0x504d7), (0x3d6f9, 0x5045c),
                 (0x11265, 0x114ca, 0x22494, 0x22683, 0x22f27, 0x3fb23, 0x40a58, 0x432d4,
                  0x43663, 0x4377d)],
                [(0x41, 'palto'), (0x5c, 'vscrn'), (0x63, 'clearview'), (0x70, 'vscrn'),
                 (0x77, 'clearview'), (0xb3, 'rotatesprite'), (0xcc, 'tag_line'),
                 (0xd1, 'nextpage'), (0xd8, 'vscrn'), (0xe4, 'clearview'), (0xe9, 'nextpage'),
                 (0xf8, 'palto'), (0x104, 'KB_FlushKeyboardQueue')]),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            base, size, count, c_bytes, code_hash, sites_hash, callers, screens = case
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

                def check_call(pc, dest):
                    caller, = [r for r in layout[target]
                               if r['address'] <= pc < r['address'] + r['size']]
                    image = assemble(caller)
                    pos = pc - caller['address']
                    self.assertEqual(image[pos], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', image, pos + 1)[0], dest)

                entry = place('entry')
                symbols = entry['bindings']
                self.assertEqual(entry['address'], base)
                body, = [r for r in layout[target] if r['address'] == base]
                code = assemble(body)
                sites = body['relocations']
                self.assertEqual((len(code), len(sites)), (size, count))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                names = ('dofrontscreens_', 'clearfifo_', 'resetmys_', 'enterlevel_')
                ranges = ([[0, 278], [288, 432], [720, 250], [976, 1187]] if update else
                          [[0, 293], [304, 432], [736, 250], [992, 1182]])
                self.assertEqual(entry['instruction_ranges'], ranges)
                for name, (off, n), addresses in zip(names, ranges, callers, strict=True):
                    self.assertEqual(symbols[name], [1, base + off - 0x10000])
                    self.assertEqual(code[off + n - 1], 0xc3)
                    for pc in addresses:
                        check_call(pc, base + off)

                # Both versions use the same entry sequence. The update
                # adds a getch in the error path after formatting the name.
                before = [(0x463, 'FX_StopAllSounds'), (0x468, 'clearsoundlocks'),
                          (0x46f, 'FX_SetReverb'), (0x483, 'dofrontscreens'), (0x488, 'vscrn'),
                          (0x4ac, 'wrap_strlen'), (0x539, 'loadboard'), (0x563, 'sprintf')]
                after = [(0x570, 'gameexit'), (0x5c9, 'prelevel'), (0x5ce, 'alignwarpelevators'),
                         (0x5d7, 'resetpspritevars'), (0x5e8, 'cacheit'), (0x5f2, 'playmusic'),
                         (0x662, 'opendemowrite'), (0x6c4, 'resetweapons'), (0x6cb, 'resetinventory'),
                         (0x717, 'resetmys'), (0x747, 'palto'), (0x76e, 'setpal'), (0x773, 'flushperms'),
                         (0x792, 'clearfifo'), (0x7c6, 'flushpackets'), (0x7cb, 'waitforeverybody'),
                         (0x7d9, 'palto'), (0x7de, 'vscrn'), (0x7ea, 'clearview'),
                         (0x7ef, 'drawbackground'), (0x800, 'displayrooms'),
                         (0x868, 'clearfrags'), (0x86d, 'resettimevars')]
                for calls, delta in [(screens, 0), (before, 16 if update else 0),
                                     (after, 11 if update else 0)]:
                    for pos, name in calls:
                        check_call(base + pos - delta, symbols[name + '_'][1] + 0x10000)
                if update:
                    check_call(base + 0x55b, symbols['getch_'][1] + 0x10000)

                kept = retained_counts(entry, {'authored_inline_assembly': 433})
                self.assertEqual(kept, {'src/game/mapclear.h:clearbufbyte': 366,
                                        'src/game/mapcopy.h:clearbuf': 6,
                                        'src/game/copybyte.h:copybufbyte': 61})
                self.assertEqual(instruction_count(entry, size) - sum(kept.values()), c_bytes)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': c_bytes + 433, 'data_or_padding': size - c_bytes - 433})
                for span in entry['inline_assembly']['ranges']:
                    start = span['offset']
                    data = bytes.fromhex(span['bytes'])
                    self.assertEqual(code[start:start + len(data)], data)

                for name, fields in [
                        ('prelevel', ('prelevel_', 'resetpspritevars_', 'waitforeverybody_',
                                      'clearfrags_', 'resettimevars_', '_m_recstat', '_last_level')),
                        ('premap', ('resetweapons_', 'resetinventory_', 'setpal_', '_ps')),
                        ('combat', ('_bakipos', '_curipos', '_numinterpolations')),
                        ('frame', ('_myx', '_myy', '_omyx', '_omyy', '_myang', '_omyang', 'vscrn_')),
                        ('netsync', ('_syncstat', '_syncvalhead', '_syncvaltottail')),
                        ('overlays', ('_sync', '_screen_size', '_myconnectindex'))]:
                    for field in fields:
                        self.assertEqual(symbols[field], place(name)['bindings'][field])

                strings = build_epb.assemble(nasm, scratch, 'game_strings', {'UPDATE': int(update)})
                label = b'VER 191\0' if update else b'LOADING...\0'
                self.assertTrue(strings.startswith(label, symbols['_loading_text'][1]))
                self.assertTrue(strings.startswith(b'Map %s not found!\0', symbols['_map_error'][1]))


if __name__ == '__main__':
    unittest.main()
