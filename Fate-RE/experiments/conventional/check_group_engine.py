"""Check the engine inputs and shared exits in the joint game and renderer link."""
from collections import Counter
from pathlib import Path
from struct import unpack_from
import sys

from check_group_calls import direct_branch
import check_netlink as net
import check_render as render
from check_raster import RASTER, check_raster
from verify import report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from match_objects import read_object


DRAW = {**render.GEOMETRY, **render.DRAWING, **RASTER}
SPLIT = ('ksqrt', 'getangle', 'clbox', 'inside', 'updsect', 'sprlists', 'frmtime', 'animate', 'sprpos', 'dragpt')
SLOPE_RETURNS = {
    'finish_slope_height_': (0x4c944, bytes.fromhex('83c40c5d5f5e59c3'), 4),
    'finish_combined_height_': (0x548c8, bytes.fromhex('5d5f5ec20400'), 1),
}


def shared_return(code, clip, rotate):
    """The collision test owns the nine-byte tail that also pops three arguments."""
    end = clip - 0x10000 + 216
    require(end >= 216 and code[end:end + 9] == bytes.fromhex('83c40c5d5f5ec20c00'),
            'Changed collision return')
    direct_branch(code, rotate + 142, clip + 216, 0xe9)


def split_controls(stage, rekit, demo, scopes):
    """The split controls must match the demo. WLINK takes these routines from render.obj."""
    standalone = [stage / (n + '.obj') for n in (*SPLIT, 'engheap')]
    info = report(rekit, 'omf-candidates', demo, stage / 'netgame.lib', *standalone,
                  '--segment', '_TEXT', '--peer-code', '--min-literal-bytes', '2')
    net.check_heap(info, True, linked_rejections=0, cache_member=3)
    for name, entry in zip((*SPLIT, 'engheap'), info['inputs'][1:], strict=True):
        match, = entry['matches']
        pos, = match['placements']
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


def renderer_sites(demo_code, placement):
    """Recover each operand from its actual demo address after check_original validates the bytes."""
    for linked in placement['bindings']:
        site = linked['site']
        address = render.demo_address(site)
        value, = unpack_from('<I', demo_code, address - 0x10000)
        if linked['relative']:
            value = (value + address + 4 - 0x10000) & 0xffffffff
        old = dict(linked, offset=value, inferred_base=(value - linked['addend']) & 0xffffffff)
        yield old, linked, address, placement['address'] + site


def shared_palette(providers):
    require(providers['_palette'][0] == 2 and providers['_palette'] == providers['_brightness_palette'],
            'Renderer and front end must share the same palette')


def check_renderer(stage, rekit, demo, match, symbols, demo_code, linked_code):
    """Map all 69 renderer parts back to their individual locations in the demo."""
    placement, = match['placements']
    base = placement['address']
    obj = stage / 'render.obj'
    _, exits, targets, jumps = render.renderer_layout(rekit, obj)
    segments, _ = read_object(obj.read_bytes())
    render.check_original(demo.read_bytes(), bytes(segments[1]['data']), placement['bindings'], targets)
    require(len(match['publics']) == 96 and match['segment']['size'] == render.RENDER.size,
            'Changed renderer scope')
    for public in match['publics']:
        name, offset = public['name'], public['offset']
        require(public['segment'] == 1 and not public['local'] and name not in symbols,
                f'Shadowed renderer public {name}')
        symbols[name] = render.demo_address(offset), base + offset

    for i, code in enumerate((demo_code, linked_code)):
        shared_return(code, symbols['clipinsideboxline_'][i], symbols['rotatepoint_'][i])
    # The nine sprite list jumps are local compiler branches in the renderer.
    # Keep them separate from the OMF relative fields.
    start, size, _, _ = render.PARTS['sprlists']
    branches = [(render.demo_address(site), base + site) for site in exits
                if start <= render.demo_address(site) < start + size]
    owners = {j['target'] for j in jumps if j['next_site'] - 4 in exits
              and start <= render.demo_address(j['next_site'] - 4) < start + size}
    owner, = owners
    require(render.demo_address(owner) == 0x4abbf, 'Wrong graphics return owner')
    return branches, (0x4abbf, base + owner)


def slope_returns(sites, demo_code, linked_code, mapped):
    """These two temporary restores are never credited as real engine calls."""
    counts = Counter()
    for old, new, a, b in sites:
        name = old['target'].get('external')
        if name not in SLOPE_RETURNS:
            continue
        origin, tail, _ = SLOPE_RETURNS[name]
        (destination, module), = mapped[name]
        require(module == 'returns.obj', f'Shadowed slope return {name}')
        for field, code, address, target in ((old, demo_code, a, origin), (new, linked_code, b, destination)):
            start = target - 0x10000
            require(field['relative'] and field['object'] == 1 and not field['addend']
                    and field['offset'] == start and field['target'].get('external') == name
                    and start >= 0 and code[start:start + len(tail)] == tail, f'Changed slope return {name}')
            direct_branch(code, address, target, 0xe9)
        counts[name] += 1
    require(counts == {name: row[2] for name, row in SLOPE_RETURNS.items()}, 'Missing slope exits')


def check_drawing(stage, scopes, regions, placement):
    """Check renderer tables and cache calls plus both copies of the self-modifying rasterizer."""
    for original in (True, False):
        positions, fields = {}, {}
        for name, old, new, _, _ in regions:
            if name not in DRAW and name != 'cacheunt':
                continue
            pos, = (old if original else new)['placements']
            positions[name] = pos['address']
            fields[name] = pos['bindings']
        if not original:
            positions['render'] = placement['address']
            fields['render'] = placement['bindings']
            render.check_presentation(scopes, positions, fields, render.aliases(stage))
            cursor = placement['address'] + render.RENDER.size
            for name, spec in {**render.GEOMETRY, **render.DRAWING}.items():
                require(positions[name] == cursor, f'Gap before {name}')
                cursor += spec[0]
        check_raster(scopes['raster'], positions, fields, original)
