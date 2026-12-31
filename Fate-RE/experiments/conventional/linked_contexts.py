"""Shared checks for compiler contexts linked into a standalone DOS/4G trial."""
import argparse
from dataclasses import dataclass, field
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from typing import Callable
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from le_fixups import read_le_fixups
from verify_c_leaf import (CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, bind_section_branches, parsed_leaf_object,
                           verify_leaf_relocations)

@dataclass(frozen=True)
class Trial:
    program: str
    images: dict
    size: int
    bss: int
    units: dict
    objects: tuple
    entries: dict
    tables: dict
    ranges: list
    storage: Callable
    widths: dict
    page_count: int
    site_count: int
    branch_count: int
    interval_count: int
    map_counts: tuple
    min_literal: int
    data: dict
    functions: dict
    local_symbols: dict = field(default_factory=dict)
    split_sites: tuple = ()
    jumps: dict = field(default_factory=dict)
    selected: dict = field(default_factory=dict)
    whole: dict = field(default_factory=dict)
    embedded: tuple = ()

    @property
    def record_count(self):
        return self.site_count + len(self.split_sites)


def loader(spec, stage, rekit):
    path = stage / (spec.program + '.exe')
    blob = path.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / (spec.program + '.map')
    require(sha256(blob).hexdigest() == spec.images.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown trial link or library')
    options = ['--wlink-map', link_map]
    if header == 10832:
        options.extend(['--wlink-100', *(stage / (name + '.obj') for name in spec.objects)])
    else:
        for name, (_, _, count, _) in spec.units.items():
            if count:
                options.extend(['--wlink-omf', stage / (name + '.obj')])
    le = report(rekit, 'le-summary', path, *options)
    order = le['wlink_order']
    require(not le['issues'] and not order['diagnostics'] and order['match'] and le['sha256'] == spec.images[header]
            and le['target_widths'] == spec.widths
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (
                spec.page_count, 3, spec.record_count, spec.site_count)
            and order['records'] == spec.record_count and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed trial loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(spec.size, 0x10000), (spec.bss, 0x20000), (8192, 0x2b0000)], 'Unexpected trial address space')
    page = le['layout']['data_pages']
    raw = blob[page['offset']:page['offset'] + page['bytes']]
    require(len(raw) == page['bytes'] == spec.size, 'Unexpected loader CODE extent')
    return le, raw


def ranges(spec, unit):
    public = spec.units[unit][3]
    for key, (name, start, end, extent) in LEAF_CODE_SLICES.items():
        if name in public and (not spec.selected or key in spec.selected[unit]):
            raw, length = LEAVES[key]
            offset = public[name]
            require(0 <= start < end <= extent and offset + extent <= spec.units[unit][1]
                    and end - start == length, f'Wrong trial range {key}')
            yield key, offset + start, raw - 0x25600, length
    for key in spec.whole.get(unit, ()):
        raw, length = LEAVES[key]
        require(public[key] + length <= spec.units[unit][1], f'Wrong whole routine extent for {key}')
        yield key, public[key], raw - 0x25600, length


def coverage(spec, selected):
    # Each original instruction and LE site must belong to exactly one context.
    require(len(selected) == spec.interval_count, 'Missing trial context or slice')
    blocks = sorted(selected, reverse=True)
    for address, size, count in spec.ranges:
        cursor, sites = address, 0
        while blocks and blocks[-1][0] < address + size:
            at, length, fields = blocks.pop()
            require(cursor == at and length > 0, f'Trial gap or overlap at {cursor:#x}')
            cursor += length
            sites += fields
        require((cursor, sites) == (address + size, count), f'Trial coverage changed at {address:#x}')
    require(not blocks, 'Extra trial slice')


def check_unit(spec, name, blob, match, native, demo, pointers, symbols):
    """Check every linked fixup, including those outside the credited intervals."""
    positions = [p for p in match['placements'] if p['wlink']['supported']]
    require(len(positions) == 1, f'{name} must have exactly one map-backed placement')
    pos = positions[0]
    start, size, absolute, public = spec.units[name]
    local = spec.local_symbols.get(name, {})
    providers = {(p['name'], p['local']): p['offset'] for p in match['publics'] if p['segment'] == 1}
    labels = {(k, False): v for k, v in public.items()}
    labels.update({(k, True): v for k, v in local.items()})
    require(sha256(blob).hexdigest() == match['sha256'] and pos['wlink']['supported']
            and (pos['address'], pos['offset'], match['segment']['size']) == (0x10000 + start, start, size)
            and providers == labels
            and pos['fixup_order']['unique_sites'] == absolute, f'{name} changed position')
    writes, calls, jumps = {}, {}, set()
    for row in pos['bindings']:
        place = start + row['site']
        key = row['target'].get('external')
        require(start <= place <= start + size - 4, f'{name} split operand')
        if key is None:
            require(row['target'] == dict(segment=1, name='_TEXT', size=size, **{'class': 'CODE'})
                    and not row['relative'] and row['object'] == 1 and 0 <= row['addend'] < size,
                    f'Bad local CODE operand in {name}')
            base = start
            writes[place] = (1, start + row['addend'])
        elif row['relative']:
            base = start + local[key] if row['target']['local'] else spec.entries[key]
            branch = (name, row['site'], key)
            opcode = b'\xe8'
            if branch in spec.jumps:
                jumps.add(branch)
                opcode = spec.jumps[branch]
            require(row['object'] == 1 and not row['addend']
                    and native[place-len(opcode):place] == opcode
                    and place + 4 + unpack_from('<i', native, place)[0] == base, f'{name} changed transfer to {key}')
            calls[place] = key
        else:
            require(not row['target']['local'], f'Unexpected local data in {name}')
            base = symbols[key]
            target = base + row['addend']
            require(row['object'] == 2 and 0 <= target < spec.bss, f'{name} changed global {key}')
            writes[place] = (2, target)
        if not row['relative']:
            require(unpack_from('<I', native, place)[0] == writes[place][1], f'Changed LE word in {name}')
        require((row['inferred_base'], row['offset']) == (base, base + row['addend']),
                f'{name} redirected {key}')
    require(len(writes) == absolute and len(calls) + absolute == len(pos['bindings']), f'{name} missing fixup')
    require(jumps == {b for b in spec.jumps if b[0] == name}, f'{name} changed jump site')
    selected = []
    for symbol, offset, address, length in ranges(spec, name):
        original = demo[address+0x25600:address+0x25600+length]
        code_refs = {}
        expected, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=address,
                                           functions=FUNCTION_ADDRESSES, absolute_code=CODE_OFFSETS,
                                           code_bindings=code_refs)
        verify_leaf_relocations(expected, refs, pointers, address, code_bindings=code_refs)
        require(expected == original, f'{symbol} changed demo bytes')
        first = start + offset
        # Check the raw branch opcode and destination before comparing
        # its demo counterpart. Work on a copy of the complete routine.
        if symbol in spec.whole.get(name, ()):
            label, lo, hi, extent = symbol, 0, length, length
        else:
            label, lo, hi, extent = LEAF_CODE_SLICES[symbol]
        base = first - lo
        routine = bytearray(native[base:base+extent])
        operands = {at - base + i for at in (*calls, *writes) for i in range(4)}
        bind_section_branches(routine, label, address - lo, FUNCTION_ADDRESSES, operands, lo, hi)
        part = routine[lo:hi]
        fields = {}
        for bind in pos['bindings']:
            rel = bind['site'] - offset
            if rel+4 <= 0 or rel >= length:
                continue
            require(0 <= rel <= length-4, f'{symbol} split fixup')
            key = bind['target'].get('external')
            if key is None:
                fields[rel] = spec.tables[name] - 0x10000 + bind['addend']
                require(fields[rel] == code_refs[rel], f'{symbol} redirected table')
            elif bind['relative']:
                require(address + rel + 4 + unpack_from('<i', original, rel)[0] == spec.functions[key],
                        f'{symbol} wrong original destination')
            else:
                fields[rel] = spec.data[key] + bind['addend']
            part[rel:rel+4] = original[rel:rel+4]
        require(part == original and fields == refs, f'{symbol} changed literal, branch or data')
        selected.append((address, length, len(refs)))
    return writes, calls, selected


def embedded_ranges(spec, body, writes, calls, demo, pointers):
    # Count data inside CODE only when the same compiler object supplies
    # the whole range. Each switch entry must also have a loader record
    # in both executables, with the same target relative to the table.
    for unit, offset, address, size, count in spec.embedded:
        base, length, _, _ = spec.units[unit]
        start = base + offset
        require(0 <= offset < offset + size <= length and count * 4 in (0, size),
                f'Invalid embedded range in {unit}')
        original = demo[address+0x25600:address+0x25600+size]
        sites = {start + 4 * i for i in range(count)}
        require(not any(start - 3 <= at < start + size for at in calls)
                and {at for at in writes if start - 3 <= at < start + size} == sites
                and {at for at in pointers if address - 3 <= at < address + size}
                == {address + 4 * i for i in range(count)}, f'Wrong embedded sites in {unit}')
        if not count:
            require(body[start:start+size] == original, f'Changed constants or alignment in {unit}')
        for at in sites:
            obj, target = writes[at]
            destination = address + target - start
            require(obj == 1 and start + size <= target < base + length
                    and unpack_from('<I', body, at)[0] == target
                    and unpack_from('<I', original, at - start)[0] + 0x10000 == destination
                    and pointers[address + at - start] == destination, f'Changed switch destination in {unit}')
        yield address, size, count


def verify(spec, stage, rekit, reference, controls=None):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown reference')
    pointers = read_le_fixups(demo)['pointers']
    le, body = loader(spec, stage, rekit)
    symbols = spec.storage(stage, body)
    objects = [stage / (name + '.obj') for name in spec.units]
    proof = report(rekit, 'omf-candidates', stage / (spec.program + '.exe'), *objects, '--companions',
                   '--min-literal-bytes', str(spec.min_literal), '--fixup-order', '--wlink-map', stage / (spec.program + '.map'),
                   '--require-clean-map')
    link = proof['wlink_map']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == spec.map_counts,
            'Incomplete trial map')
    writes, calls, slices = {}, {}, []
    for obj, item in zip(objects, proof['inputs'], strict=True):
        blob = obj.read_bytes()
        if controls:
            require(parsed_leaf_object(blob) == parsed_leaf_object((controls / obj.name).read_bytes()),
                    f'Exact build differs for {obj.name}')
        match, = item['matches']
        data, branches, chosen = check_unit(spec, obj.stem, blob, match, body, demo, pointers, symbols)
        writes.update(data)
        calls.update(branches)
        slices.extend(chosen)
    slices.extend(embedded_ranges(spec, body, writes, calls, demo, pointers))
    coverage(spec, slices)
    relocations = report(rekit, 'relocs', stage / (spec.program + '.exe'))
    # A four-byte operand crossing a page boundary has two LE
    # records at a single instruction site.
    expected = Counter(writes.keys())
    for site in spec.split_sites:
        page, offset = divmod(site, 4096)
        pair = sorted((r['page'], r['page_offset']) for r in relocations if r['object_offset'] == site)
        require(site in writes and offset > 4092 and pair == [(page, offset), (page+1, offset-4096)],
                f'Invalid split operand at {site:#x}')
        expected[site] += 1
    require(len(writes) == spec.site_count and len(relocations) == spec.record_count
            and len(calls) == spec.branch_count and Counter(r['object_offset'] for r in relocations) == expected
            and all(r['object'] == 1 and r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == dict(zip(('object', 'offset'), writes[r['object_offset']]))
                    for r in relocations), 'Unaccounted trial relocations or calls')
    return (dict(image=le['sha256'], code=sum(n for _, n, _ in spec.ranges), sites=sum(k for _, _, k in spec.ranges),
                 records=len(relocations), linked_sites=len(writes), branches=len(calls),
                 linker=le['wlink_order']['model']), (body, writes, calls, symbols))


def run_checks(spec, description, check, verifier=verify):
    args = argparse.ArgumentParser(description=description)
    args.add_argument('stage', type=Path)
    args.add_argument('rekit', type=Path)
    args.add_argument('--reference', type=Path, required=True)
    args.add_argument('--repeat', type=Path, required=True)
    args.add_argument('--controls', type=Path, required=True)
    cfg = args.parse_args()
    require(cfg.repeat.resolve() != cfg.stage.resolve(), 'Use a fresh stage for the second build')
    result, inputs = verifier(spec, cfg.stage, cfg.rekit, cfg.reference, cfg.controls)
    require(verifier(spec, cfg.repeat, cfg.rekit, cfg.reference, cfg.controls) == (result, inputs),
            'Changed repeated trial link')
    for unit in spec.objects:
        obj = unit + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    result['cpu'] = check(cfg.reference, inputs, cfg.controls)
    print(json.dumps(result, indent=2))
