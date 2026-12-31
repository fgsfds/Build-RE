"""Verify the multi-segment inventory, sprite movement and height trial."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from struct import unpack_from
import sys

from verify import DEMO, report, require
from linked_contexts import coverage, run_checks

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_identity import records
from verify_c_leaf import (CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, bind_section_branches, parsed_leaf_object, verify_leaf_relocations)

IMAGES = {
    11392: 'ce9c54a12a6823015006ccc86aa7da1cb7c5efaa53484b5ead5c55dbafe41de7',
    10832: '55ddcc9e0af8ba1f8e6b81b50a76c77a9e8e928083f36c93c01b5c0403367c06',
}
RANGES = [(0x11628, 2092, 83), (0x197f8, 17, 0), (0x1980a, 1013, 29),
          (0x19c07, 81, 3), (0x19c5c, 4, 0), (0x19c63, 26, 0),
          (0x38c06, 2, 0), (0x38c0e, 7, 1)]
UNITS = ('ivpanel', 'ivaction', 'ivcells', 'ivgroups', 'ivmasks', 'ivarrows',
         'invpan', 'invscrl', 'invgrid', 'invdraw', 'invdrop', 'invpick',
         'pathmove', 'mvlimit', 'mvprobe', 'mvturn', 'mvoff', 'mnhgtadd')
STORAGE = (0, 77312, 424240, 496144, 2048032, 2113696, 2293920, 2605984, 2663168)
PARTS = tuple(f'pd{i:02d}' for i in range(8))
HOST = ('absolute_int_', 'absolute_long_', 'cansee_', 'change_sprite_sector_', 'clipmove_',
        'draw_tile_', 'getangle_', 'inventory_absolute_', 'inventory_check_grid_cell_',
        'inventory_choose_highlight_', 'inventory_cursor_draw_', 'inventory_highlight_group_check_',
        'inventory_loop_column_check_', 'inventory_loop_row_check_', 'inventory_ordinary_cell_',
        'inventory_start_grid_row_', 'inventory_start_highlight_group_', 'play_sound_', 'random_value_',
        'rotatesprite_', 'select_item_', 'updatesector_')
CLEANUP = {'cansee_': 16, 'clipmove_': 24, 'draw_tile_': 32}
TARGETS = {}
SERVICES = b''
for service in HOST:
    TARGETS[service] = 0x4b4c + len(SERVICES)
    SERVICES += b'\xcc\xc2' + CLEANUP[service].to_bytes(2, 'little') if service in CLEANUP else b'\xcc\xc3'


class Panel:
    objects = (*UNITS, 'pnlcall', *PARTS, 'strstart')
    interval_count = 379
    ranges = RANGES


def image(stage, rekit):
    exe = stage / 'panel.exe'
    raw = exe.read_bytes()
    header = unpack_from('<I', raw, 60)[0]
    require(sha256(raw).hexdigest() == IMAGES.get(header), 'Changed panel executable')
    le = report(rekit, 'le-summary', exe)
    require(not le['issues'] and le['sha256'] == IMAGES[header] and le['target_widths'] == {'2': 356, '4': 360}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (5, 3, 716, 716),
            'Wrong panel page or record count')
    table = header + unpack_from('<I', raw, header + 64)[0]
    require([unpack_from('<II', raw, table + i * 24) for i in range(3)] ==
            [(19867, 0x10000), (STORAGE[-1], 0x20000), (8192, 0x2b0000)], 'Changed LE objects')
    page = le['layout']['data_pages']
    body = raw[page['offset']:page['offset'] + page['bytes']]
    require(len(body) == 19867 and body[0x4b4a:0x4b86] ==
            bytes(2) + SERVICES + bytes.fromhex('00 00 66 b8 00 4c cd 21'), 'Wrong services or exit')
    return body, header, report(rekit, 'relocs', exe)


def symbols(stage):
    """Identify symbols by owner. Two segments can share a name within one object."""
    lines = (stage / 'panel.map').read_text('ascii').splitlines()
    owners = {}
    for line in lines:
        if line.startswith('Module:'):
            match = re.fullmatch(r'Module: (\w+)\.obj\(([\w.]+)\)', line)
            require(match and match[1] not in owners, f'Unexpected module {line}')
            name = match[1]
            expected = 'pnldata.asm' if name in PARTS else name if name in UNITS else name + '.asm'
            require(match[2] == expected, f'Changed object owner {name}')
            owners[name] = {}
        point = re.fullmatch(r'000([12]):([0-9a-fA-F]{8})[ *+] +(\w+)', line)
        if point:
            require(owners and point[3] not in owners[name], 'Duplicate symbol in map')
            owners[name][point[3]] = int(point[1]), int(point[2], 16)
    require(tuple(owners) == Panel.objects and not list(stage.rglob('*.lib'))
            and owners['pnlcall'] == {name: (1, at) for name, at in TARGETS.items()}
            and owners['strstart'] == {'strstart': (1, 0x4b80)}, 'Unexpected panel modules or services')
    host, labels = read_object((stage / 'pnlcall.obj').read_bytes())
    require(host[1]['data'] == SERVICES
            and labels == [(1, at - 0x4b4c, name) for name, at in TARGETS.items()], 'Changed service object')
    exit_code, exit_labels = read_object((stage / 'strstart.obj').read_bytes())
    require(exit_code[1]['data'] == bytes.fromhex('66 b8 00 4c cd 21') and exit_labels == [(1, 0, 'strstart')]
            and len(exit_code[3]['data']) == 8192, 'Wrong trial entry or stack')
    fields = {}
    for part, start, end in zip(PARTS, STORAGE[:-1], STORAGE[1:], strict=True):
        sections, labels = read_object((stage / (part + '.obj')).read_bytes())
        require(not sections[1]['data'] and not sections[2]['data'] and sections[3]['name'] == '_BSS'
                and len(sections[3]['data']) == end - start and labels and len(labels) == len(owners[part]),
                f'Unexpected panel state in {part}')
        for seg, offset, name in labels:
            require(seg == 3 and name not in fields and 0 <= offset < min(65536, end - start)
                    and owners[part][name] == (2, start + offset) and start + offset == DATA_OFFSETS[name],
                    f'Bad state offset for {name}')
            fields[name] = start + offset
    require(len(fields) == 35, 'Incomplete panel state')
    return lines, owners, fields


def placements(unit, lines, owners, segments, public):
    # The verbose map lists contributions in SEGDEF order. invgrid, invdraw
    # and invdrop each contribute two different sections named _TEXT.
    starts = [i for i, line in enumerate(lines) if line.startswith(unit + ' ') and 'CODE' in line]
    require(len(starts) == 1, f'Missing or duplicate map entry for {unit}')
    bases = {}
    for index, segment in enumerate(segments[1:], 1):
        row = lines[starts[0] + index - 1].split()
        expected = ([unit] if index == 1 else []) + [segment['name'], segment['cls']]
        require(row[:-3] == expected and row[-2] == '!'
                and int(row[-1], 16) == len(segment['data']), f'Changed segment in {unit}')
        obj, at = (int(v, 16) for v in row[-3].split(':'))
        if segment['data']:
            require(obj == 1 and segment['cls'] == 'CODE', 'Unexpected non-code contribution')
            bases[index] = at
    require({name: (1, bases[seg] + pos) for seg, pos, name in public} == owners[unit]
            and len(public) == len(owners[unit]), f'Public offset changed in {unit}')
    return bases


def data_records(blob, segments):
    chunks = []
    for row in records(blob):
        require(not sum(row) & 255, 'Bad OMF checksum')
        if row[0] in (0xa0, 0xa1):
            prefix = 8 if row[0] == 0xa1 else 6
            seg = row[3]
            start = int.from_bytes(row[4:prefix], 'little')
            end = start + len(row) - prefix - 1
            require(0 < seg < len(segments) and segments[seg]['data'][start:end] == row[prefix:-1],
                    'Unexpected LEDATA record')
            chunks.append((seg, start, end))
    return chunks


def operands(blob, parsed, bases, state, body, early):
    """Resolve every operand before selecting any original instruction range."""
    segments, _, externals, groups, fixups = parsed
    chunks = data_records(blob, segments)
    expected = {k: bytearray(segments[k]['data']) for k in bases}
    order, calls, used = {}, {}, set()
    for seq, fix in enumerate(fixups):
        seg, offset = fix.segment, fix.offset
        at = bases[seg] + offset
        field = range(at, at + 4)
        require(fix.frame == (1, 2) and 2 in groups and fix.width == 4 and fix.location == 9
                and fix.target[0] == 2 and 0 < fix.target[1] < len(externals)
                and not fix.displacement and used.isdisjoint(field), 'Unexpected compiler fixup')
        used.update(field)
        owners = [i for i, (k, lo, hi) in enumerate(chunks) if seg == k and lo <= offset <= hi - 4]
        require(len(owners) == 1, 'Split or repeated LEDATA operand')
        name = externals[fix.target[1]]
        data = expected[seg]
        bias = unpack_from('<i', data, offset)[0]
        if fix.relative:
            require(name in TARGETS and not bias and offset > 0 and
                    (data[offset - 1] in (0xe8, 0xe9) or data[offset - 2:offset] in
                     (b'\x0f\x8e', b'\x0f\x8d', b'\x0f\x84')), f'Unexpected transfer to {name}')
            value = TARGETS[name] - (at + 4)
            calls[at] = name
        else:
            require(name in state, f'Unknown data reference {name}')
            value = state[name] + bias
            require(0 <= value < STORAGE[-1], 'Out-of-range state address')
            # Both versions traverse LEDATA in file order. 10.0 visits
            # the fixups belonging to one record in reverse order.
            order[at] = (owners[0], -seq if early else seq, value)
        data[offset:offset+4] = (value & 0xffffffff).to_bytes(4, 'little')
    for seg, start in bases.items():
        require(body[start:start + len(expected[seg])] == expected[seg], 'Incorrect linked segment')
    return {at: order[at][2] for at in sorted(order, key=order.get)}, calls


def check_slices(blob, parsed, bases, body, demo, pointers):
    segments, public, externals, _, fixes = parsed
    symbols = {name: (seg, offset) for seg, offset, name in public}
    for key, (name, lo, hi, extent) in LEAF_CODE_SLICES.items():
        if name not in symbols:
            continue
        seg, offset = symbols[name]
        raw, size = LEAVES[key]
        address = raw - 0x25600
        require(0 <= lo < hi <= extent and hi - lo == size and offset + extent <= len(segments[seg]['data']),
                f'Incorrect compiler extent for {key}')
        code, refs = bind_leaf_details(blob, key, DATA_OFFSETS, address=address,
                                       functions=FUNCTION_ADDRESSES, absolute_code=CODE_OFFSETS)
        verify_leaf_relocations(code, refs, pointers, address)
        require(code == demo[raw:raw + size], f'Changed original {key}')
        start = bases[seg] + offset
        routine = bytearray(body[start:start + extent])
        items = [f for f in fixes if f.segment == seg and offset <= f.offset < offset + extent]
        occupied = {f.offset - offset + i for f in items for i in range(4)}
        bind_section_branches(routine, name, address - lo, FUNCTION_ADDRESSES, occupied, lo, hi)
        actual, fields = routine[lo:hi], {}
        for fix in items:
            rel = fix.offset - offset - lo
            if rel + 4 <= 0 or rel >= size:
                continue
            require(0 <= rel <= size - 4, f'Split field in {key}')
            symbol = externals[fix.target[1]]
            if fix.relative:
                require(address + rel + 4 + unpack_from('<i', code, rel)[0] == FUNCTION_ADDRESSES[symbol],
                        f'Wrong independent destination in {key}')
                actual[rel:rel+4] = code[rel:rel+4]
            else:
                fields[rel] = unpack_from('<I', actual, rel)[0]
        require(actual == code and fields == refs, f'Changed literal, branch or state in {key}')
        yield address, size, len(refs)


def page_order(writes, rows):
    # Each LE page stores whole blocks in reverse allocation order. A
    # relocation uses five fixed bytes and a two- or four-byte target.
    order = []
    for page in range(5):
        groups, used = [[]], 0
        for at, value in writes.items():
            if at // 4096 != page:
                continue
            require(at % 4096 <= 4092, 'Unexpected cross-page operand')
            width = 2 if value < 65536 else 4
            if used + 5 + width > 512:
                groups.append([])
                used = 0
            groups[-1].append((at, value, width))
            used += 5 + width
        order.extend(item for group in reversed(groups) for item in group)
    require(len(rows) == len(order) == 716, 'Wrong relocation count')
    for index, ((at, value, width), row) in enumerate(zip(order, rows, strict=True)):
        require(row['object'] == 1 and row['kind'] == 'LE:7' and row['width'] == 4 and not row['addend']
                and row['target_width'] == width and row['object_offset'] == at
                and (row['page'], row['page_offset']) == divmod(at, 4096)
                and row['target'] == {'object': 2, 'offset': value}, f'Incorrect loader record {index}')


def verify(spec, stage, rekit, reference, controls):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Wrong demo')
    pointers = read_le_fixups(demo)['pointers']
    body, header, rows = image(stage, rekit)
    lines, owners, state = symbols(stage)
    writes, calls, spans, sections, entries = {}, {}, [], [], {}
    for unit in UNITS:
        file = unit + '.obj'
        blob = (stage / file).read_bytes()
        parsed = parsed_leaf_object(blob)
        require(parsed == parsed_leaf_object((controls / file).read_bytes()), f'Changed compiler context {unit}')
        segments, public = parsed[:2]
        bases = placements(unit, lines, owners, segments, public)
        for seg, base in bases.items():
            sections.append((base, base + len(segments[seg]['data'])))
        if 1 in bases:
            entries[unit] = bases[1], len(segments[1]['data'])
        fields, transfers = operands(blob, parsed, bases, state, body, header == 10832)
        writes.update(fields)
        calls.update(transfers)
        spans.extend(check_slices(blob, parsed, bases, body, demo, pointers))
    cursor = 0
    for start, end in sorted(sections):
        if cursor == 0x4b4a:
            cursor = 0x4b86  # The aligned service group and DOS exit.
        require(cursor == start < end, 'Gap or overlap between CODE sections')
        cursor = end
    require(cursor == len(body) and len(sections) == 46 and sum(len(owners[u]) for u in UNITS) == 170,
            'Incomplete compiler coverage')
    require(len(calls) == 187 and Counter(body[at - 1] for at in calls) ==
            {0xe8: 176, 0xe9: 4, 0x8e: 3, 0x8d: 2, 0x84: 2}, 'Wrong transfer counts')
    coverage(spec, spans)
    page_order(writes, rows)
    return (dict(image=IMAGES[header], code=sum(n for _, n, _ in RANGES), sites=sum(k for _, _, k in RANGES),
                 records=len(rows), branches=len(calls), linker='10.0' if header == 10832 else '10.5'),
            (body, writes, entries))


if __name__ == '__main__':
    from panel_cases import check
    run_checks(Panel, __doc__, check, verifier=verify)
