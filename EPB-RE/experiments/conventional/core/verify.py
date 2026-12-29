"""Verify two completed WMAKE trials. Never construct or edit their images."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path, PureWindowsPath
import re
from struct import unpack_from
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
import build_crt
import build_epb
import core_link
import gravis_entries
import qualify_shared_engine
from c_restoration import registrations
from le import PAGE, watcom_blocks
from link_omf import INPUTS, link_section
from omf_asm import assemble
from restoration_build import ROOT, load_units, staged_sources
from restore import doctor


def check(ok, message):
    if not ok:
        raise ValueError(message)


def check_archive(stage, names, omf, archive='audio.lib'):
    """The compiled objects must be the actual library members, in order."""
    records = list(omf.members((stage / archive).read_bytes()))
    check(len(records) == len(names), 'Unexpected WLIB member count')
    for name, (info, blob) in zip(names, records):
        check(info['name'] == 'C:\\' + name + '.c', 'Wrong WLIB member or order at ' + name)
        stamp = omf.wlib_stamp(blob)
        check(stamp is not None, 'Missing validated WLIB time comment for ' + name)
        # WLIB 10.5 adds one 11-byte COMENT immediately before MODEND.
        # Only the comparison ignores it. The on-disk member stays intact.
        pos, _ = stamp
        check(blob[:pos-6] + blob[pos+5:] == (stage / (name + '.obj')).read_bytes(),
              'WLIB member differs from compiled object ' + name)


def check_mact_library(stage, build, omf):
    """Check even the MACT members which have no complete native link yet."""
    check_archive(stage, core_link.MACT_MEMBERS, omf, 'mact.lib')
    totals = Counter()
    for name in core_link.MACT_MEMBERS:
        path = name + '.obj'
        obj = (stage / path).read_bytes()
        check(obj == (build / path).read_bytes(), 'MACT production object differs for ' + name)
        module, _, _ = build_crt.inspect_module(obj)
        totals['modules'] += 1
        totals['code_bytes'] += len(module[0][1]['data'])
        totals['omf_fixups'] += len(module[3])
    return dict(totals)


def check_build_library(stage, omf):
    """Qualify each complete OMF contribution separately from WLINK coverage."""
    check_archive(stage, core_link.BUILD_MEMBERS, omf, 'build.lib')
    result = {}
    for name in core_link.BUILD_MEMBERS:
        revision, sha, sections = qualify_shared_engine.BUILD_MODULES[name]
        proof = qualify_shared_engine.compare(stage / (name + '.obj'), sha, sections)
        result[name] = dict(revision=revision, code_bytes=proof['sections'][0]['bytes'],
                            omf_fixups=proof['omf_fixups'],
                            le_sites={k: sum(r['le_sites'] for r in rows)
                                      for k, rows in proof['targets'].items()})
    return result


def read_map(text, names, providers=None):
    """Read the contribution of each object, including zero-length boundaries."""
    public, segments = text.split('Module Segments')
    modules = {}
    symbols = Counter()
    for line in public.split('Memory Map')[1].splitlines():
        if line.startswith('Module: '):
            match = re.fullmatch(r'Module: (\S+)\(([^()]+)\)', line)
            check(match, 'Unexpected map module ' + line)
            provider, source = match.groups()
            name = PureWindowsPath(source).stem
            expected = providers.get(name) if providers is not None else name + '.obj'
            check(provider == expected, 'Wrong provider for ' + name)
            check(name not in modules, 'Repeated map module ' + name)
            modules[name] = []
        elif re.match(r'^\w{4}:', line):
            obj, off, flag, symbol = re.fullmatch(r'(\w{4}):(\w{8})([ *+s])\s+(\S+)', line).groups()
            symbols[name, symbol, int(obj, 16), int(off, 16), flag == 's'] += 1
    check(list(modules) == names, 'Linker selected extra, missing or reordered modules')
    for line in segments.split('Imported Symbols')[0].splitlines():
        if ' ! ' not in line:
            continue
        fields = line.split()
        if len(fields) == 6:
            name = PureWindowsPath(fields.pop(0)).stem
        segment, cls, address, marker, size = fields
        obj, offset = (int(x, 16) for x in address.split(':'))
        modules[name].append((segment, cls, obj, offset, int(size, 16)))
    return modules, symbols


def read_image(blob, info):
    """The trial uses an ordinary sequential two-object LE with 4K pages."""
    h = info['header_offset']
    check(info['objects'] == 2 and info['page_size'] == 4096, 'Unexpected LE layout')
    table, _, pages = unpack_from('<3I', blob, h + 0x40)
    start, = unpack_from('<I', blob, h + 0x80)
    objects, payloads = [], {}
    for page in range(info['pages']):
        index = h + pages + 4 * page
        check(blob[index:index+4] == ((page + 1) << 8).to_bytes(4, 'big'), 'Nonlinear LE page')
    for obj in (1, 2):
        entry = unpack_from('<6I', blob, h + table + 24 * (obj - 1))
        objects.append(entry)
        size, _, _, first, count, _ = entry
        pos = start + 4096 * (first - 1)
        check(pos <= len(blob) and size <= 4096 * count, 'Invalid LE extent')
        # WLINK can omit trailing zeroes from the last data page.
        payloads[obj] = blob[pos:pos+size].ljust(size, b'\0')
    return objects, payloads


def resolve(modules, layout, symbols):
    exports, local = {}, {}
    for name, (module, publics, _) in modules.items():
        sections, entries, _, _ = module
        rows = layout[name]
        check([(s['name'], s['cls'], len(s['data'])) for s in sections[1:len(rows)+1]]
              == [(s, cls, size) for s, cls, _, _, size in rows], 'Segment mismatch in ' + name)
        # /d1+ appends Watcom debugging information. The complete OMF
        # is checked before this point. Only the loadable prefix is in the map.
        for s in sections[len(rows)+1:]:
            check((s['name'], s['cls']) in (('$$SYMBOLS', 'DEBSYM'), ('$$TYPES', 'DEBTYP')),
                  'Unmapped segment in ' + name)
        local[name] = {}
        for seg, offset, symbol in entries:
            check(0 < seg <= len(rows), 'Symbol outside mapped segments in ' + name)
            _, _, obj, base, _ = rows[seg - 1]
            private = (seg, offset, symbol) not in publics
            scope = local[name] if private else exports
            check(symbol not in scope, 'Duplicate definition ' + symbol)
            scope[symbol] = [obj, base + offset]
            symbols[name, symbol, obj, base + offset, private] -= 1
    check(not any(symbols.values()), 'Map definition or visibility mismatch')
    return exports, local


def native_order(records):
    """WLINK visits modules in response order, even when DATA addresses decrease."""
    def page_key(row):
        return row[0], row[1] // PAGE

    result = []
    for (obj, page), group in groupby(sorted(records, key=page_key), key=page_key):
        rows = [(kind, flags, site % PAGE, target, offset)
                for _, site, kind, flags, target, offset in group]
        result.extend((obj, page * PAGE + site, kind, flags, target, offset)
                      for kind, flags, site, target, offset in watcom_blocks(rows))
    return result


def check_initializers(layout, exports, names):
    members = [n for n in gravis_entries.MEMBERS if n in names]
    check(members == [n for n in names if n in members], 'Reordered Gravis initializer members')
    owner, address = exports['Gf1InitStart']
    for name in members:
        record, = [row for row in layout[name] if row[0] == '_GF1INIT']
        check(record == ('_GF1INIT', 'DATA', owner, address, 6), 'Gravis table gap at ' + name)
        address += 6
    check(exports['Gf1InitEnd'] == [owner, address], 'Unexpected Gravis table boundary')


def check_crt_state(modules, target):
    """Compare new startup contributions at the original symbols, after doctor()."""
    units = {r['name']: r['targets'][target] for r in registrations() if target in r['targets']}
    objects = json.loads((INPUTS / 'versions.json').read_bytes())[target]['objects']
    rows = json.loads((INPUTS / 'runtime-layout.json').read_bytes())[target]
    blob = (ROOT / 'out' / target / 'GAME.EXE').read_bytes()
    le, = unpack_from('<I', blob, 0x3c)
    pages, = unpack_from('<I', blob, le + 0x80)
    bindings = {}
    for name in ('chk8087', 'stkfree', 'psp', 'd_getvec', 'd_setvec', 'getche'):
        for symbol, pair in units[name]['bindings'].items():
            check(bindings.setdefault(symbol, pair) == pair, 'Conflicting CRT address ' + symbol)

    def code(name, symbol):
        module = modules[name][0]
        offset, = [pos for i, pos, label in module[1] if i == 1 and label == symbol]
        return [1, units[name]['address'] - objects[0][1] + offset]

    bindings['__chk8087_'] = code('chk8087', '__chk8087_')
    bindings['_do_nothing_'] = code('noop', '_do_nothing_')
    env, = [r for r in rows if r['source'] == 'environment_runtime']
    bindings['@segment:_TEXT'] = [1, env['address'] - objects[0][1]]
    bindings['__null_FPE_rtn'] = bindings['@segment:_TEXT']
    sites = {r['address'] + off: tuple(record) for r in rows if r.get('object') == 3
             for off, *record in r.get('relocations', ())}
    entry, = [address for address, record in sites.items()
              if list(record[2:]) == bindings['__chk8087_']]

    def verify(name, index, anchor, size):
        module, public, _ = modules[name]
        if anchor is None:
            check(module[0][index]['name'] == 'XI', 'Missing CRT initializer segment')
            obj, address = 3, entry - 2
        else:
            obj, offset = bindings[anchor]
            pos, = [p for i, p, label in module[1] if label == anchor and i == index]
            address = objects[obj - 1][1] + offset - pos
            check(((index, pos, anchor) in public) == (obj == 3), 'CRT scope ' + anchor)
        section = dict(section=index, object=obj, address=address, size=size, bindings=bindings)
        payload, records = link_section(section, module, objects)
        _, base, _, first, count, _ = objects[obj - 1]
        start = pages + (first - 1) * PAGE + address - base
        check(0 <= address - base <= count * PAGE - size
              and payload == blob[start:start + size], 'CRT control differs for ' + name)
        expected = [(a, r) for a, r in sites.items() if address <= a < address + size]
        check(list(records.items()) == expected, 'CRT startup bindings differ for ' + name)

    verify('crwd386', 1, '__null_FPE_rtn', 1)
    verify('crwd386', 2, '__no87', 65)
    verify('_8087386', 2, '__8087', 2)
    verify('_8087386', 4, None, 6)
    verify('fpucw', 4, '__8087cw', 2)
    verify('noop', 4, '___Save8087', 8)


def check_externals(modules, exports, private):
    # An EXTDEF can request a startup member without a single FIXUPP.
    for name, (module, _, _) in modules.items():
        missing = set(module[2][1:]).difference(exports, private[name])
        check(not missing, f'Unresolved externals in {name}: {sorted(missing)}')


def verify_image(stage, image, controls, reloc):
    providers = core_link.providers(image)
    names = list(providers)
    modules = {}
    for name in names:
        module = build_crt.inspect_module((stage / (name + '.obj')).read_bytes())
        if name not in core_link.CRT_STATE:
            check(module == controls[name], 'Native object differs for ' + name)
        modules[name] = module
    target, = [k for k, v in core_link.IMAGES.items() if v == image]
    check_crt_state(modules, target)
    layout, symbols = read_map((stage / (image + '.map')).read_text(), names, providers)
    exports, private = resolve(modules, layout, symbols)
    check_externals(modules, exports, private)
    if 'gf1ainit' in names:
        check_initializers(layout, exports, names)
    blob = (stage / (image + '.exe')).read_bytes()
    info = reloc.le_summary(blob)
    check(not info['issues'] and not info['cross_page_sites'], 'Unexpected split LE record')
    objects, payloads = read_image(blob, info)
    check(list(unpack_from('<2I', blob, info['header_offset'] + 0x18)) == exports['strpbrk_'],
          'Unexpected link-only entry')
    expected, occupied = [], {1: set(), 2: set()}
    calls = bss = 0
    for name, (module, _, _) in modules.items():
        sections, _, _, operands = module
        bindings = {**exports, **private[name]}
        for fixup in operands:
            if len(layout[name]) < fixup.segment < len(sections):
                continue  # resolve() verified these trailing debug segments.
            check(0 < fixup.segment < len(sections) and
                  sections[fixup.segment]['cls'] in ('CODE', 'DATA') and
                  fixup.offset + fixup.width <= len(sections[fixup.segment]['data']),
                  'Invalid relocated section or field in ' + name)
            method, index = fixup.target
            if method == 0:
                check(0 < index <= len(layout[name]), 'Target outside loadable segments in ' + name)
                seg, _, obj, offset, _ = layout[name][index - 1]
                bindings['@segment:' + seg] = [obj, offset]
            calls += int(fixup.relative)
        for i, (seg, cls, obj, offset, size) in enumerate(layout[name], 1):
            if not size:
                continue
            check((i == 1 and cls == 'CODE' and obj == 1) or
                  (cls in ('DATA', 'BSS') and obj == 2), 'Unexpected segment owner')
            check(occupied[obj].isdisjoint(range(offset, offset + size)), 'Overlapping segments')
            occupied[obj].update(range(offset, offset + size))
            if cls == 'BSS':
                data = sections[i]['data']
                check(not any(data), 'Initialized BSS in ' + name)
                bss += size
            else:
                # Evaluate CODE and initialized DATA at the observed map addresses.
                # No production placements or relocation inventories are consulted.
                base = objects[obj - 1][1]
                row = dict(section=i, address=base + offset, size=size, object=obj, bindings=bindings)
                data, sites = link_section(row, module, objects)
                expected.extend((obj, site - base, *record) for site, record in sites.items())
            check(data == payloads[obj][offset:offset+size], f'{image} differs at {name}:{seg}')
    actual = [(r['object'], r['object_offset'], r['source_type'], r['flags'],
               r['target']['object'], r['target']['offset']) for r in reloc.extract(blob, 'le')]
    check(actual == native_order(expected) and info['records'] == len(expected), 'Ordered LE records differ')
    return dict(sha256=info['sha256'], modules=len(names), code_bytes=len(occupied[1]),
                data_bytes=len(occupied[2]) - bss, bss_bytes=bss,
                relative_calls=calls, le_records=len(expected))


def verify(stages, build, rekit):
    check(len(set(stages + [build])) == 3, 'Use two distinct clean stages and separate controls')
    check(rekit.name == 'rekit.py' and rekit.is_file(), 'Supply a trusted matching-decomp rekit.py')
    sys.path.insert(0, str(rekit.parent))
    import reloc
    import reloc_omf
    doctor(build)
    paths, flags = core_link.inputs({u['name']: u for u in registrations()}, staged_sources(load_units()))
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    controls = {}
    nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
    with TemporaryDirectory() as scratch:
        sources = {n: 'src/audio/' + n + '.asm' for n in core_link.object_names('retail')
                   if n in core_link.GF_ASSEMBLY}
        for name, (blob, _) in assemble(nasm, scratch, sources).items():
            if name in gravis_entries.MEMBERS:
                gravis_entries.entry(blob)
            controls[name] = build_crt.inspect_module(blob)
    for name in core_link.object_names('retail'):
        if name in controls or name in core_link.CRT_STATE:
            continue
        if name in build_crt.SOURCES:
            hashes = {build_crt.placement(manifest, k, name)['sha256'] for k in core_link.IMAGES}
            digest, = hashes
            path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
            check(sha256(path.read_bytes()).hexdigest() == digest, 'Assembly control changed')
        else:
            path = build / (core_link.unit_name(name) + '.obj')
        controls[name] = build_crt.inspect_module(path.read_bytes())
    results = []
    libraries = []
    mact = []
    for stage in stages:
        check((stage / 'result.txt').read_text().strip() == 'PASS', 'Incomplete WMAKE run')
        check(not re.search(r'\b(?:wcc386|wasm|wlib|wlink)\b', (stage / 'repeat.log').read_text(), re.I),
              'Unchanged inputs triggered a rebuild')
        members = [name for name, source in core_link.providers('retail').items() if source == 'audio.lib']
        check_archive(stage, members, reloc_omf)
        libraries.append(check_build_library(stage, reloc_omf))
        mact.append(check_mact_library(stage, build, reloc_omf))
        for path in paths:
            if path.name not in ('tools.json', 'build.ps1'):
                nested = path.parent == ROOT / 'src/audio' and path.suffix in ('.inc', '.asm')
                copy = (stage / 'audio' if nested else stage) / path.name
                check(copy.read_bytes() == path.read_bytes(), 'Stale source ' + path.name)
        for name, pin in json.loads((core_link.CORE / 'tools.json').read_bytes()).items():
            check(sha256((stage / 'binw' / name).read_bytes()).hexdigest() == pin, 'Tool changed ' + name)
        results.append({tag: verify_image(stage, tag, controls, reloc) for tag in core_link.IMAGES.values()})
    check(results[0] == results[1], 'Clean images differ')
    check(libraries[0] == libraries[1], 'Clean Build library contributions differ')
    check(mact[0] == mact[1], 'Clean MACT library contributions differ')
    return dict(inputs_sha256=core_link.input_digest(paths, flags), images=results[0],
                build_library=libraries[0], mact_library=mact[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stages', nargs=2, type=Path)
    parser.add_argument('--build', type=Path, default=ROOT / 'work/restoration-build')
    parser.add_argument('--rekit', type=Path, required=True)
    parser.add_argument('--write', action='store_true', help='record the verified trial for coverage')
    args = parser.parse_args()
    evidence = verify([p.resolve() for p in args.stages], args.build.resolve(), args.rekit.resolve())
    if args.write:
        core_link.REPORT.write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8', newline='\n')
    else:
        check(evidence == json.loads(core_link.REPORT.read_bytes()), 'Stale native evidence')
    print(json.dumps(evidence, indent=2))
