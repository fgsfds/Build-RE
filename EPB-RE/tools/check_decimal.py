"""Exercise the two 32-bit decimal readers on isolated DOS memory."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, layout, rows, build):
    sym, put, get, _, call, _, calls = scripted_game(target, objects, layout, rows, build, {})
    # Only these two bits of the original ctype table are significant.
    space = b' \t\r\n\v\f'
    flags = bytearray(256)
    for ch in space:
        flags[ch + 1] = 2
    for ch in b'0123456789':
        flags[ch + 1] = 32
    put(sym['_decimal_ctype'], '256s', bytes(flags))
    cases = [(b'', 0), (b'-', 0), (b'+', 0), (space + b'-120end', -120),
             (b'2147483647', 2147483647), (b'-2147483648', -2147483648),
             (b'4294967296', 0), (b'-4294967295', 1), (b'+00037.9', 37)]
    for ch in range(256):
        result = 8 if ch in space or ch == 43 else -8 if ch == 45 else 0
        if 48 <= ch <= 57:
            result = (ch - 48) * 10 + 8
        cases.append((bytes([ch]) + b'8', result))

    start = 0x4a0001
    for function in ('atoi', 'atol'):
        for text, value in cases:
            data = text + b'\0!'
            fmt = str(len(data)) + 's'
            put(start, fmt, data)
            require(call(function, start, full=True) == (value & 0xffffffff),
                    f'{function} failed for {text!r}')
            require(get(start, fmt) == (data,), 'Modified decimal input')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    rows = [u for u in registrations() if u['name'] in ('rtatoi', 'rtatol')]
    require(len(rows) == 2, 'Missing decimal readers')
    for target, info in versions.items():
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'decimal calls passed')


if __name__ == '__main__':
    main()
