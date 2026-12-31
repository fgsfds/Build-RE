"""Verify the three far driver helpers and ten distinct audio boundary entries."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from le_fixups import read_le_fixups
from match_objects import read_object
from verify_c_leaf import LEAVES

IMAGES = {
    11392: 'c006bbd2f817bfc37a30fa2c5b7d5f49b26972e20848c6035d0a61ab3f2b5880',
    10832: 'e793cc6a28da623fecc510986f9025270ec64aff8a4e540af4a0ebe4b1594df1',
}
UNITS = ('audglue', 'hmimark', 'tvnoop', 'audrefs', 'strstart')
# Linked offset, original address, size, exact assembly control and offset.
DRIVER = {
    'copy_far_driver_interface_raw': (0, 0x665ab, 58, 'dpmi_audio_buffer', 43),
    'probe_windows_driver_value': (58, 0x66822, 42, 'audio_driver_commands', 481),
    'free_audio_selector': (100, 0x66b1b, 42, 'audio_driver_commands', 1242),
}
# In pointer table order. The compiler emits the named CODE segments in reverse
# declaration order within each module. The last column counts demo references.
MARKERS = {
    'audio_empty_range_stub_64cfc_': ('hmimark', 161, 4),
    'audio_backend_region_start_': ('hmimark', 160, 4),
    'audio_empty_range_stub_66b74_': ('hmimark', 159, 4),
    'audio_empty_range_stub_67005_': ('hmimark', 158, 2),
    'audio_input_region_start_': ('hmimark', 157, 4),
    'audio_input_region_end_': ('hmimark', 156, 2),
    'audio_output_region_start_': ('hmimark', 155, 4),
    'audio_output_region_end_': ('hmimark', 154, 2),
    'timer_vector_noop_': ('tvnoop', 163, 2),
    'audio_helper_region_end_': ('tvnoop', 162, 2),
}
RANGES = [(address, size, 0) for _, address, size, _, _ in DRIVER.values()]
RANGES.extend((LEAVES[name][0] - 0x25600, 1, 0) for name in MARKERS)


def load(stage, rekit):
    exe = stage / 'marks.exe'
    blob = exe.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / 'marks.map'
    require(sha256(blob).hexdigest() == IMAGES.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown link or library')
    args = (['--wlink-100', *(stage / (u + '.obj') for u in UNITS)] if header == 10832
            else ['--wlink-omf', stage / 'audrefs.obj'])
    le = report(rekit, 'le-summary', exe, '--wlink-map', link_map, *args)
    order = le['wlink_order']
    require(not le['issues'] and le['sha256'] == IMAGES[header] and le['target_widths'] == {'2': 10}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (2, 3, 10, 10)
            and not order['diagnostics'] and order['match'] and order['records'] == 10
            and order['model'] == ('10.0' if header == 10832 else '10.5'), 'Wrong loader records')
    objects = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<II', blob, objects + i * 24) for i in range(3)] ==
            [(164, 0x10000), (44, 0x20000), (8192, 0x30000)], 'Changed LE objects')
    page = le['layout']['data_pages']
    payload = blob[page['offset']:]
    require(len(payload) == page['bytes'] == 4096 + 41 and payload[-1] == 10, 'Changed pointer table')
    return header, payload[:164], payload[4096:]


def mapped(stage, rekit, header, data=False):
    names = ('audrefs',) if data else UNITS[:3]
    objects = [stage / (n + '.obj') for n in names]
    options = ['--data', '--object', '2', '--segment', '_DATA'] if data else ['--all-code']
    proof = report(rekit, 'omf-candidates', stage / 'marks.exe', *objects, *options, '--fixup-order',
                   '--min-literal-bytes', '1', '--wlink-map', stage / 'marks.map', '--require-clean-map')
    link = proof['wlink_map']
    counts = (1, 1, 10) if data else (12, 14, 0)
    require(proof['image_sha256'] == IMAGES[header] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == counts,
            'Incomplete WLINK map')
    for path, row in zip(objects, proof['inputs'], strict=True):
        blob = path.read_bytes()
        segments, publics = read_object(blob)
        require(sha256(blob).hexdigest() == row['sha256'] and not row['skipped'], f'Changed {path.name}')
        seen = set()
        for match in row['matches']:
            seg = match['segment']['segment']
            content = segments[seg]['data']
            positions = [p for p in match['placements'] if p['wlink']['supported']]
            require(len(positions) == 1 and seg not in seen and match['segment']['size'] == len(content)
                    and positions[0]['address'] == (0x20000 if data else 0x10000) + positions[0]['offset'],
                    f'Wrong segment placement in {path.name}')
            seen.add(seg)
            labels = [(name, offset) for s, offset, name in publics if s == seg]
            require(labels == [(p['name'], p['offset']) for p in match['publics'] if not p['local']],
                    f'Wrong public symbols in {path.name}')
            yield path.stem, content, labels, positions[0]
        require(seen == {i for i, s in enumerate(segments) if i and s['data']}, f'Missing {path.name} segment')


def instructions(code, groups, demo, pointers, controls):
    expected = {name: ('audglue', row[0]) for name, row in DRIVER.items()}
    expected.update({name: (unit, at) for name, (unit, at, _) in MARKERS.items()})
    expected['timer_vector_number_'] = ('tvnoop', 142)
    occupied, locations = set(), {}
    for unit, content, labels, pos in groups:
        start = pos['offset']
        span = range(start, start + len(content))
        require(not pos['bindings'] and occupied.isdisjoint(span) and code[span.start:span.stop] == content,
                f'Changed literal CODE in {unit}')
        occupied.update(span)
        for name, offset in labels:
            require(name not in locations and 0 <= offset < len(content), 'Duplicate or out-of-range entry')
            locations[name] = (unit, start + offset)
    require(locations == expected and occupied == set(range(145)) | set(range(154, 164)), 'Changed CODE layout')
    for name, (at, addr, size, source, offset) in DRIVER.items():
        body = code[at:at + size]
        require(body == demo[addr + 0x25600:addr + 0x25600 + size], f'Changed {name}')
        if controls:
            obj = (controls / 'asm' / (source + '.bin')).read_bytes()
            require(obj[offset:offset + size] == body, f'Assembly control differs for {name}')
    references = Counter(target for _, target in pointers.items())
    for name, (unit, at, count) in MARKERS.items():
        raw, size = LEAVES[name]
        require(size == 1 and code[at] == demo[raw] == 0xc3 and references[raw - 0x25600] == count,
                f'Wrong boundary or reference count for {name}')
        if controls:
            segments, publics = read_object((controls / (unit + '.obj')).read_bytes())
            segment, offset = next((s, o) for s, o, symbol in publics if symbol == name)
            require(segments[segment]['data'][offset] == code[at], f'Compiler control differs for {name}')
    for start, length, _ in RANGES:
        require(not pointers.between(start - 3, start + length), f'Unexpected demo fixup at {start:#x}')


def boundaries(header, data, groups, records):
    (_, content, labels, pos), = groups
    require(labels == [('_audio_boundaries', 0)] and content == bytes(40) + b'\x0a' and not pos['offset']
            and pos['fixup_order']['unique_sites'] == 10 and len(pos['bindings']) == 10,
            'Changed test table')
    entries = unpack_from('<10I', data)
    order = [24, 20, 16, 12, 8, 4, 0, 36, 32, 28] if header == 10832 else list(range(0, 40, 4))
    require([r['object_offset'] for r in records] == order, 'Changed LE write order')
    for i, (name, field) in enumerate(zip(MARKERS, pos['bindings'], strict=True)):
        target = MARKERS[name][1]
        require(field['site'] == 4 * i and field['frame'] == dict(group=2, name='FLAT')
                and not field['relative'] and not field['addend'] and field['object'] == 1
                and field['target'] == dict(external=name, local=False)
                and field['offset'] == entries[i] == target, f'Wrong table reference to {name}')
    for record in records:
        offset = record['object_offset']
        require(record['object'] == 2 and record['site'] == 0x20000 + offset and record['kind'] == 'LE:7'
                and record['width'] == 4 and not record['addend']
                and record['target'] == dict(object=1, offset=entries[offset // 4]), 'Redirected LE reference')
    return entries


def verify(stage, rekit, reference, controls=None):
    from marker_cases import exercise
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown demo')
    header, code, data = load(stage, rekit)
    instructions(code, mapped(stage, rekit, header), demo, read_le_fixups(demo)['pointers'], controls)
    entries = boundaries(header, data, mapped(stage, rekit, header, True), report(rekit, 'relocs', stage / 'marks.exe'))
    return dict(image=IMAGES[header], code=sum(size for _, size, _ in RANGES), sites=0,
                table_sites=len(entries), cpu=exercise(code, entries))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', required=True, type=Path)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--repeat', type=Path)
    args = parser.parse_args()
    result = verify(args.stage, args.rekit, args.reference, args.controls)
    if args.repeat:
        require(not args.repeat.samefile(args.stage), 'Use a fresh stage')
        for name in UNITS:
            obj = name + '.obj'
            require((args.stage / obj).read_bytes() == (args.repeat / obj).read_bytes(), f'Changed {obj}')
        require(result == verify(args.repeat, args.rekit, args.reference, args.controls), 'Changed repeat link')
    print(json.dumps(result, indent=2))
