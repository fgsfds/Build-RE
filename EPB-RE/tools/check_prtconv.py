"""Exercise the CRT floating print callback on isolated DOS memory."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, layout, rows, build):
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, layout, rows, build, {'format_number': 9}, flat_segments=True)
    call('register_callbacks')
    require(get(sym['_print_handler'], 'I') == (sym['print_converter_'],),
            'Floating print callback address')
    text, arg, data, fmt = 0x4a0000, 0x4b0000, 0x4c0000, 0x4d0000

    def convert(code, precision, flags, output):
        put(text, '257s', b'X' * 257)
        put(arg, 'I', data)
        put(data, '2d', -127.625, 1.0)
        put(fmt + 8, 'ii', precision, 57)
        put(fmt + 20, 'BBB', flags, ord(code), 0x5a)
        valid = code in 'eEfFgG'
        general = code in 'gG'
        if valid:
            digits = 6 if precision == -1 else 1 if general and not precision else precision

            def write_result(dest, source, *args):
                require(get(source, 'd') == (-127.625,), 'Floating argument copy')
                put(dest, str(len(output) + 1) + 's', output)

            expect('format_number', text, stack - 24, digits, 0, 255, int(code not in 'fF'),
                   3, ord(code) - (2 if general else 0), ord(code.upper()), effect=write_result)
        result = call('print_converter', text, arg, fmt, far_result=True)
        lead = len(output) - len(output.lstrip()) if valid else 0
        require(result == (0x10, text + lead), 'Far callback return')
        require(get(arg, 'I') == (data + 8 * valid,), 'Argument cursor')
        require(get(fmt + 8, 'ii') == (-1 if valid else precision, 0), 'Precision and count')
        require(get(fmt + 22, 'B') == (42 if valid and output.startswith(b'*') else 90,),
                'Overflow marker')
        require(get(text + 255, '2s') == (b'\0X' if valid else b'XX',), 'Output boundary')
        if valid:
            wanted = output[lead:]
            if general and not flags:
                wanted = wanted.replace(b'.000', b'')
            require(get(text + lead, str(len(wanted) + 1) + 's') == (wanted + b'\0',),
                    'Trimmed floating conversion')

    for code in 'eEfFgGx':
        for precision in (-1, 0, 4):
            for flags in (0, 1):
                convert(code, precision, flags, b'   1.000E+003')
    convert('F', 4, 0, b'***')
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
    rows = [u for u in registrations() if u['name'] in ('prtconv', 'fpucall', 'trimfrac')]
    require(len(rows) == 3, 'Missing floating print units')
    for target, info in versions.items():
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'floating print calls passed')


if __name__ == '__main__':
    main()
