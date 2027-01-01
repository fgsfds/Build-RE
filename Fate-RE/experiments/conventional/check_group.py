"""Verify the joint DOS startup, menus, audio, networking and engine link against the demo and a CLIB3R build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from

import check_defaults as defaults
import check_front as front
import check_group_engine as engine
import check_render as render
import check_gamecore as game
import check_hmi as hmi
import check_menus as menus
import check_netlink as net
import check_pcm as pcm
import check_syncplay as sync
import check_updates as updates
from check_storage import data_scopes
from startup_bindings import stored_data
from check_group_calls import check_transfers, code_map, direct_branch
from check_group_order import check_fonts, verify_data
from check_group_layout import group_aliases, verify_layout
from check_group_input import INTRO, check_intro, controls as input_controls
from check_library import batch_scopes
from check_runtime_state import check_archive
from verify import DEMO, report, require


IMAGE = '029b1d3058f671f9c55d1b02b210736b3fe260adcbc0fe89680227496067682e'
# WLIB order and physical CLIB3R 10.0a ordinals.
EXTRA = (('open', 324), ('read', 330), ('close', 310), ('write', 337), ('flushall', 147),
         ('strupr', 130), ('accss', 339), ('fmemcpy', 244), ('d_getvec', 59), ('d_setvec', 61), ('umaskval', 334))
FRONT = (('vsprintf', 132), ('outp', 280), ('atoi', 363), ('memmove', 253), ('getch', 372),
         ('strstr', 128), ('strtok', 129), ('segread', 285), ('intx386', 279), ('int386', 277),
         ('istable', 387), ('bits', 80), ('intxa386', 4))
NET = (('disable', 270), ('enable', 271), ('min', 267), ('filelen', 317), ('inp', 274))
SLOT = (('fopen', 148), ('fread', 154), ('fwrite', 159), ('fseek', 156),
        ('fgetc', 142), ('qread', 328), ('gtche', 373), ('tolower', 390))
DRAW_CRT = (('strncpy', 120), ('strncmp', 119), ('div', 262), ('outpw', 281))
CRT = {'rtdraw': DRAW_CRT, 'rtslot': SLOT, 'rtcat': (('strcat', 108),), 'rtextra': EXTRA, 'rtfront': FRONT, 'rtnet': NET}
# The renderer starts at the two DPMI wrappers following the network archive.
NETWORK = {name: spec for name, spec in net.UNITS.items() if name not in ('rtprint', 'dpmirm', 'dpmifar')}
FRONT_CODE = {k: v for k, v in front.DIRECT.items() if k not in ('ksqrt', 'getangle', 'mouse')}
# The menu trial links audset directly. Here front.lib already supplies it.
SLOT_CODE = {k: updates.DIRECT[k] for k in (
    'boardent', 'animstep', 'anim', 'loadslot', 'saveslot', 'crushers', 'flatsp', 'crushvw')}
BOARD_CODE = {k: updates.DIRECT[k] for k in (
    'gamekeys',
    'spawnpos', 'telepdst', 'telepspr', 'ripinit', 'ripflow')}
DIRECT = {k: v for k, v in menus.DIRECT.items() if k != 'audset'}
DIRECT.update(FRONT_CODE | sync.UNITS | SLOT_CODE | BOARD_CODE | engine.DRAW)
DIRECT['keyinput'] = DIRECT.pop('inp100')
DIRECT['whasm'] = DIRECT.pop('vgapal')
DIRECT['mixirq'] = hmi.SERVICE['mixserv']
DIRECT.update(hmi.UNITS)
DIRECT.update(boardact=(737, 2, 46, 8, 0x26749),
              actinit=defaults.UNITS['actinit'], initseq=defaults.UNITS['initseq'])
VENDOR = 'C:\\lib386\\dos\\'


def modules(stage):
    text = (stage / 'group.map').read_text(encoding='ascii')
    rows = re.findall(r'^Module: (.+)', text, re.M)
    require(len(rows) == len(set(rows)) == 369, 'Missing or repeated WLINK modules')
    return rows


def check_sources(stage, rekit, control):
    """Hold all other link inputs fixed when replacing the 42 CRT providers."""
    crt = control / 'lib386/dos/clib3r.lib'
    vendor = report(rekit, 'relocs', crt, '--members')
    selected = modules(stage)
    require(all(':' not in m.split('(')[0] for m in selected), 'Unexpected vendor library')
    require(not (stage / 'lib386/dos/clib3r.lib').exists(), 'Unexpected staged CLIB3R')
    check_fonts(stage, rekit, selected)
    base = objects(control)
    actual = objects(stage)
    names, extracted = {}, set()
    for lib, entries in CRT.items():
        members = [(name, ordinal, None) for name, ordinal in entries]
        check_archive(stage, rekit, None, crt, library_name=lib + '.lib',
                      members=members, wasm=('intxa386',))
        for name, ordinal in entries:
            module = f'{lib}.lib({name})'
            if module in selected:
                names[module] = VENDOR + f'clib3r.lib({name})'
            else:
                # The vendor control extracts each interleaved member
                # verbatim. Enforce its original archive ordinal and hash.
                row = vendor[ordinal - 1]
                require(row['name'] == name and row['sha256'] == base.get(name)
                        and f'{name}.obj({name})' in selected, f'Incorrect CRT control for {name}')
                extracted.add(name)
    require(len(extracted) == 41 and len(names) == 1 and
            [names.get(m, m) for m in selected] == modules(control), 'Changed module extraction order')
    shared = {name: value for name, value in base.items() if name not in extracted}
    compiled = {name for entries in CRT.values() for name, _ in entries}
    require(len(shared) == 364 and actual.keys() - shared.keys() == compiled
            and shared.items() <= actual.items(), 'Changed shared objects')
    require((stage / 'group.exe').read_bytes() == (control / 'group.exe').read_bytes(),
            'Changed LE image after replacing CLIB3R')
    return actual


def objects(stage):
    paths = [p for p in stage.iterdir() if p.suffix.lower() == '.obj']
    return {p.stem.lower(): sha256(p.read_bytes()).hexdigest() for p in paths}


def candidates(rekit, image, files, *options, linked=False):
    segments = ('--segment', '_TEXT') if '--public' in options else ('--all-code',)
    info = report(rekit, 'omf-candidates', image, *files, *segments, *options)
    require(info['image_sha256'] == (IMAGE if linked else DEMO) and info['base'] == 0x10000,
            'Wrong image or CODE base')
    require(not info['correlations']['conflicts'] and not info['correlations']['competing_starts'],
            'Ambiguous placements or providers')
    if linked:
        proof = info['wlink_map']
        require(not proof['diagnostics'] and not proof['unsupported_inputs'] and
                (proof['supported_placements'], proof['public_names'], proof['referenced_names']) ==
                (106, 713, 2108), 'Changed WLINK coverage')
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


def check_network(stage, rekit, demo, regions, symbols, sites):
    """Join the network archive to the DPMI calls and heap wrappers in fulleng.obj."""
    def inspect(image, index):
        positions, fields = {}, {}
        cursor = None
        network = {'rtprint': net.UNITS['rtprint'], **NETWORK}
        for unit, old, new, _, _ in regions:
            if unit in network:
                pos, = (old, new)[index]['placements']
                positions[unit] = pos['address']
                fields[unit] = pos['bindings']
        for unit in ('dpmirm', 'dpmifar', 'engheap'):
            address, size, _, names = render.PARTS[unit]
            base = positions[unit] = symbols[names[0]][index]
            fields[unit] = [dict(row[index], site=row[index + 2] - base) for row in sites
                            if address <= row[2] < address + size]
        for name, spec in net.UNITS.items():
            require(cursor is None or positions[name] == cursor, f'Gap before {name}')
            cursor = positions[name] + spec[0]
        destinations, fileoffs = net.inspect_fields(positions, fields)
        net.check_storage(rekit, stage, image, fileoffs, index == 0, None, name='group')
        return destinations

    targets = inspect(demo, 0)
    require(len(targets) == 76 and sum(key[2] for key in targets) == 62
            and targets == inspect(stage / 'group.exe', 1), 'Changed network calls or tables')


def selections(stage, rekit, demo):
    image = stage / 'group.exe'
    core, menu = stage / 'gamecore.lib', stage / 'menus.lib'
    libraries = (stage / 'front.lib', *(stage / (k + '.obj') for k in pcm.UNITS), stage / 'updates.lib')
    # The joint link places the raster in its own paragraph-aligned segment.
    direct = [stage / ('graster.obj' if name == 'raster' else name + '.obj') for name in DIRECT]
    network = (stage / 'netgame.lib', stage / 'printf.obj')
    with group_aliases(stage) as aliases:
        current = candidates(
            rekit, image, (*network, core, menu, *libraries, *direct),
            '--wlink-map', stage / 'group.map',
            '--wlink-aliases', aliases, '--require-clean-map', linked=True)
    compare = ('--compare-providers', image)
    prior = candidates(rekit, demo, (*network, core, *libraries, *direct), *compare)
    return list(paired_regions(rekit, demo, menu, compare, prior, current))


def paired_regions(rekit, demo, menu, compare, prior, current):
    original, front_old, (in_old,), (out_old,), board_old, *old = prior[2:]
    pcm_old = [in_old, out_old]
    linked, archive, front_link, (in_new,), (out_new,), board_link, *loose = current[2:]
    pcm_link = [in_new, out_new]
    yield 'rtprint', prior[1][0], current[1][0], 0, net.UNITS['rtprint']
    for name, a, b in zip(NETWORK, prior[0], current[0], strict=True):
        yield name, a, b, 0, NETWORK[name]
    rest, = candidates(rekit, demo, (menu,), '--members', '2,3,4,5,6,7,8', *compare)
    for name, first, second in zip(game.UNITS, original, linked, strict=True):
        require(first['placements'][0]['address'] == second['placements'][0]['address'],
                f'Moved startup member {name}')
        yield name, first, second, 0, None
    for units, old_units, new_units in (
            (front.UNITS, front_old, front_link),
            (pcm.UNITS, pcm_old, pcm_link), (updates.UNITS, board_old, board_link)):
        for name, first, second in zip(units, old_units, new_units, strict=True):
            if name in pcm.UNITS:
                pcm.check_bindings(name, first['placements'][0], True)
                pcm.check_bindings(name, second['placements'][0], False)
            yield name, first, second, 0, units[name]
    for name, (first,), (second,) in zip(DIRECT, old, loose, strict=True):
        if name in ('actinit', 'initseq'):
            defaults.check_startup(name, first['placements'][0], True)
            defaults.check_startup(name, second['placements'][0], False)
        yield name, first, second, 0, DIRECT[name]
    for name, first, second in zip(list(menus.UNITS)[1:], rest, archive[1:], strict=True):
        yield name, first, second, 0, menus.UNITS[name]
    # A standalone control separates the intro from the renderer table
    # that shares its public span in the full archive.
    (intro,), = candidates(rekit, demo, (menu.parent / 'showintr.obj',), *compare)
    yield 'show_intro_', intro, archive[0], INTRO[-1] - menus.UNITS['menuunit'][-1], INTRO
    for name, spec in menus.PROVEN.items():
        (first,), = candidates(rekit, demo, (menu.parent / 'menuunit.obj',),
                               '--public', name, '--through-public', menus.ENDS[name][0], *compare)
        start = spec[-1] - menus.UNITS['menuunit'][-1]
        yield name, first, archive[0], start, spec


def field(row, start):
    return (row['site'] - start, row['relative'], row['frame'], row['target'],
            row['addend'], row['object'])


# The crusher defaults are all zero. Use the real public addresses to
# locate the complete contribution in each image.
SLOT_DATA = {'svtext': (0x5dc, 63), 'crshtext': (0x1368, 992), 'crshdef': (0x13bb0, 16),
             'framedat': (0x127f4, 1076), 'acttext': (0x3e0, 48)}
SLOT_SCOPE = 'cf068b05e09b94ef2a25891e339650983853a50c2bb339f160b85113fc459578'
CRT_ENTRIES = {
    'fopen_': 0x605a2, 'fread_': 0x60638, 'fwrite_': 0x60944,
    '__GETDS': 0x601d4, 'sprintf_': 0x601f3, 'strlen_': 0x60381,
    '_dos_getvect_': 0x603a8, '_disable_': 0x603dc, '_dos_setvect_': 0x603de, '_enable_': 0x60409,
}


def slot_providers(stage, rekit, demo):
    """Pair the initialized save, input, sound, crusher and board fields with their OMF and WLINK storage."""
    text = (stage / 'group.map').read_text(encoding='ascii')
    addresses = {}
    for obj, offset, symbol in re.findall(r'^000([12]):([a-fA-F0-9]{8})[*+ ]+(\S+)\s*$', text, re.M):
        addresses.setdefault(symbol, []).append((int(obj), int(offset, 16)))
    scopes = data_scopes(stage, rekit, None, SLOT_DATA, SLOT_SCOPE, unique_nonempty=True)
    scopes += data_scopes(stage, rekit, None, updates.MESSAGES, updates.MESSAGE_SIGNATURE,
                          segment='CONST', unique_nonempty=True)
    pan = {'pandefs': (0x12c28, 200)}
    scopes += data_scopes(stage, rekit, None, pan,
                          '5637d71411c8bbcde4922d3940cedde2447fd29f6cbae9ac7883d00d1532a3aa',
                          unique_nonempty=True)
    old = stored_data(demo.read_bytes())
    new = stored_data((stage / 'group.exe').read_bytes())
    providers = {}
    size, _, video = updates.MESSAGES['vidmsgs']
    spans = [*SLOT_DATA.values(), (video, size), *pan.values()]
    for (origin, size), scope in zip(spans, scopes, strict=True):
        bases = set()
        for public in scope['symbols']:
            name, delta = public['name'], public['offset']
            (obj, address), = addresses[name]
            require(obj == 2 and name not in providers, f'Wrong DATA provider for {name}')
            bases.add(address - delta)
            # The other eight frame defaults belong to board startup. Check
            # the entire object, but pair only the two referenced symbols.
            if origin == SLOT_DATA['framedat'][0] and name not in ('_weapon_animations', '_board7_trigger_sectors'):
                continue
            # The weapon and close-hit routines still live outside this link.
            if origin == pan['pandefs'][0] and (delta < 12 or delta in (21, 188)):
                continue
            if name != '_crush_view_reserved':
                providers[name] = ((2, origin + delta), (2, address))
        base, = bases
        chunk = old[origin:origin + size]
        require(len(chunk) == size and chunk == new[base:base + size] and
                sha256(chunk).hexdigest() == scope['segment_sha256'] and not scope['fields'],
                'Changed slot, crusher, frame, input or video literals')
    for name, entry in CRT_ENTRIES.items():
        (obj, address), = addresses[name]
        require(obj == 1, f'Wrong CODE provider for {name}')
        providers[name] = ((1, entry - 0x10000), (1, address))
    return providers


def check_slot_bindings(providers, before, after, symbols):
    """Check the referenced DATA and CODE names against their owners."""
    for name, (a, b) in providers.items():
        require((before.get(name), after.get(name)) == (a, b), f'Wrong slot provider for {name}')
        if name in CRT_ENTRIES:
            require(name not in symbols, f'Shadowed CRT provider {name}')
            symbols[name] = (0x10000 + a[1], 0x10000 + b[1])


def check_board_edges(sites, keyboard, branches, exits, demo_code, linked_code):
    """Check IRQ1 and all nine compiler-local jumps to the shared sprite return."""
    handlers = [row for row in sites if row[0]['target'].get('external') == 'keyboard_interrupt_']
    require(len(handlers) == 1 and len(branches) == 9, 'Missing board transfers')
    for i, code in enumerate((demo_code, linked_code)):
        field = handlers[0][i]
        site = handlers[0][i + 2] - 0x10000
        dest = keyboard[i] - 0x10000
        require(field['target'].get('external') == 'keyboard_interrupt_' and not field['relative']
                and field['object'] == 1 and not field['addend'] and field['offset'] == dest
                and 0 < site <= len(code) - 4 and code[site - 1] == 0xbb
                and unpack_from('<I', code, site)[0] == dest, 'Changed IRQ1 handler')
        target = exits[i] - 0x10000
        require(target >= 0 and code[target:target + 6] == bytes.fromhex('5f5e5a595bc3'), 'Changed sprite return')
        require(len({pair[i] for pair in branches}) == 9, 'Repeated sprite jump')
        for pair in branches:
            direct_branch(code, pair[i], exits[i], 0xe9)


def actor_rows(providers):
    # A mode byte can reach past the 501 rows into the adjacent health words.
    obj, tiles = providers['_actor_tiles']
    require(obj == 2 and providers['_startup_actor_tile_rows'] == (2, tiles)
            and providers['_actor_health'] == (2, tiles + 501 * 18),
            'Separated actor tile and health arrays')


def verify_regions(stage, regions, demo_code, linked_code, providers, rekit, demo, exercise=False):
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
            publics = sum(p['segment'] == first['segment']['segment'] for p in first['publics'])
            require((size, publics, len(a['bindings']) - relative, relative, a['address']) == spec,
                    f'Changed original scope in {name}')
        if name == 'show_intro_':
            check_intro(first, second, slide, demo_code, linked_code)
        elif name in menus.PROVEN:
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
            if pub['segment'] == first['segment']['segment'] and not pub['local']:
                pair = a['address'] + pub['offset'], b['address'] + slide + pub['offset']
                require(symbols.setdefault(pub['name'], pair) == pair, 'Conflicting public')
        for x, y in zip(a['bindings'], selected, strict=True):
            sites.append((x, y, a['address'] + x['site'], b['address'] + y['site']))

    branches, exits = engine.check_layout(stage, rekit, symbols, demo_code, linked_code)
    count = len(regions)
    check_network(stage, rekit, demo, regions, symbols, sites)
    engine.shared_palette(before)
    engine.shared_palette(after)
    engine.clip_bounds(before)
    engine.clip_bounds(after)
    groups = menus.provider_groups(before)
    require(menus.provider_groups(after) == groups, 'Split or merged external providers')
    require((count, total, len(sites), len(before), len(groups)) == (108, 281830, 18490, 2103, 1847),
            'Unexpected combined coverage')
    check_slot_bindings(providers, before, after, symbols)
    actor_rows(before)
    actor_rows(after)
    check_board_edges(sites, symbols['keyboard_interrupt_'], branches, exits, demo_code, linked_code)
    mapped = code_map((stage / 'group.map').read_text(encoding='ascii'))
    calls = check_transfers(sites, symbols, demo_code, linked_code, mapped)
    calls['host_jumps'] = calls.get('host_jumps', 0)
    if exercise:
        from group_art_cases import exercise_art
        from group_engine_cases import exercise_engine
        from group_move_cases import exercise_move
        from group_input_cases import exercise_input, exercise_intro
        require(__debug__, 'Enable assertions to exercise the linked code')
        cases = exercise_engine(demo_code, symbols, before, 0)
        require(cases == exercise_engine(linked_code, symbols, after, 1), 'Changed engine test coverage')
        calls['engine_cases_per_image'] = cases
        art = exercise_art(demo_code, symbols, before, 0)
        require(art == exercise_art(linked_code, symbols, after, 1), 'Changed ART test coverage')
        calls['art_per_image'] = art
        movement = exercise_move(demo_code, symbols, before, 0)
        require(movement == exercise_move(linked_code, symbols, after, 1), 'Changed movement test coverage')
        calls['movement_per_image'] = movement
        inputs = exercise_input(demo_code, stored_data(demo.read_bytes()), symbols, before, 0)
        data = stored_data((stage / 'group.exe').read_bytes())
        require(inputs == exercise_input(linked_code, data, symbols, after, 1), 'Changed input test coverage')
        calls['input_per_image'] = inputs
        intro = exercise_intro(demo_code, symbols, before, 0)
        require(intro == exercise_intro(linked_code, symbols, after, 1), 'Changed intro test coverage')
        calls['intro_per_image'] = intro
    return dict(regions=count, bytes=total, fields=len(sites), external_names=len(before),
                providers=len(groups), **calls)


def verify(stage, rekit, demo, control, repeat=None, *, exercise=False):
    require(not stage.samefile(control), 'Expected a separate CLIB3R build')
    image = stage / 'group.exe'
    le = report(rekit, 'le-summary', image)
    require(le['sha256'] == IMAGE and not le['issues'] and
            (le['records'], le['unique_sites'], le['cross_page_sites']) == (18770, 18762, 8),
            'Changed group link or fixups')
    compiled = check_sources(stage, rekit, control)
    game.verify(stage, rekit, demo=demo)
    batch_scopes(rekit, stage / 'menus.lib', menus.UNITS, direct=menus.DIRECT)
    batch_scopes(rekit, stage / 'front.lib', front.UNITS, direct=FRONT_CODE)
    hmi.check_objects(stage, rekit, None)
    direct = ('printf', *sync.UNITS, *SLOT_CODE, 'boardact', 'actinit', 'initseq', *engine.DRAW,
              *engine.SPLIT, 'engheap', 'rotpair', 'sprret')
    scopes = batch_scopes(rekit, stage / 'netgame.lib', NETWORK, direct=direct)
    engine.split_controls(stage, rekit, demo, scopes)
    batch_scopes(rekit, stage / 'updates.lib', updates.UNITS, direct=BOARD_CODE)
    net.shared_returns(rekit, stage / 'netgame.lib', packet_member=10)
    input_controls(stage)
    regions = selections(stage, rekit, demo)
    engine.check_drawing(stage, scopes, regions, rekit, demo)
    start = report(rekit, 'le-summary', demo)['layout']['data_pages_offset']
    original = demo.read_bytes()[start:]
    linked = image.read_bytes()[le['layout']['data_pages_offset']:]
    result = verify_regions(stage, regions, original, linked, slot_providers(stage, rekit, demo),
                            rekit, demo, exercise)
    layout, runtime = verify_layout(stage, modules(stage), rekit, demo, control, regions, original, linked, IMAGE)
    data = verify_data(stage, rekit, demo, modules(stage), layout, regions, runtime)
    if repeat:
        require(not stage.samefile(repeat), 'Repeat requires a separate stage')
        require(compiled == check_sources(repeat, rekit, control) and modules(stage) == modules(repeat),
                'Changed objects or providers on repeat')
    return dict(sha256=IMAGE, objects=len(compiled), modules=len(modules(stage)), records=le['records'],
                demo=result, layout=layout, data=data, repeat=bool(repeat))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path, help='Startup with -WithMenus and -Watcom95')
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--control', type=Path, required=True, help='Same link without -Watcom95')
    parser.add_argument('--repeat', type=Path, help='Second fresh build including -Watcom95')
    parser.add_argument('--exercise', action='store_true', help='Run isolated input and engine cases with Unicorn')
    args = parser.parse_args()
    print(json.dumps(verify(args.stage, args.rekit, args.reference, args.control, args.repeat,
                            exercise=args.exercise), indent=2))
