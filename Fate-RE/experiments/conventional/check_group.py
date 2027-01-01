"""Verify the joint DOS startup, menus, audio, networking and board update link against the demo and a CLIB3R build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from
from tempfile import TemporaryDirectory

import check_front as front
import check_gamecore as game
import check_hmi as hmi
import check_menus as menus
import check_netlink as net
import check_pcm as pcm
import check_syncplay as sync
import check_updates as updates
from check_storage import data_scopes
from startup_bindings import stored_data
from check_group_order import verify_data
from check_library import batch_scopes
from check_runtime_state import check_archive
from verify import DEMO, report, require


IMAGE = '9ae60f21fa81d9117484e712a808c83073e2257197aedbfdd62eb69a0f5ad6ad'
# Cross-library calls include references to the two public slices
# of menuunit. Their providers must agree across separate scans.
CALL_ALIASES = {
    'activatehitag_': 'dispatch_hit_event_',
    'handle_board_sector_event_': 'trigger_crusher_on_entry_',
    'testneighborsectors_': 'sectors_share_portal_',
    'update_board_environment_': 'tagcode_',
    'warpsprite_': 'teleport_sprite_',
    'disable_interrupts_': '_disable_',
    'enable_interrupts_': '_enable_',
    'classify_sector_hit_': 'is_crush_sector_',
    'do_animations_': 'doanimations_',
    'set_sprite_motion_': 'move_sprite_',
    'draw_number_text_': 'draw_small_tile_text_',
    'melee_sound_': 'play_sound_',
    'simulate_network_interrupt_': 'simulateint_',
    'send_ready_packet_': 'sendpacket_',
    'send_packet_': 'sendpacket_',
    'melee_distance_': 'ksqrt_',
    'dispatch_command_': 'dispatch_main_menu_',
    'reset_mouse_driver_': 'initialize_mouse_',
    'audio_set_volume_': 'set_sample_field_2c_',
    'audio_set_pan_': 'set_sample_field_44_',
}
# WLIB order and physical CLIB3R 10.0a ordinals.
EXTRA = (('open', 324), ('read', 330), ('close', 310), ('write', 337), ('flushall', 147),
         ('strupr', 130), ('accss', 339), ('fmemcpy', 244), ('d_getvec', 59), ('d_setvec', 61), ('umaskval', 334))
FRONT = (('vsprintf', 132), ('outp', 280), ('atoi', 363), ('memmove', 253), ('getch', 372),
         ('strstr', 128), ('strtok', 129), ('segread', 285), ('intx386', 279), ('int386', 277),
         ('istable', 387), ('bits', 80), ('intxa386', 4))
NET = (('disable', 270), ('enable', 271), ('min', 267), ('filelen', 317), ('inp', 274))
SLOT = (('fopen', 148), ('fread', 154), ('fwrite', 159), ('fseek', 156),
        ('fgetc', 142), ('qread', 328), ('gtche', 373), ('tolower', 390))
CRT = {'rtslot': SLOT, 'rtcat': (('strcat', 108),), 'rtextra': EXTRA, 'rtfront': FRONT, 'rtnet': NET}
# The joint trial uses the CRT printf object and excludes the standalone formatter.
NETWORK = {name: spec for name, spec in net.UNITS.items() if name != 'rtprint'}
# The menu trial links audset directly. Here front.lib already supplies it.
SLOT_CODE = {k: updates.DIRECT[k] for k in (
    'boardent', 'animstep', 'anim', 'loadslot', 'saveslot', 'crushers', 'flatsp', 'crushvw')}
BOARD_CODE = {k: updates.DIRECT[k] for k in (
    'krand', 'clbox', 'inside', 'updsect', 'sprlists', 'gamekeys',
    'spawnpos', 'telepdst', 'telepspr', 'ripinit', 'ripflow')}
DIRECT = {k: v for k, v in menus.DIRECT.items() if k != 'audset'} | front.DIRECT | hmi.SERVICE | sync.UNITS | SLOT_CODE | BOARD_CODE
VENDOR = 'C:\\lib386\\dos\\'
FONTS = [VENDOR + f'graph.lib({name})' for name in ('std', 'font8x8', 'hercfont')]


def modules(stage):
    text = (stage / 'group.map').read_text(encoding='ascii')
    rows = re.findall(r'^Module: (.+)', text, re.M)
    require(len(rows) == len(set(rows)) == 345, 'Missing or repeated WLINK modules')
    return rows


def check_sources(stage, rekit, control):
    """Hold all other link inputs fixed when replacing the 38 CRT providers."""
    names = {}
    for lib, entries in CRT.items():
        members = [(name, ordinal, None) for name, ordinal in entries]
        check_archive(stage, rekit, None, control / 'lib386/dos/clib3r.lib',
                      library_name=lib + '.lib', members=members, wasm=('intxa386',))
        for name, _ in entries:
            names[f'{lib}.lib({name})'] = VENDOR + f'clib3r.lib({name})'
    selected = modules(stage)
    require([m for m in selected if ':' in m.split('(')[0]] == FONTS and names.keys() <= set(selected),
            'Unexpected vendor library or missing source-built runtime provider')
    require([names.get(m, m) for m in selected] == modules(control), 'Changed module extraction order')
    require(not (stage / 'lib386/dos/clib3r.lib').exists(), 'Unexpected staged CLIB3R')
    base = objects(control)
    actual = objects(stage)
    require(len(base) == 304 and actual.keys() - base.keys() ==
            {name for entries in CRT.values() for name, _ in entries}
            and base.items() <= actual.items(), 'Changed shared objects')
    require((stage / 'group.exe').read_bytes() == (control / 'group.exe').read_bytes(),
            'Changed LE image after replacing CLIB3R')
    return actual


def objects(stage):
    paths = [p for p in stage.iterdir() if p.suffix.lower() == '.obj']
    return {p.stem.lower(): sha256(p.read_bytes()).hexdigest() for p in paths}


def candidates(rekit, image, files, *options, linked=False, network=False):
    if network:
        # The two jumps in the engine heap wrapper have only two literal bytes.
        options += ('--peer-code', '--min-literal-bytes', '2')
    info = report(rekit, 'omf-candidates', image, *files, '--segment', '_TEXT', *options)
    require(info['image_sha256'] == (IMAGE if linked else DEMO) and info['base'] == 0x10000,
            'Wrong image or CODE base')
    require(not info['correlations']['conflicts'] and not info['correlations']['competing_starts'],
            'Ambiguous placements or providers')
    if linked:
        proof = info['wlink_map']
        require(not proof['diagnostics'] and not proof['unsupported_inputs'] and
                (proof['supported_placements'], proof['public_names'], proof['referenced_names']) ==
                (112, 556, 1667), 'Changed WLINK coverage')
    else:
        proof = info['provider_comparison']
        require(proof['equal'] and proof['control_sha256'] == IMAGE, 'Changed external providers')
    if network:
        net.check_heap(info, not linked, linked_rejections=4, cache_member=3)
    result = []
    for source in info['inputs']:
        require(not source['skipped'], 'Skipped input')
        for match in source['matches']:
            pos, = match['placements']
            require(not linked or pos['wlink']['supported'], 'Unconfirmed WLINK placement')
        result.append(source['matches'])
    return result


def network_regions(stage, rekit, demo, before, after):
    # WLINK places the two heap wrappers directly after the network archive.
    # In the demo they sit at 0x4478c, beyond the consecutive archive run.
    def units(matches):
        members, (formatter,), (heap,) = matches
        return dict(zip((*net.UNITS, *net.DIRECT), (formatter, *members, heap), strict=True))

    def inspect(image, matches, original):
        positions, fields = {}, {}
        offset = None
        for name, match in matches.items():
            pos, = match['placements']
            if not original or name != 'engheap':
                require(offset is None or pos['address'] == offset, f'Gap before {name}')
            positions[name] = pos['address']
            fields[name] = pos['bindings']
            offset = pos['address'] + match['segment']['size']
        destinations, fileoffs = net.inspect_fields(positions, fields)
        net.check_storage(rekit, stage, image, fileoffs, original, None, name='group')
        return destinations

    old, new = units(before), units(after)
    targets = inspect(demo, old, True)
    require(len(targets) == 76 and sum(key[2] for key in targets) == 62
            and targets == inspect(stage / 'group.exe', new, False), 'Changed network calls or tables')
    for name, spec in {**net.UNITS, **net.DIRECT}.items():
        yield name, old[name], new[name], 0, spec


def selections(stage, rekit, demo):
    image = stage / 'group.exe'
    core, menu = stage / 'gamecore.lib', stage / 'menus.lib'
    libraries = (stage / 'front.lib', stage / 'hmi.lib', stage / 'pcm.lib', stage / 'updates.lib')
    direct = [stage / (name + '.obj') for name in DIRECT]
    network = (stage / 'netgame.lib', stage / 'printf.obj', stage / 'engheap.obj')
    # WLINK follows nested response files. Expand the four includes for
    # rekit's alias reader only, without writing to the build directory.
    response = (stage / 'group.rsp').read_text(encoding='ascii')
    for name in ('initord.rsp', 'rtlink.rsp', 'netbind.rsp', 'syncall.rsp'):
        require(response.count('@' + name) == 1, f'Missing or repeated {name}')
        response = response.replace('@' + name, (stage / name).read_text(encoding='ascii').strip())
    require('@' not in response, 'Unexpected response include')
    with TemporaryDirectory() as temp:
        aliases = Path(temp) / 'flat.rsp'
        aliases.write_text(response, encoding='ascii')
        current = candidates(
            rekit, image, (*network, core, menu, *libraries, *direct), '--wlink-map', stage / 'group.map',
            '--wlink-aliases', aliases, '--require-clean-map', linked=True, network=True)
        linked, archive, front_link, hmi_link, pcm_link, board_link, *loose = current[3:]
    compare = ('--compare-providers', image)
    prior = candidates(rekit, demo, (*network, core, *libraries, *direct), *compare, network=True)
    original, front_old, hmi_old, pcm_old, board_old, *old = prior[3:]
    yield from network_regions(stage, rekit, demo, prior[:3], current[:3])
    rest, = candidates(rekit, demo, (menu,), '--members', '2,3,4,5,6,7,8', *compare)
    for name, first, second in zip(game.UNITS, original, linked, strict=True):
        require(first['placements'][0]['address'] == second['placements'][0]['address'],
                f'Moved startup member {name}')
        yield name, first, second, 0, None
    for units, prior, current in ((front.UNITS, front_old, front_link), (hmi.UNITS, hmi_old, hmi_link),
                                  (pcm.UNITS, pcm_old, pcm_link), (updates.UNITS, board_old, board_link)):
        for name, first, second in zip(units, prior, current, strict=True):
            if name in pcm.UNITS:
                pcm.check_bindings(name, first['placements'][0], True)
                pcm.check_bindings(name, second['placements'][0], False)
            yield name, first, second, 0, units[name]
    for name, (first,), (second,) in zip(DIRECT, old, loose, strict=True):
        yield name, first, second, 0, DIRECT[name]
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


# The crusher defaults are all zero. Use the real public addresses to
# locate the complete contribution in each image.
SLOT_DATA = {'svtext': (0x5dc, 63), 'crshtext': (0x1368, 992), 'crshdef': (0x13bb0, 16),
             'framedat': (0x127f4, 1076)}
SLOT_SCOPE = '1d255bdffa96442f811ec17da5b0b0c3d8f870ef292bc9c890363da9a88358f3'
CRT_ENTRIES = {
    'fopen_': 0x605a2, 'fread_': 0x60638, 'fwrite_': 0x60944,
    '__GETDS': 0x601d4, 'sprintf_': 0x601f3, 'strlen_': 0x60381,
    '_dos_getvect_': 0x603a8, '_disable_': 0x603dc, '_dos_setvect_': 0x603de, '_enable_': 0x60409,
}
SPRITE_EXIT = 'shared_graphics_epilogue_'


def slot_providers(stage, rekit, demo):
    """Pair the initialized save, crusher and board fields with their OMF and WLINK storage."""
    text = (stage / 'group.map').read_text(encoding='ascii')
    addresses = {}
    for obj, offset, symbol in re.findall(r'^000([12]):([a-fA-F0-9]{8})[*+ ]+(\S+)\s*$', text, re.M):
        addresses.setdefault(symbol, []).append((int(obj), int(offset, 16)))
    scopes = data_scopes(stage, rekit, None, SLOT_DATA, SLOT_SCOPE, unique_nonempty=True)
    old = stored_data(demo.read_bytes())
    new = stored_data((stage / 'group.exe').read_bytes())
    providers = {}
    for (origin, size), scope in zip(SLOT_DATA.values(), scopes, strict=True):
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
            if name != '_crush_view_reserved':
                providers[name] = ((2, origin + delta), (2, address))
        base, = bases
        chunk = old[origin:origin + size]
        require(len(chunk) == size and chunk == new[base:base + size] and
                sha256(chunk).hexdigest() == scope['segment_sha256'] and not scope['fields'],
                'Changed slot, crusher or frame literals')
    for name, entry in {**CRT_ENTRIES, SPRITE_EXIT: 0x4abbf}.items():
        (obj, address), = addresses[name]
        require(obj == 1, f'Wrong CODE provider for {name}')
        providers[name] = ((1, entry - 0x10000), (1, address))
    return providers


def check_slot_bindings(providers, before, after, symbols):
    """All 42 DATA symbols and 11 CODE entries must use the named providers."""
    for name, (a, b) in providers.items():
        require((before.get(name), after.get(name)) == (a, b), f'Wrong slot provider for {name}')
        if name in CRT_ENTRIES:
            require(name not in symbols, f'Shadowed CRT provider {name}')
            symbols[name] = (0x10000 + a[1], 0x10000 + b[1])


def check_board_edges(sites, keyboard, exits, demo_code, linked_code):
    """Check the IRQ1 address load and the nine jumps to the common sprite return."""
    counts = {'keyboard_interrupt_': 0, SPRITE_EXIT: 0}
    visited = set(), set()
    for x, y, old, new in sites:
        name = x['target'].get('external')
        if name not in counts:
            continue
        counts[name] += 1
        for i, (field, address, code) in enumerate(((x, old, demo_code), (y, new, linked_code))):
            require(address not in visited[i] and field['target'].get('external') == name,
                    f'Repeated or redirected board transfer for {name}')
            visited[i].add(address)
            site = address - 0x10000
            require(0 < site <= len(code) - 4 and field['object'] == 1 and field['addend'] == 0,
                    f'Invalid site for {name}')
            if name == SPRITE_EXIT:
                dest = exits[i][1]
                require(field['relative'] and field['offset'] == dest and code[site - 1] == 0xe9
                        and site + 4 + unpack_from('<i', code, site)[0] == dest
                        and code[dest:dest+6] == bytes.fromhex('5f5e5a595bc3'), 'Changed sprite return')
            else:
                dest = keyboard[i] - 0x10000
                require(not field['relative'] and field['offset'] == dest and code[site - 1] == 0xbb
                        and unpack_from('<I', code, site)[0] == dest, 'Changed IRQ1 handler')
    require(counts == {'keyboard_interrupt_': 1, SPRITE_EXIT: 9}, 'Missing board transfers')


def verify_regions(regions, demo_code, linked_code, providers):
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
    require((len(regions), total, len(sites), len(before), len(groups)) == (113, 111707, 7586, 1660, 1479),
            'Unexpected combined coverage')
    check_slot_bindings(providers, before, after, symbols)
    require(CALL_ALIASES.keys() <= before.keys() and CALL_ALIASES.keys().isdisjoint(symbols)
            and all(n in symbols for n in CALL_ALIASES.values()), 'Missing or shadowed call alias')
    check_board_edges(sites, symbols['keyboard_interrupt_'], providers[SPRITE_EXIT], demo_code, linked_code)
    calls, aliases = verify_calls(sites, symbols, demo_code, linked_code)
    require(calls == 1037 and aliases == CALL_ALIASES.keys(), 'Missing direct calls')
    return dict(regions=len(regions), bytes=total, fields=len(sites), external_names=len(before),
                providers=len(groups), direct_calls=calls)


def verify_calls(sites, symbols, demo_code, linked_code):
    """Compare both instructions with their defining publics, including aliased entries."""
    calls, moved, aliases = set(), set(), set()
    for x, y, old, new in sites:
        name = x['target'].get('external')
        if x['relative'] and name in CALL_ALIASES:
            aliases.add(name)
            name = CALL_ALIASES[name]
        if x['relative'] and name in symbols:
            first, second = symbols[name]
            require(x['object'] == y['object'] == 1 and
                    (0x10000 + x['offset'], 0x10000 + y['offset']) == (first, second),
                    f'Wrong call to {name}')
            direct_call(demo_code, old, first)
            direct_call(linked_code, new, second)
            require(old not in calls and new not in moved, 'Repeated call site')
            calls.add(old)
            moved.add(new)
    return len(calls), aliases


def verify(stage, rekit, demo, control, repeat=None):
    require(not stage.samefile(control), 'Expected a separate CLIB3R build')
    image = stage / 'group.exe'
    le = report(rekit, 'le-summary', image)
    require(le['sha256'] == IMAGE and not le['issues'] and
            (le['records'], le['unique_sites'], le['cross_page_sites']) == (8426, 8422, 4),
            'Changed group link or fixups')
    compiled = check_sources(stage, rekit, control)
    game.verify(stage, rekit, demo=demo)
    batch_scopes(rekit, stage / 'menus.lib', menus.UNITS, direct=menus.DIRECT)
    batch_scopes(rekit, stage / 'front.lib', front.UNITS, direct=front.DIRECT)
    hmi.check_objects(stage, rekit, None)
    batch_scopes(rekit, stage / 'netgame.lib', NETWORK, direct=('printf', 'engheap', *sync.UNITS, *SLOT_CODE))
    batch_scopes(rekit, stage / 'updates.lib', updates.UNITS, direct=BOARD_CODE)
    net.shared_returns(rekit, stage / 'netgame.lib', packet_member=10)
    regions = list(selections(stage, rekit, demo))
    start = report(rekit, 'le-summary', demo)['layout']['data_pages_offset']
    result = verify_regions(regions, demo.read_bytes()[start:], image.read_bytes()[le['layout']['data_pages_offset']:],
                            slot_providers(stage, rekit, demo))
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
