"""Verify the real GRAPH to A.ASM boundary in the optional paired front-end link."""
import re

import check_graph_bits
import check_graph_dos
import check_graph_math
import check_graph_video
import check_graph_view
from check_raster import RASTER, check_raster_fields
from verify import report, require


IMAGE = 'bef41d465d89b9445a139edf1bc9374e8db0121be04e9d9bad123d6f1c74b3eb'
# All three operands in the startup code denote the end of DGROUP's BSS.
BSS_END = {0x4d21, 0x4d9e, 0x4dd2}


def ordered_summary(stage, rekit, image):
    # Only known stage inputs are read. The map establishes their encounter order.
    files = ['setupdat.obj', 'front.lib', 'animdefs.obj', 'ksqrt.obj', 'getangle.obj', 'mouse.obj',
             'vgapal.obj', 'rtfmove.obj', 'fronthst.obj', 'rtgraph.lib', 'rtdos.lib', 'rtstart.lib', 'rtheap.lib',
             'rtprint.lib', 'lib386/dos/graph.lib', 'lib386/dos/clib3r.lib']
    expected = 2189, 2187, 17, 2043
    if image.name == 'frontail.exe':
        files += ['graster.obj', 'rasdata.obj', 'rtview.lib', 'rtvideo.lib', 'rtbits.lib', 'rmath.lib']
        expected = 2556, 2554, 18, 2393
    summary = report(rekit, 'le-summary', image, '--wlink-map', image.with_suffix('.map'),
                     '--wlink-100', *(stage / name for name in files))
    order = summary['wlink_order']
    require(order['model'] == '10.0' and order['match'] and not order['diagnostics']
            and not order['encounter_order_differences'] and len(order['omf_sha256']) == len(files)
            and (order['records'], order['omf_sites'], order['distinguishing_pages'],
                 order['module_offset_differences']) == expected, 'Unexpected WLINK page order')
    return summary


def storage(rekit, stage, image, link):
    info = report(rekit, 'omf-storage', image, stage / 'rasdata.obj', '--wlink-map', link)
    bounds = info['bounds']
    module, = info['modules']
    part, = module['contributions']
    start = bounds['segments']['_BSS']['end']
    end = bounds['end']
    require(info['image_sha256'] == IMAGE and bounds['object'] == 2 and
            set(bounds['segments']) == {'_BSS', 'RASTER_BSS'} and
            (part['segment'], part['offset'], part['size']) == ('RASTER_BSS', start, end - start)
            and end - start == info['bss_bytes'] == 13096 and not info['stack_bytes']
            and not info['absolute_publics'], 'Unexpected renderer storage')
    providers = {p['symbol']: p['offset'] for p in part['providers']}
    require(len(providers) == len(set(providers.values())) == 15, 'Aliased renderer storage')
    return start, end, providers


def check_prefix(rekit, front, image, start, end, base, refs):
    """The extra CODE page shifts the DATA page numbers, leaving the sites intact."""
    original = report(rekit, 'relocs', front)
    prior, raster = [], {}
    for r in report(rekit, 'relocs', image):
        if r['object'] == 1 and r['object_offset'] >= base:
            raster[r['object_offset'] - base] = (r['target']['object'], r['target']['offset'])
        else:
            prior.append(r)
    for r in original:
        if r['object'] == 2:
            r['page'] += 1
        elif r['object_offset'] in BSS_END:
            require(r['target'] == {'object': 2, 'offset': start}, 'Wrong original BSS end')
            r['target']['offset'] = end
    require(len(original) == 2189 and prior == original, 'Changed front-end LE records or order')
    require(len(raster) == len(refs) and
            raster == {r['site']: (r['object'], r['offset']) for r in refs}, 'Wrong raster LE fields')


def verify(stage, rekit, reference, front_le, controls=None):
    front, image, link = stage / 'front.exe', stage / 'frontail.exe', stage / 'frontail.map'
    require((stage / 'frontail.rsp').read_text('ascii').splitlines() ==
            ['library rtview.lib', 'library rtvideo.lib', 'library rtbits.lib',
             'library rmath.lib', 'library rtdos.lib', 'library rtgraph.lib',
             'system dos4g', 'name frontail.exe', 'option verbose', 'option map=frontail.map',
             '@frtunits.rsp', 'file rasdata.obj,graster.obj'], 'Unexpected raster link inputs')
    le = ordered_summary(stage, rekit, image)
    check_graph_dos.check_link(stage, rekit, image)
    require(not le['issues'] and le['sha256'] == IMAGE and
            (le['header_offset'], le['objects'], le['pages'], le['records'], le['unique_sites'],
             le['cross_page_sites']) == (10832, 2, 18, 2556, 2554, 2), 'Unexpected graphics tail image')
    modules = re.compile(r'^Module: (.+)$', re.M)
    expected = modules.findall((stage / 'front.map').read_text('ascii'))
    at = next(i for i, row in enumerate(expected) if row.startswith('fronthst.obj(')) + 1
    expected[at:at] = ['rasdata.obj(rasdata.asm)', 'graster.obj(raster.asm)']
    # CRT members can be selected between two GRAPH members. Keep each
    # substitution in its original position in the complete module list.
    for (name, *_), module in zip(check_graph_math.UNITS, check_graph_math.NAMES, strict=True):
        index, = [i for i, row in enumerate(expected) if row.lower().endswith(rf'\graph.lib({name})')]
        expected[index] = f'rmath.lib({module})'
    for name in check_graph_view.MODULES:
        index, = [i for i, row in enumerate(expected) if row.lower().endswith(rf'\graph.lib({name})')]
        expected[index] = f'rtview.lib({name})'
    for name, _ in check_graph_video.MEMBERS:
        index, = [i for i, row in enumerate(expected) if row.lower().endswith(rf'\graph.lib({name})')]
        expected[index] = f'rtvideo.lib({name}.asm)'
    for name, replacements in check_graph_bits.SUBSTITUTIONS.items():
        index, = [i for i, row in enumerate(expected) if row.lower().endswith(rf'\graph.lib({name})')]
        expected[index:index + 1] = [f'rtbits.lib({module})' for module in replacements]
    # WLINK resolves the mask import on the next library search. Its
    # GRAPH_TEXT contribution precedes BITOPS_TEXT in the final layout.
    expected.insert(expected.index('rmath.lib(dummyr)'), 'rtbits.lib(bmpmasks)')
    listing = link.read_text('ascii')
    require(modules.findall(listing) == expected, 'Front-end module selection or order changed')
    math = check_graph_math.verify(stage, rekit, reference, image, link, IMAGE)
    view = check_graph_view.verify(stage, rekit, reference, image, link, le, controls)
    video = check_graph_video.verify(stage, rekit, reference, image, link, le, controls)
    bits = check_graph_bits.verify(stage, rekit, reference, image, link, le)
    start, end, providers = storage(rekit, stage, image, link)
    size, count, fields, _, demo = RASTER['raster']
    obj = stage / 'graster.obj'
    args = (obj, '--segment', 'RASTER_TEXT')
    linked = report(rekit, 'omf-candidates', image, *args, '--wlink-map', link,
                    '--require-clean-map', '--require-all-members')
    original = report(rekit, 'omf-candidates', reference, *args, '--compare-providers', image)
    comparison = original['provider_comparison']
    evidence = linked['wlink_map']
    require(comparison['equal'] and comparison['control_sha256'] == IMAGE and
            (comparison['external_names'], comparison['providers']) == (15, 15) and
            (evidence['public_names'], evidence['referenced_names']) == (count, 15),
            'Raster symbol providers changed')
    for scan in (original, linked):
        unit, = scan['inputs']
        match, = unit['matches']
        place, = match['placements']
        segment, refs = match['segment'], place['bindings']
        require(segment['size'] == size and match['literal_bytes'] == size - fields * 4,
                'Wrong raster size')
        scope = dict(segment=segment, symbols=match['publics'])
        check_raster_fields(scope, place['offset'], refs, scan is original)
        if scan is original:
            require(place['address'] == demo, 'Wrong demo raster placement')
        else:
            base = place['offset']
            require(place['wlink']['supported'] and
                    all(providers.get(r['target']['external']) == r['inferred_base'] for r in refs
                        if 'external' in r['target']), 'Wrong renderer BSS bindings')
            check_prefix(rekit, front, image, start, end, base, refs)

    code = re.findall(r'^(\w+)\s+CODE\s+0001:([\da-f]+)\s+([\da-f]+)\s*$',
                      listing, re.M | re.I)
    require([s[0] for s in code] == ['BEGTEXT', '_TEXT', 'graph_text', 'BITOPS_TEXT',
                                    'BITCOPY_TEXT', 'MATH_TEXT', 'RASTER_TEXT'], 'Unexpected segment order')
    pairs = [(int(start, 16), int(length, 16)) for _, start, length in code]
    require(pairs[3:6] == [(0xc190, 205), (0xc25d, 157), (0xc2fa, 798)] and
            all(start + length == next_start for (start, length), (next_start, _) in zip(pairs[2:5], pairs[3:6])),
            'Bitmap and arithmetic members must be contiguous')
    stop = sum(pairs[-2])
    require(pairs[-1] == (base, size) and
            base == (stop + 15) & ~15 and base - stop == 8, 'Unexpected GRAPH alignment')
    prior = front.read_bytes()[front_le['layout']['data_pages_offset']:]
    data = image.read_bytes()[le['layout']['data_pages_offset']:]
    data_start = (stop + 4095) & ~4095
    raster_end = (base + size + 4095) & ~4095
    require(prior[data_start:] == data[raster_end:], 'Changed initialized front-end DATA')
    cursor = 0
    for site in sorted(BSS_END):
        require(prior[cursor:site] == data[cursor:site] and
                prior[site:site+4] == start.to_bytes(4, 'little') and
                data[site:site+4] == end.to_bytes(4, 'little'), 'Unexpected startup change')
        cursor = site + 4
    require(prior[cursor:stop] == data[cursor:stop], 'Changed front-end CODE')
    # FDFS386 through DUMMYR have no absolute relocations. Check the entire
    # six-member suffix including relative jumps, then the native alignment.
    demo_page = report(rekit, 'le-summary', reference)['layout']['data_pages_offset']
    boundary = demo_page + demo - 0x10000
    suffix = math['code']
    require(suffix == 798, 'Incomplete GRAPH suffix')
    require(data[stop:base] == bytes(8) and data[stop - suffix:base] ==
            reference.read_bytes()[boundary - suffix - 8:boundary], 'Wrong GRAPH suffix or padding')
    return dict(sha256=IMAGE, arithmetic=math, bitmap=bits, video=video, view=view, code=size, publics=count,
                records=le['records'],
                raster_fields=fields, order_pages=le['wlink_order']['distinguishing_pages'],
                providers=len(providers), bss=end - start, native_padding=base - stop)
