"""Verify the player routine across two library-free DOS/4G links."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import bind_player_vertical_pose as pose
import bind_player_activation_sections as interaction
import bind_player_weapon_sections as weapon
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_externals, read_fixups
from player_link import check_bridge, check_storage
from verify_c_leaf import parsed_leaf_object, verify_leaf_relocations

PHASES = {'pvpose': pose, 'pactiv': interaction, 'pweap': weapon}
# Demo addresses, credited sizes and absolute sites. Exclude private frames.
RANGES = [(0x2b86d, 1387, 101), (0x2bdd8, 1186, 83), (0x2c27a, 441, 40)]
LOOSE = (*PHASES, 'krand', 'labs')
OBJECTS = (*LOOSE, 'plframe', 'plworld', 'strstart')
IMAGES = {
    10832: '2026540e310cdf6f21883dc6c978cf3f9561383d8d5d2d4a9b3effcd4b6a01ba',
    11392: 'd281b0f7cc094bf636e323d79593b51bb518715ee2c00e7729ec244391751516',
}
# The two entries already have coverage. Check their calls and operands here.
HELPERS = {'krand': (0x562e5, 20, 2), 'labs': (0x602c3, 7, 0)}
START = {'pvpose': 0, 'pactiv': 1394, 'pweap': 2587, 'krand': 3029, 'labs': 3049}
ENTRY = 3056
DS = 0x80000
BASE = 0x10000
NATIVE_DS = 0x20000
BSS = 0x77500
PROGRAM = {module.PUBLICS[0]: START[name] for name, module in PHASES.items()}
PROGRAM.update(krand_=START['krand'], absolute_long_=START['labs'])


def read_frame(stage, code):
    """Check the three real CALLs, saved registers, event slot and trap boundaries."""
    obj = (stage / 'plframe.obj').read_bytes()
    segments, publics = read_object(obj)
    body = bytes(segments[1]['data'])
    world, board = read_object((stage / 'plworld.obj').read_bytes())
    split = len(segments[3]['data'])
    require(segments[3]['name'] == world[3]['name'] == '_BSS' and not world[1]['data']
            and len(body) == 62, 'Wrong player storage contributions')
    symbols = {name: pos for seg, pos, name in publics if seg == 3}
    symbols.update({name: split + pos for seg, pos, name in board if seg == 3})
    check_storage(symbols, split, split + len(world[3]['data']), [p.DATA for p in PHASES.values()])
    check_bridge(code, ENTRY, [START[name] for name in PHASES])
    externals = read_externals(obj)
    calls = read_fixups(obj)
    require([(f.segment, f.offset, f.width, f.relative, f.target[0], externals[f.target[1]], f.displacement)
             for f in calls] == [(1, offset, 4, True, 2, module.PUBLICS[0], 0)
                                 for offset, module in zip((6, 18, 26), PHASES.values(), strict=True)],
            'Reordered player frame calls')
    linked = bytearray(code[ENTRY:ENTRY+len(body)])
    for field in calls:
        at = field.offset
        linked[at:at+4] = bytes(4)
    require(linked == body and code[ENTRY+64:] == bytes.fromhex('66 b8 00 4c cd 21'),
            'Changed bridge or DOS exit')
    callbacks = {name: ENTRY + pos for seg, pos, name in publics if seg == 1}
    require(callbacks.pop('player_frame_') == ENTRY, 'Missing bridge')
    expected = {k for phase in PHASES.values() for k in phase.FUNCTIONS} - set(PROGRAM)
    require(set(callbacks) == expected and len(callbacks) == len(set(callbacks.values())) == 9 and
            all(code[v] == 0xcc for v in callbacks.values()), 'Changed service boundaries')
    return symbols, {**PROGRAM, **callbacks}


def loader(stage, rekit):
    """Verify one source page, including all loader writes in the linker's own order."""
    image = stage / 'players.exe'
    blob = image.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    require(sha256(blob).hexdigest() == IMAGES.get(header), 'Unknown player link')
    link_map = stage / 'players.map'
    require(not list(stage.rglob('*.lib')) and '.lib(' not in link_map.read_text('ascii').lower(),
            'Unexpected player runtime library')
    options = ['--wlink-map', link_map]
    if header == 10832:
        options.extend(['--wlink-100', *(stage / (name + '.obj') for name in OBJECTS)])
    else:
        for name in LOOSE[:4]:
            options.extend(['--wlink-omf', stage / (name + '.obj')])
    le = report(rekit, 'le-summary', image, *options)
    order = le['wlink_order']
    require(not le['issues'] and not order['diagnostics'] and order['match']
            and le['sha256'] == IMAGES[header] and le['target_widths'] == {'2': 201, '4': 25}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (1, 3, 226, 226)
            and order['records'] == 226 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed player loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(3126, BASE), (BSS, NATIVE_DS), (8192, 0xa0000)], 'Unexpected player address space')
    page = le['layout']['data_pages']
    require(page['bytes'] == 3126, 'Unexpected player CODE size')
    return le, blob[page['offset']:page['offset'] + page['bytes']]


def check_unit(name, obj, match, native, demo, pointers, symbols, functions):
    """Compare the mapped demo body with linked bytes and prove each differing operand."""
    pos, = match['placements']
    public, = match['publics']
    location = START[name]
    size = match['segment']['size']
    require(pos['wlink']['supported'] and pos['offset'] == location and pos['address'] == BASE + location
            and public['offset'] == 0 and not public['local'], f'{name} map position')
    phase = PHASES.get(name)
    if phase:
        symbol, left, right, address = phase.SECTIONS[0]
        bound, fields = phase.bind_section(obj, symbol, address, {})
        verify_leaf_relocations(bound, fields, pointers, address, code_bindings={})
        expected = phase.MODEL['fixups']
        length = right - left
        absolute = len(fields)
        require((address, length, absolute) == RANGES[tuple(PHASES).index(name)] and size == phase.SIZE
                and public['name'] == phase.PUBLICS[0], f'{name} owner boundaries')
        # The exact builder also verifies the original instruction boundaries,
        # branches, shared frame exits and every public, target and addend.
        require(bound == demo[address+0x25600:address+0x25600+length], f'{name} demo binding')
    else:
        address, length, absolute = HELPERS[name]
        require(size == length and public['name'] == name + '_', f'{name} helper')
        left, right = 0, length
        expected = [[i, '_randomseed', False, 0] for i in (2, 12)] if name == 'krand' else []
    rows = pos['bindings']
    require([[r['site'], r['target']['external'], r['relative'], r['addend']] for r in rows] == expected
            and pos['fixup_order']['unique_sites'] == absolute, f'{name} field order')
    original = demo[address+0x25600:address+0x25600+length]
    body = bytearray(native[location+left:location+right])
    writes = {}
    for binding in rows:
        source = binding['site']
        at = source - left
        key = binding['target']['external']
        addend = binding['addend']
        require(0 <= at <= length-4 and not binding['target']['local'], f'{name} private fixup')
        if binding['relative']:
            target = functions[key]
            require(phase and binding['object'] == 1 and not addend and
                    body[at-1] == 0xe8 and original[at-1] == 0xe8 and
                    location + source + 4 + unpack_from('<i', body, at)[0] == target and
                    address + at + 4 + unpack_from('<i', original, at)[0] == phase.FUNCTIONS[key],
                    f'{name} wrong call to {key}')
        else:
            target = symbols[key]
            demo_target = 0x287e78 if name == 'krand' else phase.DATA[key]
            require(binding['object'] == 2 and unpack_from('<I', body, at)[0] == target + addend and
                    unpack_from('<I', original, at)[0] == demo_target + addend and
                    pointers[address + at] == DS + demo_target + addend and
                    0 <= target + addend < BSS, f'{name} wrong data reference to {key}')
            writes[location + source] = target + addend
        require((binding['inferred_base'], binding['offset']) == (target, target + addend),
                f'{name} redirect of {key}')
        body[at:at+4] = original[at:at+4]
    require(body == original and len(writes) == absolute and len(pointers.between(address, address+length)) == absolute,
            f'{name} changed instructions or field count')
    return writes


def verify(stage, rekit, reference, controls=None):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown reference')
    pointers = read_le_fixups(demo)['pointers']
    le, native = loader(stage, rekit)
    symbols, functions = read_frame(stage, native)
    objects = [stage / (name + '.obj') for name in LOOSE]
    if controls:
        for obj in objects:
            require(parsed_leaf_object(obj.read_bytes()) == parsed_leaf_object((controls / obj.name).read_bytes()),
                    f'Exact build differs for {obj.name}')
    proof = report(rekit, 'omf-candidates', stage / 'players.exe', *objects, '--companions',
                   '--min-literal-bytes', '7', '--fixup-order', '--wlink-map', stage / 'players.map',
                   '--wlink-aliases', stage / 'players.rsp', '--require-clean-map')
    link = proof['wlink_map']
    alias, = link['aliases']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (5, 5, 62)
            and alias['verified'] and alias['alias'] == 'absolute_long_' and alias['target']['symbol'] == 'labs_',
            'Incomplete player map or missing absolute value alias')
    writes = {}
    for obj, item in zip(objects, proof['inputs'], strict=True):
        match, = item['matches']
        writes.update(check_unit(obj.stem, obj.read_bytes(), match, native, demo, pointers, symbols, functions))
    require(len(writes) == le['records'], 'Unaccounted loader writes')
    return (dict(image=le['sha256'], code=sum(m[1] for m in RANGES),
                 calls=sum(len(p.MODEL['fixups']) for p in PHASES.values()) - sum(m[2] for m in RANGES),
                 sites=sum(m[2] for m in RANGES), total_records=len(writes),
                 linker=le['wlink_order']['model'], private_services=9),
            (native, writes, symbols, functions))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('stage', type=Path)
    args.add_argument('rekit', type=Path)
    args.add_argument('--reference', type=Path, required=True)
    args.add_argument('--repeat', type=Path, required=True)
    args.add_argument('--controls', type=Path)
    cfg = args.parse_args()
    require(cfg.repeat.resolve() != cfg.stage.resolve(), 'Use a fresh stage for the second build')
    result, inputs = verify(cfg.stage, cfg.rekit, cfg.reference, cfg.controls)
    require(verify(cfg.repeat, cfg.rekit, cfg.reference, cfg.controls) == (result, inputs), 'Changed repeated link')
    for name in OBJECTS:
        obj = name + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    from player_cases import check
    result['cpu'] = check(cfg.reference, inputs)
    import check_motion
    motion, frame = check_motion.verify(cfg.stage, cfg.rekit, cfg.reference, cfg.controls)
    require(check_motion.verify(cfg.repeat, cfg.rekit, cfg.reference, cfg.controls) == (motion, frame),
            'Changed repeated movement link')
    for name in check_motion.OBJECTS:
        obj = name + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    require(motion['linker'] == result['linker'], 'Mixed linker versions')
    result['motion'] = dict(motion, cpu=check_motion.check(cfg.reference, frame))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
