"""Check the contiguous Build engine, its separate controls and the shared epilogues."""
from collections import Counter
from hashlib import sha256
import json

import check_front as front
import check_netlink as net
import check_render as render
import check_updates as updates
from check_group_calls import direct_branch
from check_raster import RASTER, check_raster, check_raster_fields
from verify import report, require


BASE = 0x4380a
DRAW = {'fulleng': (116475, 133, 5489, 565, BASE), **RASTER}
CONTROLS = {**render.GEOMETRY, **render.DRAWING, 'mouse': front.DIRECT['mouse'], 'krand': updates.DIRECT['krand']}
SPLIT = ('ksqrt', 'getangle', 'clbox', 'inside', 'updsect', 'sprlists', 'frmtime', 'animate',
         'sprpos', 'dragpt', *CONTROLS)
CODE = '08b837ba2e61298ffed29fa6f37385bfa1132b92ddf39cf4b021562e79579852'
FIXUPS = '258cba6ed042d9344638f465b09f3ff02e1f049328e32d22dc829c3fb448ce97'


def shared_return(code, clip, rotate):
    """The collision test owns the nine-byte tail that also pops three arguments."""
    end = clip - 0x10000 + 216
    require(end >= 216 and code[end:end + 9] == bytes.fromhex('83c40c5d5f5ec20c00'),
            'Changed collision return')
    direct_branch(code, rotate + 142, clip + 216, 0xe9)


def split_controls(stage, rekit, demo, scopes):
    """The split controls must match the demo. WLINK takes these routines from fulleng.obj."""
    standalone = [stage / (n + '.obj') for n in (*SPLIT, 'engheap')]
    info = report(rekit, 'omf-candidates', demo, stage / 'netgame.lib', *standalone,
                  '--segment', '_TEXT', '--peer-code', '--min-literal-bytes', '2')
    net.check_heap(info, True, linked_rejections=0, cache_member=3)
    for name, entry in zip((*SPLIT, 'engheap'), info['inputs'][1:], strict=True):
        match, = entry['matches']
        pos, = match['placements']
        if name in CONTROLS:
            size, count, absolute, relative, address = CONTROLS[name]
            exports = tuple(p['name'] for p in scopes['fulleng']['layout']['publics']
                            if address <= BASE + p['offset'] < address + size)
            require(len(exports) == count and sum(f['relative'] for f in pos['bindings']) == relative,
                    f'Changed {name} exports or calls')
        else:
            address, size, absolute, exports = render.PARTS[name]
        require(not entry['skipped'] and pos['address'] == address and match['segment']['size'] == size
                and sum(not f['relative'] for f in pos['bindings']) == absolute
                and tuple(p['name'] for p in match['publics']) == exports, f'Wrong {name} control')

    pair = scopes['rotpair']
    require(pair['segment_sha256'] == '48fa0723dd4eb83a514f42d7013e06c158ad15e6b982053765e86433226c108f' and
            [(p['name'], p['offset'], p['local']) for p in pair['symbols']] ==
            [('clipinsideboxline_', 0, False), ('rotatepoint_', 225, False)] and
            [(r['site'], r['target'].get('external'), r['addend'], r['relative']) for r in pair['fields']]
            == [(225 + i, '_sintable', 0, False) for i in (37, 70)], 'Wrong collision and rotation control')
    require(scopes['sprret']['segment_sha256'] ==
            '798de46df657e23cea9b5acdd1a16168f46975e2ea2c918a9288e478a3cd9aa3'
            and not scopes['sprret']['fields'], 'Changed sprite return control')


def shared_palette(providers):
    require(providers['_palette'][0] == 2 and providers['_palette'] == providers['_brightness_palette'],
            'Renderer and front end must share the same palette')


def clip_bounds(providers):
    """The line drawer must read the four fixed-point bounds written by setview."""
    names = ('_wx1', '_wx2', '_wy1', '_wy2')
    bounds = [providers['_view_' + edge + '_scaled'] for edge in ('left', 'right', 'top', 'bottom')]
    require(len(set(bounds)) == 4 and all(p[0] == 2 for p in bounds)
            and [providers[n] for n in names] == bounds, 'Changed line clip bounds')


def shared_exits(code, symbols, column):
    """Check the movement and slope returns directly in each unmodified image."""
    def address(name):
        return symbols[name + '_'][column]

    shared_return(code, address('clipinsideboxline'), address('rotatepoint'))
    for owner, delta, tail, callers in (
        ('inside', 181, '83c40c5d5f5e59c3', (('getceilzofslope', 43), ('getceilzofslope', 257),
                                        ('getflorzofslope', 43), ('getflorzofslope', 257))),
        ('drawline256', 1117, '5d5f5ec20400', (('getzsofslope', 297),)),
        ('copytilepiece', 330, '5d5f5ec21000', (('cansee', 478), ('pushmove', 995))),
        ('clipmove', 867, '5d5f5ec21800', (('getcliplines', 3937), ('getzrange', 2962), ('preparemirror', 708))),
        ('ceilscan', 1615, '83c4145d5f5e59c3', (('keepaway', 142),)),
    ):
        target = address(owner) + delta
        start = target - 0x10000
        restore = bytes.fromhex(tail)
        require(start >= 0 and code[start:start + len(restore)] == restore, f'Changed {owner} return')
        for routine, offset in callers:
            operand = address(routine) + offset
            if routine == 'keepaway':
                require(code[operand - 0x10002] == 0x0f, 'Expected conditional keepaway exit')
                direct_branch(code, operand, target, 0x8f)
            else:
                direct_branch(code, operand, target, 0xe9)


def check_layout(stage, rekit, symbols, demo_code, linked_code):
    """Use the same local offsets in both images. WLINK only relocates the object as a whole."""
    obj = stage / 'fulleng.obj'
    size, count, absolute, relative, _ = DRAW['fulleng']
    info = report(rekit, 'omf-layout', obj, '--segment', 'CODE', '--slice', '0', str(size),
                  '--x86-32-from', '0', '--x86-32-returns', '--return-limit', '0', '--x86-32-switch-tables')
    fields = report(rekit, 'relocs', obj)
    digest = sha256(json.dumps(fields, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(info['segment_sha256'] == CODE and digest == FIXUPS and len(fields) == absolute + relative
            and sum(f['relative'] for f in fields) == relative, 'Changed engine CODE or ordered FIXUPP records')
    bases = symbols['dpmi_real_mode_interrupt_']
    publics = info['layout']['publics']
    require(bases[0] == BASE and info['layout']['size'] == size and len(publics) == count and
            all(symbols[p['name']] == tuple(a + p['offset'] for a in bases) for p in publics),
            'Changed contiguous engine placement')
    jumps = [j for j in info['slice']['x86_32']['jumps'] if j.get('cross_public')]
    tails = info['shared_return_candidates']
    require(Counter(j['immediate_width'] for j in jumps) == {4: 98, 1: 4}
            and all(j['boundary'] == 'start' for j in jumps)
            and tails['decoded_publics'] == count and len(tails['jumps']) == 87
            and not any(tails[k] for k in ('incomplete_publics', 'ambiguous_or_empty', 'omitted')),
            'Incomplete shared-return scan')
    render.check_switches(info)
    for column, code in enumerate((demo_code, linked_code)):
        shared_exits(code, symbols, column)
    start, length, _, _ = render.PARTS['sprlists']
    sprite = [j for j in jumps if start <= BASE + j['site'] < start + length]
    require({BASE + j['target'] for j in sprite} == {0x4abbf}, 'Wrong graphics return owner')
    branches = [tuple(a + j['next_site'] - 4 for a in bases) for j in sprite]
    return branches, tuple(a + 0x4abbf - BASE for a in bases)


def raster_control(stage, scopes, regions, rekit, demo):
    """The isolated raster remains an independent control for the named segment."""
    raw = report(rekit, 'omf-candidates', demo, stage / 'raster.obj', '--segment', '_TEXT')
    control, = raw['inputs'][0]['matches']
    _, current, _, _, _ = next(row for row in regions if row[0] == 'raster')
    position, = control['placements']
    other, = current['placements']
    require(position['address'] == other['address'] == RASTER['raster'][-1] and
            control['literal_bytes'] == current['literal_bytes'] and
            current['segment']['name'] == 'RASTER_TEXT', 'Changed raster placement')
    first = check_raster_fields(scopes['raster'], position['offset'], position['bindings'], True)
    named = dict(segment=current['segment'], symbols=current['publics'])
    second = check_raster_fields(named, other['offset'], other['bindings'], True)

    def bindings(pos):
        return [(r['site'], r['target'].get('external'), r['addend'], r['object'], r['offset'])
                for r in pos['bindings']]

    require(first == second and bindings(position) == bindings(other), 'Changed raster entries or fields')
    return named


def check_drawing(stage, scopes, regions, rekit, demo):
    """Check switch entries and cache calls plus both copies of the self-modifying rasterizer."""
    raster = raster_control(stage, scopes, regions, rekit, demo)
    for original in (True, False):
        positions, fields = {}, {}
        for name, old, new, _, _ in regions:
            if name not in DRAW and name != 'cacheunt':
                continue
            pos, = (old if original else new)['placements']
            positions[name] = pos['address']
            fields[name] = pos['bindings']
        if not original:
            render.check_presentation(scopes, positions, fields, render.aliases(stage), complete=True)
        check_raster(raster, positions, fields, original)
