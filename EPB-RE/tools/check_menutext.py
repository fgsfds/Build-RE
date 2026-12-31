"""Exercise EPB large menu text against synthetic glyph widths and a checked renderer."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, {'toupper': 1, 'rotatesprite': 12})
    address = 0x4a1000
    put(sym['_xdim'], 'I', 853)
    put(sym['_ydim'], 'I', 479)
    glyphs = dict(zip(b"-.',!?;:", (1014, 3002, 3022, 3003, 3004, 3005, 3006, 3007)))
    glyphs.update(zip(b'0123456789', range(1015, 1025)))
    glyphs.update(zip(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ', range(1025, 1051)))
    widths = {tile: 3 + tile % 17 for tile in glyphs.values()}
    for tile, width in widths.items():
        put(sym['_tilesizx'] + 2 * tile, 'h', width)

    for start in (160, -7, 161):
        for text in (b'', b' ', b'Z9', b'08aAzZ', b':', b';', b"-.',!?;:",
                     b'  a   z ', b'@[]', b'\x01\x80\xff', b' A\0z', bytes(range(1, 128))):
            put(address, str(len(text) + 1) + 's', text + b'\0')
            x = start
            line = text.split(b'\0')[0]
            if start == 160:
                width = 0
                for ch in line:
                    if 97 <= ch <= 122:
                        expect('toupper', ch, result=ch-32)
                    # Both punctuation marks use the semicolon width during centering.
                    tile = glyphs.get(59 if ch == 58 else bytes([ch]).upper()[0])
                    width += 5 if tile is None else widths[tile] - 1
                if width:
                    x = (310 - width) // 2
            for ch in line:
                if 97 <= ch <= 122:
                    expect('toupper', ch, result=ch-32)
                tile = glyphs.get(bytes([ch]).upper()[0])
                if tile is None:
                    x += 5
                    continue
                expect('rotatesprite', x << 16, -3 << 16, 65536, 0, tile,
                       -37, 257, 26, 0, 0, 852, 478)
                x += widths[tile]
            result = call('menutext', start, 9, -37, 257, address, full=True)
            require(result == (x & 0xffffffff), 'menu text advance')
            require(get(address, str(len(text) + 1) + 's') == (text + b'\0',), 'menu input changed')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path)
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    rows = [row for row in registrations() if row['name'] == 'menutext']
    for target, info in versions.items():
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'menu text calls passed')


if __name__ == '__main__':
    main()
