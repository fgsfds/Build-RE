"""Rebuild the callers of small Build primitives with the historical pragmas.

The ordinary audit uses only previously reviewed inline sites. The optional
check substitutes declarations into whole C units and verifies each placement
a second time with equal-length, helper-specific diagnostic markers.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import compare_capstone_build as donors
from historical_crt import RAW_BIAS
from le_fixups import pointer_range
import restoration_build as build

# Raw offsets in the exact demo. Keep the two adjacent latch operations
# distinct even when the general marker report joins them in one row.
SITES = {
    'int5': {'editor16': (0x79a68,)},
    'mulscale7': {'encspawn': (0x43777,)},
    'divscale4': {'cacheunt': (0x66352,)},
    'copybuf': {
        'actshot': (0x38439, 0x385b7, 0x386a4),
        'boardact': (0x4bfb4,),
        'boardent': (0x53830,),
        'bsdepth': (0x4dcc3,),
        'pptrace': (0x37d63, 0x37e36, 0x37f09),
        'procfram': (0x529c9,),
        'sprmake': (0x3677e,),
        'telepspr': (0x54038,),
    },
    'setvmode': {
        'boardset': (0x4d148,),
        'playrec': (0x53b1b,),
        'cacheunt': (0x665a8,),
        'editor16': (0x7a3c9, 0x7a458),
        'frameprf': (0x609a6,),
        'rooms': (0x6a03e,),
        'vidscan': (0x6facb, 0x6faf6, 0x6fb33, 0x6fb4e, 0x6fbe7, 0x6fc1a, 0x6fc67, 0x6fcd7),
    },
    'koutp': {
        'cmpmir': (0x82f3e, 0x82f49, 0x8314a),
        'drawproj': (0x722a6,),
        'editor16': (0x79cf4, 0x79d2a, 0x79e18, 0x79e59, 0x7a1fb, 0x7a24e, 0x7a612, 0x7a6a3,
                     0x7a754),
        'hline': (0x6ffda,),
        'mapview': (0x7f46e,),
        'movegeo': (0x82e0b, 0x82e4f),
        'rooms': (0x69f9f,),
        'setbrigh': (0x7f299, 0x7f2bd, 0x7f2c0, 0x7f2dd, 0x7f2f6),
        'vgavtime': (0x7f081, 0x7f0e0),
        'videoun': (0x6f49f, 0x71b86, 0x71ce3, 0x71db1, 0x75b19, 0x75b64, 0x75bb5, 0x75bca,
                    0x75bd6, 0x75c1d, 0x75c27, 0x819f5, 0x81b57, 0x81ba7, 0x81bf4, 0x81c11,
                    0x81c1b, 0x81c67, 0x81c73),
    },
    'readpixel': {
        'editor16': (0x7a1c5, 0x7a1e9),
        'videoun': (0x7190d,),
    },
    'drawpixel': {
        'editor16': (0x79d47, 0x79d8e, 0x7a1eb),
    },
    'kinp': {
        'editor16': (0x7a46c, 0x7a485),
        'gamekeys': (0x548a4, 0x548af),
        'stereo': (0x7efa6, 0x7efba),
        'vgavtime': (0x7efde, 0x7f087, 0x7f0a4, 0x7f0e9, 0x7f14c),
        'videoun': (0x71b83, 0x71cdd, 0x71dbb),
        'vidscan': (0x6fcf7,),
    },
    'clearbuf': {
        'mapview': (0x7f385,),
        'pagefill': (0x82700, 0x82714, 0x827e3, 0x8280d, 0x82836),
        'rooms': (0x69fb9, 0x6a0e1),
        'setdisp': (0x70761, 0x7076f, 0x7077d, 0x7078b),
        'sprbody': (0x736bf,),
        'videoun': (0x7153d,),
        'wallbnch': (0x6b07f, 0x6b6bb),
        'walltext': (0x6f5f0, 0x6f601, 0x6f610),
    },
}
# In allocache the compiler already emits MOV, SAR and SHL. Only IDIV
# remains inline. Reproduce the full historical expansion in the probe.
C_PREFIX = {'divscale4': 8}
OLDER = {'mapview': 'map100', 'sprbody': 'spr100', 'wallbnch': 'wall100', 'setdisp': 'mode100'}
# The DOS filename identifies the declaration. The 10.5 build includes
# wallbnch.c in the video unit and pagefill.c in the clear unit.
BUNDLED = {'wallbnch': 'videoun', 'pagefill': 'vpclear'}
# Body and diagnostic replacement. Marked objects are never linked or run.
BODIES = {
    'int5': (b'\xcd\x05', b'\xcc\xf6'),
    'mulscale7': (bytes.fromhex('f7 eb 0f ac d0 07'), b'\xcc' * 6),
    'divscale4': (bytes.fromhex('89 c2 c1 fa 1c c1 e0 04 f7 fb'), b'\xf1' * 10),
    'copybuf': (b'\xf3\xa5', b'\xcc\xf1'),
    'clearbuf': (b'\xf3\xab', b'\xcc\xf2'),
    'setvmode': (b'\xcd\x10', b'\xcc\xf3'),
    'readpixel': (b'\x8a\x07', b'\xcc\xf4'),
    'drawpixel': (b'\x88\x07', b'\xcc\xf5'),
    'koutp': (b'\xee', b'\xf1'),
    'kinp': (b'\xec', b'\xf4'),
}


def partition(rows, image, pointers):
    """Only credit entire helper bodies in independently measured inline code."""
    sites = {raw + C_PREFIX.get(helper, 0): (raw, unit, helper)
             for helper, units in SITES.items() for unit, offsets in units.items() for raw in offsets}
    for row in rows:
        raw = int(row['raw_offset'], 0)
        if raw not in sites or row['region'] != 'CODE' or row['implementation'] != 'inline assembly':
            yield row
            continue
        end = raw + row['bytes']
        while raw < end:
            if raw not in sites:
                raise ValueError(f'Unverified helper tail at {raw:#x}')
            start, unit, helper = sites[raw]
            if row.get('compiler') == 'Watcom 10.0a':
                unit = OLDER.get(unit)
            else:
                unit = BUNDLED.get(unit, unit)
            code = BODIES[helper][0]
            stop = start + len(code)
            if (not unit or row.get('object') != unit + '.obj' or row.get('historical_assembly')
                    or stop > end or image[start:stop] != code
                    or pointer_range(pointers, start-RAW_BIAS-3, len(code)+3)):
                raise ValueError(f'Changed {helper} site at {raw:#x}')
            yield dict(row, raw_offset=hex(raw), bytes=stop-raw, historical_assembly=True,
                       historical_helper=helper)
            raw = stop


# Staged DOS filenames. The early declarations leave register changes
# implicit. Use PRAGMAS.H when the caller requires explicit clobbers.
EARLY = {
    'setvmode': ('report.c', 'shutdown.c', 'rooms.c', 'vidscan.c', 'modes16.c', 'boardset.c', 'playrec.c'),
    'clearbuf': ('viewfill.h', 'rooms.c'),
    'koutp': ('cmpmir.c', 'hline.c', 'drawproj.c', 'prepmir.c', 'rooms.c'),
}
LATE = {
    'int5': ('codehelp.c',),
    'mulscale7': ('encspawn.c',),
    'clearbuf': ('wallbnch.c', 'setdisp.c', 'loadart.c', 'loadmap.c', 'sprbody.c', 'mapview.c'),
    'kinp': ('kbdirq.c', 'stereo.c', 'vgavtime.c', 'scrncap.c', 'vidscan.c', 'modes16.c'),
    'koutp': ('setbrigh.c', 'vgavtime.c', 'mapview.c', 'grid2d.c', 'line256.c', 'line16.c',
              'fillpoly.c', 'ceilhl.c', 'transwal.c', 'scrncap.c'),
    'readpixel': ('line16.c', 'scrncap.c'),
    'drawpixel': ('line16.c', 'line256.c'),
}
ALIASES = {
    ('boardset.c', 'setvmode'): 'set_video_mode',
    ('playrec.c', 'setvmode'): 'playback_text_mode',
    ('codehelp.c', 'int5'): 'bios_print_screen_body',
    ('shutdown.c', 'setvmode'): 'set_shutdown_video_mode',
    ('loadmap.c', 'clearbuf'): 'clear_map',
    ('kbdirq.c', 'kinp'): 'read_port',
    ('vidscan.c', 'kinp'): 'read_crtc',
    ('scrncap.c', 'kinp'): 'read_port',
    ('scrncap.c', 'koutp'): 'capture_out',
    ('cmpmir.c', 'koutp'): 'mirror_port',
    ('hline.c', 'koutp'): 'hline_out',
    ('transwal.c', 'koutp'): 'trans_out',
    ('rooms.c', 'koutp'): 'room_koutp',
}


# A default interrupt pragma leaves GS volatile. Retaining our explicit
# caller save lists would add PUSH GS and POP GS around these functions.
# In the private probe use Watcom's original default on both sides.
DEFAULT_CALLERS = {
    'codehelp.c': 'printscreeninterrupt',
    'playrec.c': 'run_recorded_session',
    'boardset.c': 'prepare_loaded_board',
}


def declarations(tekwar, whaven, header):
    from build_inline_evidence import PRAGMAS
    donors.sources(tekwar, whaven)
    early = donors.pragmas((tekwar / 'SRC/TEKGAME.C').read_text('cp437'))
    text = donors.checked(header, PRAGMAS).decode('cp437').replace('\r', '')
    # Select the pre-May register convention. The later mulscale7 uses EDX.
    text = text.split('#else // LIBVER_BUILDREV >= 19960531L', 1)[0]
    late = {}
    for name in (*LATE, 'copybuf', 'divscale4'):
        matches = set(re.findall(r'^#pragma aux ' + name + r' =\\\n(?:[^\n]+\\\n)+', text, re.M))
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous Build definition of ' + name)
        late[name], = matches
    cache = donors.checked(header.with_name('CACHE1D.C'),
                           '2df0010ca818c128fc81bd9005a2c8a7c22a5054df68679bf17a58d19595fec7')
    call, = re.findall(r'daval \+= divscale4\([^;]+;', cache.decode('cp437'))
    return early, late, call


def declaration(pragma, helper, alias, marked):
    text = pragma.rstrip('\n\\ ,').replace('aux ' + helper + ' =', 'aux ' + alias + ' =') + ';'
    if not marked:
        return text
    marker = ' '.join(hex(v) for v in BODIES[helper][1])
    result, count = re.subn(r'"[^"]+",?(?:\\\n\s*"[^"]+",?)*', marker, text)
    if count != 1:
        raise ValueError('Missing instruction group for ' + helper)
    return result


def substitute(text, filename, helper, definitions, marked):
    alias = ALIASES.get((filename, helper), helper)
    pattern = r'^#pragma aux ' + alias + r' *=([^\n]*\\\n)*[^\n]*'
    if len(re.findall(pattern, text, re.M)) != len(definitions):
        raise ValueError(f'Unexpected {alias} declaration count in {filename}')
    replacements = iter(declaration(p, helper, alias, marked) for p in definitions)
    return re.sub(pattern, lambda _: next(replacements), text, flags=re.M)


def cache_source(text, pragma, call, marked):
    """Restore the complete divscale4 call at the historical eviction cost."""
    start = text.index('extern long cache_ratio')
    end = text.index('allocache (', start)
    body = declaration(pragma, 'divscale4', 'divscale4', marked)
    text = text[:start] + 'extern long divscale4(long, long);\n' + body + '\n\n' + text[end:]
    result, count = re.subn(r'long weight = cache_ratio\([^;]+;\s*daval \+= divide_cache_weight\([^;]+;',
                            call, text)
    if count != 1:
        raise ValueError('Unexpected cache eviction calculation')
    return result


def compile_units(stage, units, kit, pragmas, marked):
    from build_watcom100a import stage_compiler
    dosbox = build.TOOLS / 'inputs/dosbox/DOSBox.exe'
    if kit:
        stage_compiler(kit, stage)
        donors.checked(dosbox, build.DOSBOX_HASH)
    else:
        compiler = build.TOOLS / 'inputs/watcom/binw'
        build.tool_identity(compiler, dosbox, '105')
        for name in ('wcc386.exe', 'w32run.exe'):
            shutil.copyfile(compiler / name, stage / name)
    staged = build.staged_sources(build.load_units())
    files = {}
    for unit in units:
        source = build.ROOT / 'src' / (unit.source + '.c')
        files[unit.filename] = source
        aliases = {}
        build.dependencies(source, staged, aliases=aliases)
        files.update({name: staged[name] for name in aliases})
    early, late, cache_call = pragmas
    for name, source in files.items():
        text = source.read_text('cp437')
        original = next((unit + '.c' for unit, old in OLDER.items() if name == old + '.c'), name)
        if name in DEFAULT_CALLERS:
            text, n = re.subn(r'^#pragma aux ' + DEFAULT_CALLERS[name] + r' .+$', '', text, flags=re.M)
            if n != 1:
                raise ValueError('Missing caller register list in ' + name)
        if name == 'allocach.c':
            text = cache_source(text, late['divscale4'], cache_call, marked)
        elif name == 'copybuf.h':
            text = substitute(text, name, 'copybuf', [early['copybuf'], late['copybuf']], marked)
        for targets, definitions in ((EARLY, early), (LATE, late)):
            for helper, filenames in targets.items():
                if original in filenames:
                    text = substitute(text, original, helper, [definitions[helper]], marked)
        (stage / name).write_text(text, 'cp437')
    build.run_compiler_batch(stage, units, dosbox)
    for unit in units:
        log = (stage / (unit.name + '.log')).read_text('cp437')
        if 'Warning!' in log or 'Error!' in log:
            raise ValueError('Compiler diagnostics for ' + unit.name)


def object_offset(raw, size, rows, labels):
    """An object can supply several disjoint slices of one compiler public."""
    from verify_c_leaf import LEAF_CODE_SLICES, leaf_public_name
    row, = [r for r in rows if int(r['raw_offset'], 0) <= raw
            and raw + size <= int(r['raw_offset'], 0) + r['bytes']]
    name = row['symbol']
    start, = [off for seg, off, label in labels if seg == 1 and label == leaf_public_name(name)]
    if name in LEAF_CODE_SLICES:
        start += LEAF_CODE_SLICES[name][1]
    return start + raw - int(row['raw_offset'], 0)


def verify_pair(control, ordinary, marked, sites, rows, module=None, *, unplaced=()):
    from omf_identity import content_digest
    from verify_c_leaf import parsed_leaf_object
    if content_digest(control) != content_digest(ordinary):
        raise ValueError('Original pragmas changed the production object')
    normal, probe = map(parsed_leaf_object, (ordinary, marked))
    code, other = normal[0][1], probe[0][1]
    if (normal[1:] != probe[1:] or normal[0][2:] != probe[0][2:]
            or dict(other, data=code['data']) != code):
        raise ValueError('Markers changed data, labels or ordered OMF fields')
    expected = bytearray(code['data'])
    locations = list(unplaced)
    for raw, name in sites:
        size = len(BODIES[name][0])
        pos = raw - module.raw if module else object_offset(raw, size, rows, normal[1])
        locations.append((pos, name))
    for pos, name in locations:
        body, marker = BODIES[name]
        if pos < 0 or expected[pos:pos+len(body)] != body:
            raise ValueError(f'Wrong {name} body at object offset {pos:#x}')
        expected[pos:pos+len(body)] = marker
    if expected != other['data']:
        raise ValueError('Missing, misplaced or additional helper markers')


def verify(directory, pragmas, kit=None):
    from build_watcom100a import inventory_modules
    from compare_exe import TARGET_SHA256
    image = donors.checked(directory / 'FATE.EXE', TARGET_SHA256)
    inventory = json.loads((directory / 'c.json').read_bytes())
    if inventory['target_sha256'] != TARGET_SHA256:
        raise ValueError('Wrong caller inventory')
    sites = {}
    for helper, callers in SITES.items():
        for unit, offsets in callers.items():
            if kit and unit not in OLDER:
                continue
            name = OLDER[unit] if kit else BUNDLED.get(unit, unit)
            for raw in offsets:
                body = BODIES[helper][0]
                if image[raw:raw+len(body)] != body:
                    raise ValueError(f'Changed {helper} instruction at {raw:#x}')
                sites.setdefault(name, []).append((raw, helper))
    modules = {}
    if kit:
        modules = {m.unit.name: m for m in inventory_modules(directory) if m.unit.name in sites}
        units = build.select_units([m.unit for m in modules.values()], sites)
        directory = directory / 'wat100a'
    else:
        units = build.select_units(build.load_units(), sites)
        build.assert_fresh(directory, sites)
    with TemporaryDirectory(prefix='callers-', dir=build.ROOT / 'work') as work:
        stages = Path(work) / 'normal', Path(work) / 'markers'
        for stage, marked in zip(stages, (False, True)):
            stage.mkdir()
            compile_units(stage, units, kit, pragmas, marked)
        for unit, locations in sites.items():
            obj = unit + '.obj'
            rows = [r for r in inventory['spans'] if r['object'] == obj]
            blobs = [(p / obj).read_bytes() for p in (directory, *stages)]
            if not kit and (not rows or any(r['object_sha256'] != sha256(blobs[0]).hexdigest() for r in rows)):
                raise ValueError('Stale inventory for ' + obj)
            try:
                # boardset and bsdepth build the entire function. Only
                # bsdepth contributes its copy to the linked image.
                extra = [(3133, 'copybuf')] if unit == 'boardset' else []
                verify_pair(*blobs, locations, rows, modules[unit] if kit else None, unplaced=extra)
            except ValueError as err:
                raise ValueError(f'{obj}: {err}') from err
    count = sum(map(len, sites.values()))
    size = sum(len(BODIES[h][0])-C_PREFIX.get(h, 0) for group in sites.values() for _, h in group)
    print(f'PASS: {len(sites)} complete objects, {count} helper sites, {size} inline bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('tekwar', type=Path)
    parser.add_argument('whaven', type=Path)
    parser.add_argument('pragmas', type=Path, help='Pinned Build PRAGMAS.H')
    parser.add_argument('--watcom100a', type=Path, help='Also check four mixed-profile objects')
    args = parser.parse_args()
    definitions = declarations(args.tekwar, args.whaven, args.pragmas)
    verify(args.build, definitions)
    if args.watcom100a:
        verify(args.build, definitions, args.watcom100a)
