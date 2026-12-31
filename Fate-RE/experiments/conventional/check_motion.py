"""Check the movement link against its original instructions and loader sites."""
from collections import Counter
from hashlib import sha256
from struct import unpack_from

from verify import DEMO, report, require
import bind_player_turn as turn
import player_move_layout as layout
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_externals, read_fixups
from player_link import check_walk_frame
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, bind_leaf_details,
                           parsed_leaf_object, verify_leaf_relocations)

OBJECTS = ('walkhost', 'pmotion', 'pturn', 'strstart')
IMAGES = {
    10832: '3f4ba8c64e475f3ee48f2a3c52d47f62e743f85be02d15b48b21db78d521c142',
    11392: 'b9f9c492936ee91a568f29ea87933602a3682382f62eb06301aea2003aeb68d5',
}
BASE, NATIVE_DS, BSS = 0x10000, 0x20000, 185156
ENTRY = {'pmotion': 91, 'pturn': 1044}
PUBLIC = {name: value[0] for name, value in layout.PUBLICS.items()}
RUNS = {
    'pmotion': [(name, layout.ENTRY + dest, PUBLIC[public] + src, size)
                for name, public, dest, src, size in layout.RUNS],
    'pturn': [(name, addr, left, right - left) for name, left, right, addr in turn.SECTIONS],
}
RANGES = [(addr, size, fields) for (_, addr, _, size), fields in
          zip(RUNS['pmotion'] + RUNS['pturn'], (4, 0, 7, 27, 1, 14, 12, 11), strict=True)]
HOST = {'walk_frame_': 0, 'resume_geometry_': 24, 'finish_player_motion_': 64,
        'horizontal_clip_': 77, 'horizontal_push_': 81,
        'horizontal_get_range_': 85, 'horizontal_move_listed_': 89}
DATA = {**layout.DATA, **turn.DATA}


def loader(stage, rekit):
    image = stage / 'motion.exe'
    blob = image.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    require(sha256(blob).hexdigest() == IMAGES.get(header), 'Unknown motion link')
    link_map = stage / 'motion.map'
    require('.lib(' not in link_map.read_text('ascii').lower(), 'Unexpected motion library')
    options = ['--wlink-map', link_map]
    if header == 10832:
        options.extend(['--wlink-100', *(stage / (name + '.obj') for name in OBJECTS)])
    else:
        for name in ENTRY:
            options.extend(['--wlink-omf', stage / (name + '.obj')])
    le = report(rekit, 'le-summary', image, *options)
    order = le['wlink_order']
    require(not le['issues'] and not order['diagnostics'] and order['match']
            and le['sha256'] == IMAGES[header] and le['target_widths'] == {'2': 81}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (1, 3, 81, 81)
            and order['records'] == 81 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed motion loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(1262, BASE), (BSS, NATIVE_DS), (8192, 0x50000)], 'Unexpected motion address space')
    page = le['layout']['data_pages']
    require(page['bytes'] == 1262, 'Unexpected motion CODE size')
    return le, blob[page['offset']:page['offset'] + page['bytes']]


def frame(stage, code):
    """Verify WASM storage, stack adjustments, service traps and all five calls."""
    obj = (stage / 'walkhost.obj').read_bytes()
    segments, publics = read_object(obj)
    require(segments[3]['name'] == '_BSS' and len(segments[3]['data']) == BSS and
            {name: pos for seg, pos, name in publics if seg == 1} == HOST,
            'Changed movement frame layout')
    symbols = {name: pos for seg, pos, name in publics if seg == 3}
    require(symbols.keys() == DATA.keys() and symbols['_horizontal_flags'] == symbols['_activation_sprites'] + 12
            and symbols['_activation_sprites'] + 4096*44 == BSS
            and [symbols['_horizontal_' + n] for n in ('forward', 'strafe', 'turn')] == [0, 1, 2]
            and symbols['_entry_inputs'] == 0, 'Changed movement storage')
    body = bytearray(code[:91])
    require(code[1253:] == bytes.fromhex('00 00 00 66 b8 00 4c cd 21'), 'Changed padding or DOS exit')
    targets = {k: ENTRY['pmotion'] + v for k, v in PUBLIC.items()}
    targets['update_player_turn_'] = ENTRY['pturn']
    names = ['begin_player_move_', 'move_player_axes_', 'resolve_player_collision_',
             'update_player_turn_', 'apply_player_look_']
    check_walk_frame(body, [targets[name] for name in names])
    externals = read_externals(obj)
    for field, at, name in zip(read_fixups(obj), (10, 18, 42, 50, 58), names, strict=True):
        require((field.segment, field.offset, field.width, field.relative, field.target[0],
                 externals[field.target[1]], field.displacement) == (1, at, 4, True, 2, name, 0),
                'Unexpected movement frame call')
        body[at:at+4] = bytes(4)
    require(body == segments[1]['data'], 'Changed movement host')
    return symbols


def unit(name, obj, match, code, demo, pointers, symbols):
    """Account for every private fixup. Credit just the exact demarcated runs."""
    pos, = match['placements']
    start = ENTRY[name]
    size, total = (953, 70) if name == 'pmotion' else (209, 11)
    expected = PUBLIC if name == 'pmotion' else {'update_player_turn_': 0}
    require(match['sha256'] == sha256(obj).hexdigest() and pos['wlink']['supported']
            and pos['offset'] == start and pos['address'] == BASE + start and match['segment']['size'] == size
            and pos['fixup_order']['unique_sites'] == total and
            {p['name']: p['offset'] for p in match['publics'] if not p['local']} == expected,
            f'{name} changed placement')
    writes, branches = {}, {}
    for bind in pos['bindings']:
        at = start + bind['site']
        key = bind['target']['external']
        require(start <= at <= start+size-4 and not bind['target']['local'], f'{name} unexpected fixup')
        if bind['relative']:
            target = HOST[key]
            require(not bind['addend'] and bind['object'] == 1 and code[at-1] in (0xe8, 0xe9)
                    and at + 4 + unpack_from('<i', code, at)[0] == target,
                    f'{name} wrong branch to {key}')
            branches[at] = key
        else:
            target = symbols[key]
            value = target + bind['addend']
            require(bind['object'] == 2 and 0 <= value < BSS and unpack_from('<I', code, at)[0] == value,
                    f'{name} wrong address for {key}')
            writes[at] = value
        require((bind['inferred_base'], bind['offset']) == (target, target + bind['addend']),
                f'{name} redirected {key}')
    require(len(writes) == total and len(writes) + len(branches) == len(pos['bindings']),
            f'{name} duplicate or missing fixup')
    private = set(writes)
    for symbol, addr, src, length in RUNS[name]:
        original = demo[addr+0x25600:addr+0x25600+length]
        bound, fields = bind_leaf_details(obj, symbol, DATA_OFFSETS, address=addr,
                                           functions=FUNCTION_ADDRESSES, code_bindings={})
        verify_leaf_relocations(bound, fields, pointers, addr, code_bindings={})
        require(bound == original and (addr, length, len(fields)) in RANGES, f'{symbol} changed demo binding')
        first = start + src
        body = bytearray(code[first:first+length])
        for bind in pos['bindings']:
            at = start + bind['site']
            rel = at - first
            if rel+4 <= 0 or rel >= length:
                continue
            require(0 <= rel <= length-4, f'{symbol} crosses a fixup')
            key = bind['target']['external']
            if bind['relative']:
                require(branches.pop(at) == key and addr + rel + 4 + unpack_from('<i', original, rel)[0]
                        == layout.FUNCTIONS[key], f'{symbol} wrong original branch')
            else:
                require(fields[rel] == DATA[key] + bind['addend'], f'{symbol} wrong original data')
                private.remove(at)
            body[rel:rel+4] = original[rel:rel+4]
        require(body == original, f'{symbol} changed instruction')
    excluded = {83, 88, 100, 656, 661} if name == 'pmotion' else set()
    require(not branches and {off - start for off in private} == excluded, f'{name} private frame changed')
    return writes


def verify(stage, rekit, reference, controls=None):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown reference')
    pointers = read_le_fixups(demo)['pointers']
    le, code = loader(stage, rekit)
    symbols = frame(stage, code)
    objects = [stage / (name + '.obj') for name in ENTRY]
    proof = report(rekit, 'omf-candidates', stage / 'motion.exe', *objects, '--companions',
                   '--min-literal-bytes', '7', '--fixup-order', '--wlink-map', stage / 'motion.map',
                   '--require-clean-map')
    link = proof['wlink_map']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (2, 5, 36),
            'Incomplete movement map')
    writes = {}
    for path, item in zip(objects, proof['inputs'], strict=True):
        obj = path.read_bytes()
        if controls:
            require(parsed_leaf_object(obj) == parsed_leaf_object((controls / path.name).read_bytes()),
                    f'Exact build differs for {path.name}')
        match, = item['matches']
        writes.update(unit(path.stem, obj, match, code, demo, pointers, symbols))
    require(len(writes) == le['records'], 'Unaccounted movement writes')
    relocs = report(rekit, 'relocs', stage / 'motion.exe')
    require(len(relocs) == len(writes) and all(
        row['kind'] == 'LE:7' and row['width'] == 4 and row['object'] == 1 and not row['addend']
        and row['target']['object'] == 2 and writes[row['object_offset']] == row['target']['offset']
        for row in relocs), 'Unexpected motion load target')
    return (dict(image=le['sha256'], code=sum(n for _, n, _ in RANGES),
                 sites=sum(k for _, _, k in RANGES), total_records=len(writes),
                 linker=le['wlink_order']['model'], private_services=4), (code, writes, symbols))


# Offsets in the private BSS, including the two sixteen-byte guards.
KEYS = dict(inputs=0, toggle=80, angles=82, mapping=114, flags=146, sectors=162,
            x=194, y=258, z=322, defer=386, force=418, hit_x=450, hit_y=514,
            turn_state=578, turn_index=594, turn_history=596, range_state=646,
            ceiling=662, floor=666, floor_hit=674, ceiling_hit=678, mouse=698,
            status=700, horizon=764, counter=828, flag=832, sine=836, sprites=4932)
SERVICES = {77: 0x5291f, 81: 0x53edd, 85: 0x562f9, 89: 0x1351a}


def remap(calls, address):
    import check_player_mouse as mouse

    result = []
    for args in calls:
        args = list(args)
        if args[0] in ('clip', 'push'):
            for i, name in enumerate(('x', 'y', 'z', 'sectors'), 1):
                args[i] += address[name] - mouse.ADDR[name]
        elif args[0] == 'range':
            for i, name in enumerate(('ceiling', 'floor', 'ceiling_hit', 'floor_hit'), 5):
                args[i] += address[name] - mouse.ADDR[name]
        result.append(tuple(args))
    return result


def check(reference, inputs):
    """Relocate and run the executable from its first bridge instruction through RET."""
    import check_player_entry as entry
    import check_player_mouse as mouse

    code, writes, symbols = inputs
    base = NATIVE_DS
    demo_offsets = {n - entry.DS: KEYS[k] for k, n in mouse.ADDR.items()}
    demo_offsets.update({mouse.ADDR['inputs'] - entry.DS + 1: 1, mouse.ADDR['inputs'] - entry.DS + 2: 2,
                         mouse.ADDR['sprites'] - entry.DS + 12: KEYS['sprites'] + 12})
    require(symbols == {k: demo_offsets[v] for k, v in DATA.items()}, 'Unexpected movement aliases')
    memory = mouse.image(reference.read_bytes())
    code = entry.load(code, {k: base + v for k, v in writes.items()})
    seen = set()
    address = {k: base + off for k, off in KEYS.items()}

    def state(case, memory):
        initial, arrays, frame, expected, expected_frame, calls = mouse.state(case, memory)
        return initial, arrays, frame, expected, expected_frame, remap(calls, address)

    def bridge(cpu, pc, calls):
        offset = pc - entry.PRIVATE
        if 0 <= offset < len(code):
            seen.add(offset)
            if offset in SERVICES:
                cpu.reg_write(entry.UC_X86_REG_EIP, SERVICES[offset])
                return True
        elif pc not in SERVICES.values() and pc != entry.CALLER:
            raise ValueError(f'unexpected native jump to {pc:x}')
        return False

    prefix = bytes(memory[entry.ENTRY:mouse.END])
    counts = Counter()
    cases = mouse.cases()
    for case in cases:
        orig = mouse.replay(memory, prefix, case)
        got = entry.replay(memory, code, case, private=True, state_factory=state,
                           addresses=address, callback_handler=bridge)
        require(got['tables'] == orig['tables'] and got['calls'] == remap(orig['calls'], address)
                and got['frame'][48:] == orig['frame'][48:], f"Different movement for {case['name']}")
        counts.update(row[0] for row in orig['calls'])
    require(len(cases) == 146 and counts == dict(push=146, range=146, clip=14, move=1)
            and len(seen) == 344 and set(HOST.values()) <= seen and ENTRY['pturn'] in seen
            and all(ENTRY['pmotion'] + loc in seen for loc in PUBLIC.values()), 'Incomplete movement replay')
    return dict(cases=len(cases), calls=counts, instructions=len(seen))
