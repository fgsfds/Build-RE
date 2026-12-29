"""Verify two completed WMAKE trials. Never construct or edit their images."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import re
from struct import unpack_from
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
import build_crt
import core_link
from c_restoration import registrations
from link_omf import INPUTS, link_section
from restoration_build import ROOT, load_units, staged_sources
from restore import doctor


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_map(text, names):
    """Read the contribution of each object, including zero-length boundaries."""
    public, segments = text.split('Module Segments')
    modules = {}
    symbols = Counter()
    for line in public.split('Memory Map')[1].splitlines():
        if line.startswith('Module: '):
            name = line.split()[1].split('.obj(')[0]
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
        check([(s['name'], s['cls'], len(s['data'])) for s in sections[1:]]
              == [(s, cls, size) for s, cls, _, _, size in rows], 'Segment mismatch in ' + name)
        local[name] = {}
        for seg, offset, symbol in entries:
            _, _, obj, base, _ = rows[seg - 1]
            private = (seg, offset, symbol) not in publics
            scope = local[name] if private else exports
            check(symbol not in scope, 'Duplicate definition ' + symbol)
            scope[symbol] = [obj, base + offset]
            symbols[name, symbol, obj, base + offset, private] -= 1
    check(not any(symbols.values()), 'Map definition or visibility mismatch')
    return exports, local


def verify_image(stage, image, controls, reloc):
    names = core_link.object_names(image)
    modules = {}
    for name in names:
        module = build_crt.inspect_module((stage / (name + '.obj')).read_bytes())
        check(module == controls[name], 'Native object differs for ' + name)
        modules[name] = module
    layout, symbols = read_map((stage / (image + '.map')).read_text(), names)
    exports, private = resolve(modules, layout, symbols)
    blob = (stage / (image + '.exe')).read_bytes()
    info = reloc.le_summary(blob)
    check(not info['issues'] and not info['cross_page_sites'], 'Unexpected split LE record')
    objects, payloads = read_image(blob, info)
    check(list(unpack_from('<2I', blob, info['header_offset'] + 0x18)) == exports['strpbrk_'],
          'Unexpected link-only entry')
    expected, occupied = [], {1: set(), 2: set()}
    calls = 0
    for name, (module, _, _) in modules.items():
        sections, _, _, operands = module
        bindings = {**exports, **private[name]}
        for fixup in operands:
            check(fixup.segment == 1, 'Unhandled relocated data in ' + name)
            method, index = fixup.target
            if method == 0:
                seg, _, obj, offset, _ = layout[name][index - 1]
                bindings['@segment:' + seg] = [obj, offset]
            calls += int(fixup.relative)
        for i, (seg, cls, obj, offset, size) in enumerate(layout[name], 1):
            if not size:
                continue
            check((i == 1 and cls == 'CODE' and obj == 1) or
                  (i != 1 and cls == 'DATA' and obj == 2), 'Unexpected segment owner')
            check(occupied[obj].isdisjoint(range(offset, offset + size)), 'Overlapping segments')
            occupied[obj].update(range(offset, offset + size))
            if i == 1:
                # Evaluate the qualified object at the observed map address,
                # independently of the production address/relocation inventories.
                base = objects[obj - 1][1]
                row = dict(section=i, address=base + offset, size=size, object=obj, bindings=bindings)
                data, sites = link_section(row, module, objects)
                expected.extend((obj, site - base, *record) for site, record in sites.items())
            else:
                data = sections[i]['data']
            check(data == payloads[obj][offset:offset+size], f'{image} differs at {name}:{seg}')
    actual = [(r['object'], r['object_offset'], r['source_type'], r['flags'],
               r['target']['object'], r['target']['offset']) for r in reloc.extract(blob, 'le')]
    check(actual == sorted(expected) and info['records'] == len(expected), 'Ordered LE records differ')
    return dict(sha256=info['sha256'], modules=len(names), code_bytes=len(occupied[1]),
                data_bytes=len(occupied[2]), relative_calls=calls, le_records=len(expected))


def verify(stages, build, rekit):
    check(len(set(stages + [build])) == 3, 'Use two distinct clean stages and separate controls')
    check(rekit.name == 'rekit.py' and rekit.is_file(), 'Supply a trusted matching-decomp rekit.py')
    sys.path.insert(0, str(rekit.parent))
    import reloc
    doctor(build)
    paths, flags = core_link.inputs({u['name']: u for u in registrations()}, staged_sources(load_units()))
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    controls = {}
    for name in core_link.object_names('retail'):
        if name in build_crt.SOURCES:
            hashes = {build_crt.placement(manifest, k, name)['sha256'] for k in core_link.IMAGES}
            digest, = hashes
            path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
            check(sha256(path.read_bytes()).hexdigest() == digest, 'Assembly control changed')
        else:
            path = build / (name + '.obj')
        controls[name] = build_crt.inspect_module(path.read_bytes())
    results = []
    for stage in stages:
        check((stage / 'result.txt').read_text().strip() == 'PASS', 'Incomplete WMAKE run')
        check(not re.search(r'\b(?:wcc386|wasm|wlink)\b', (stage / 'repeat.log').read_text(), re.I),
              'Unchanged inputs triggered a rebuild')
        for path in paths:
            if path.name not in ('tools.json', 'build.ps1'):
                check((stage / path.name).read_bytes() == path.read_bytes(), 'Stale source ' + path.name)
        for name, pin in json.loads((core_link.CORE / 'tools.json').read_bytes()).items():
            check(sha256((stage / 'binw' / name).read_bytes()).hexdigest() == pin, 'Tool changed ' + name)
        results.append({tag: verify_image(stage, tag, controls, reloc) for tag in core_link.IMAGES.values()})
    check(results[0] == results[1], 'Clean images differ')
    return dict(inputs_sha256=core_link.input_digest(paths, flags), images=results[0])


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
