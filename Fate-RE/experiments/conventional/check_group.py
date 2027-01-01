"""Verify the joint DOS startup and menu link against the demo and a CLIB3R build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from
from tempfile import TemporaryDirectory

import check_gamecore as game
import check_menus as menus
from check_group_order import verify_data
from check_library import batch_scopes
from check_runtime_state import check_archive
from verify import DEMO, report, require


IMAGE = '9ec5d9cef49b6da3892cff353ef18593bae3c191ce7a1911fc47fb70ac256da8'
# WLIB order and physical CLIB3R 10.0a ordinals.
EXTRA = (('open', 324), ('read', 330), ('close', 310), ('write', 337), ('flushall', 147),
         ('strupr', 130), ('accss', 339), ('fmemcpy', 244), ('d_setvec', 61), ('umaskval', 334))
CRT = {'rtcat': (('strcat', 108),), 'rtextra': EXTRA}
VENDOR = 'C:\\lib386\\dos\\'
FONTS = [VENDOR + f'graph.lib({name})' for name in ('std', 'font8x8', 'hercfont')]


def modules(stage):
    text = (stage / 'group.map').read_text(encoding='ascii')
    rows = re.findall(r'^Module: (.+)', text, re.M)
    require(len(rows) == len(set(rows)) == 232, 'Missing or repeated WLINK modules')
    return rows


def check_sources(stage, rekit, control):
    """Hold all other link inputs fixed when replacing the eleven CRT providers."""
    names = {}
    for lib, entries in CRT.items():
        members = [(name, ordinal, None) for name, ordinal in entries]
        check_archive(stage, rekit, None, control / 'lib386/dos/clib3r.lib',
                      library_name=lib + '.lib', members=members, wasm=())
        for name, _ in entries:
            names[f'{lib}.lib({name})'] = VENDOR + f'clib3r.lib({name})'
    selected = modules(stage)
    require([m for m in selected if ':' in m.split('(')[0]] == FONTS and names.keys() <= set(selected),
            'Unexpected vendor library or missing source-built runtime provider')
    require([names.get(m, m) for m in selected] == modules(control), 'Changed module extraction order')
    require(not (stage / 'lib386/dos/clib3r.lib').exists(), 'Unexpected staged CLIB3R')
    base = objects(control)
    actual = objects(stage)
    require(len(base) == 222 and actual.keys() - base.keys() ==
            {name for entries in CRT.values() for name, _ in entries}
            and base.items() <= actual.items(), 'Changed shared objects')
    require((stage / 'group.exe').read_bytes() == (control / 'group.exe').read_bytes(),
            'Changed LE image after replacing CLIB3R')
    return actual


def objects(stage):
    paths = [p for p in stage.iterdir() if p.suffix.lower() == '.obj']
    return {p.stem.lower(): sha256(p.read_bytes()).hexdigest() for p in paths}


def candidates(rekit, image, files, *options, linked=False):
    info = report(rekit, 'omf-candidates', image, *files, '--segment', '_TEXT', *options)
    require(info['image_sha256'] == (IMAGE if linked else DEMO) and info['base'] == 0x10000,
            'Wrong image or CODE base')
    require(not info['correlations']['conflicts'] and not info['correlations']['competing_starts'],
            'Ambiguous placements or providers')
    if linked:
        proof = info['wlink_map']
        require(not proof['diagnostics'] and not proof['unsupported_inputs'] and
                (proof['supported_placements'], proof['public_names'], proof['referenced_names']) ==
                (25, 93, 500), 'Changed WLINK coverage')
    else:
        proof = info['provider_comparison']
        require(proof['equal'] and proof['control_sha256'] == IMAGE, 'Changed external providers')
    result = []
    for source in info['inputs']:
        require(not source['skipped'], 'Skipped input')
        for match in source['matches']:
            pos, = match['placements']
            require(not linked or pos['wlink']['supported'], 'Unconfirmed WLINK placement')
        result.append(source['matches'])
    return result


def selections(stage, rekit, demo):
    image = stage / 'group.exe'
    core, menu = stage / 'gamecore.lib', stage / 'menus.lib'
    direct = [stage / (name + '.obj') for name in menus.DIRECT]
    # WLINK follows nested response files. Expand the two includes for
    # rekit's alias reader only, without writing to the build directory.
    response = (stage / 'group.rsp').read_text(encoding='ascii')
    for name in ('initord.rsp', 'rtlink.rsp'):
        require(response.count('@' + name) == 1, f'Missing or repeated {name}')
        response = response.replace('@' + name, (stage / name).read_text(encoding='ascii').strip())
    require('@' not in response, 'Unexpected response include')
    with TemporaryDirectory() as temp:
        aliases = Path(temp) / 'flat.rsp'
        aliases.write_text(response, encoding='ascii')
        linked, archive, *loose = candidates(
            rekit, image, (core, menu, *direct), '--wlink-map', stage / 'group.map',
            '--wlink-aliases', aliases, '--require-clean-map', linked=True)
    compare = ('--compare-providers', image)
    original, *old = candidates(rekit, demo, (core, *direct), *compare)
    rest, = candidates(rekit, demo, (menu,), '--members', '2,3,4,5,6,7,8', *compare)
    for name, first, second in zip(game.UNITS, original, linked, strict=True):
        require(first['placements'][0]['address'] == second['placements'][0]['address'],
                f'Moved startup member {name}')
        yield name, first, second, 0, None
    for name, (first,), (second,) in zip(menus.DIRECT, old, loose, strict=True):
        yield name, first, second, 0, menus.DIRECT[name]
    for name, first, second in zip(list(menus.UNITS)[1:], rest, archive[1:], strict=True):
        yield name, first, second, 0, menus.UNITS[name]
    # The intro and private renderer still lack a complete literal match.
    for name, spec in menus.PROVEN.items():
        (first,), = candidates(rekit, demo, (stage / 'menuunit.obj',),
                               '--public', name, '--through-public', menus.ENDS[name][0], *compare)
        start = spec[-1] - menus.UNITS['menuunit'][-1]
        yield name, first, archive[0], start, spec


def field(row, start):
    return (row['site'] - start, row['relative'], row['frame'], row['target'],
            row['addend'], row['object'])


def direct_call(code, operand, target):
    index = operand - 0x10000
    require(0 < index <= len(code) - 4 and code[index - 1] == 0xe8 and
            operand + 4 + unpack_from('<i', code, index)[0] == target,
            f'Unexpected direct call at {operand - 1:#x}')


def verify_regions(regions, demo_code, linked_code):
    """Compare ordered fields and alias groups even across separate public selections."""
    before, after, symbols = {}, {}, {}
    sites = []
    total = 0
    for name, first, second, slide, spec in regions:
        a, = first['placements']
        b, = second['placements']
        size = first['segment']['size']
        total += size
        if spec:
            relative = sum(t['relative'] for t in a['bindings'])
            publics = sum(p['segment'] == 1 for p in first['publics'])
            require((size, publics, len(a['bindings']) - relative, relative, a['address']) == spec,
                    f'Changed original scope in {name}')
        if name in menus.PROVEN:
            scope = first['segment']['public_scope']
            require((scope['start'], scope['end'], scope['segment_size']) ==
                    (slide, slide + size, menus.UNITS['menuunit'][0]), f'Wrong menu slice {name}')
        else:
            require(first['segment'] == second['segment'] and first['publics'] == second['publics'],
                    f'Changed scope in {name}')
        selected = [row for row in b['bindings'] if slide <= row['site'] < slide + size]
        require([field(r, 0) for r in a['bindings']] == [field(r, slide) for r in selected],
                f'Changed ordered fields in {name}')
        menus.add_providers(before, a)
        menus.add_providers(after, {'bindings': selected})
        for pub in first['publics']:
            if pub['segment'] == 1 and not pub['local']:
                pair = a['address'] + pub['offset'], b['address'] + slide + pub['offset']
                require(symbols.setdefault(pub['name'], pair) == pair, 'Conflicting public')
        if name == 'trim_and_uppercase_':
            # Check the call to this boundary without crediting any renderer bytes.
            boundary, = [p['offset'] for p in second['publics'] if p['name'] == 'show_intro_']
            require(boundary == size, 'Changed intro boundary')
            symbols['show_intro_'] = a['address'] + size, b['address'] + size
        for x, y in zip(a['bindings'], selected, strict=True):
            sites.append((x, y, a['address'] + x['site'], b['address'] + y['site']))

    groups = menus.provider_groups(before)
    require(menus.provider_groups(after) == groups, 'Split or merged external providers')
    require((len(regions), total, len(sites), len(before), len(groups)) == (26, 16741, 1394, 492, 447),
            'Unexpected combined coverage')
    calls, moved = set(), set()
    for x, y, old, new in sites:
        name = x['target'].get('external')
        if x['relative'] and name in symbols:
            first, second = symbols[name]
            require(x['object'] == 1 and (0x10000 + x['offset'], 0x10000 + y['offset']) == (first, second),
                    f'Wrong call to {name}')
            direct_call(demo_code, old, first)
            direct_call(linked_code, new, second)
            require(old not in calls and new not in moved, 'Repeated call site')
            calls.add(old)
            moved.add(new)
    require(len(calls) == 101, 'Missing direct calls')
    return dict(regions=len(regions), bytes=total, fields=len(sites), external_names=len(before),
                providers=len(groups), direct_calls=len(calls))


def verify(stage, rekit, demo, control, repeat=None):
    require(not stage.samefile(control), 'Expected a separate CLIB3R build')
    image = stage / 'group.exe'
    le = report(rekit, 'le-summary', image)
    require(le['sha256'] == IMAGE and not le['issues'] and
            (le['records'], le['unique_sites'], le['cross_page_sites']) == (4594, 4592, 2),
            'Changed group link or fixups')
    compiled = check_sources(stage, rekit, control)
    game.verify(stage, rekit, demo=demo)
    batch_scopes(rekit, stage / 'menus.lib', menus.UNITS, direct=menus.DIRECT)
    regions = list(selections(stage, rekit, demo))
    start = report(rekit, 'le-summary', demo)['layout']['data_pages_offset']
    result = verify_regions(regions, demo.read_bytes()[start:], image.read_bytes()[le['layout']['data_pages_offset']:])
    data = verify_data(stage, rekit, demo, modules(stage))
    if repeat:
        require(not stage.samefile(repeat), 'Repeat requires a separate stage')
        require(compiled == check_sources(repeat, rekit, control) and modules(stage) == modules(repeat),
                'Changed objects or providers on repeat')
    return dict(sha256=IMAGE, objects=len(compiled), modules=len(modules(stage)), records=le['records'],
                demo=result, data=data, repeat=bool(repeat))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path, help='Startup with -WithMenus and -Watcom95')
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--control', type=Path, required=True, help='Same link without -Watcom95')
    parser.add_argument('--repeat', type=Path, help='Second fresh build including -Watcom95')
    args = parser.parse_args()
    print(json.dumps(verify(args.stage, args.rekit, args.reference, args.control, args.repeat), indent=2))
