"""Verify the optional paired menu or front-end link, including DATA record order."""
import argparse
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from match_objects import read_object
from omf_fixups import Reader, read_externals, read_fixups
from omf_identity import content_digest, records


# Exact control and ordered LE images. Only 10.0a reverses the fixups of a
# single LEDATA contribution. The 10.5 comparison must be byte-identical.
LINKS = {
    ('menus', True): ('ed8962717dd0666c33ccdd368e489b2c77fabff73a800dc9c88fdbd749084e13',
                      '149589d383c7d79b15f1b8df140d95039036a96277321eac0fa4e3d6c00f2443', 55, 136),
    ('menus', False): ('862a5ecfc06da996596b82b7993088fc1d399b9fa925b52b66f568e99212578d', None, 0, 0),
    ('frontail', True): ('bef41d465d89b9445a139edf1bc9374e8db0121be04e9d9bad123d6f1c74b3eb',
                         'c000ff9bee2909542cd6429fdb7ae24ae4a644d0a4df410aabff5f776a1f202b', 13, 25),
    ('front', True): ('6aa8eb0386f0e422847f5be7cb36fdc1636d5da8c8fa194fa8a33a298361aa83',
                      '59999be052ad7795e222d63987a7f95421c47a28791babdaf262bd1d5be7bb8f', 13, 25),
    ('front', False): ('e0b963b00c8280a607b9263fa7a24077e004b97afd9ea4e8d8c84277696a7a4b', None, 0, 0),
}
MENUS = ('menudefs', 'capmain', 'cfgmenu', 'dlgstate')
DIALOGS = ('joined', 'demo', 'help', 'mcap', 'mset', 'diff', 'audio', 'limits')


def data_fixups(blob, sections):
    """Associate every DATA pointer with the LEDATA record holding its four bytes."""
    blocks = []
    for row in records(blob):
        if row[0] in (0xa0, 0xa1):
            reader = Reader(row[3:-1])
            index = reader.index()
            start = reader.number(4 if row[0] == 0xa1 else 2)
            if sections[index]['name'] == '_DATA':
                blocks.append((start, start + len(reader.data) - reader.pos))
    for ordinal, fix in enumerate(read_fixups(blob, allow_unfixed_lidata=True)):
        part, = [i for i, (lo, hi) in enumerate(blocks) if lo <= fix.offset <= hi - 4]
        yield ordinal, fix, part


def contributions(stage, names):
    """Concatenate like segments without erasing the input LEDATA boundaries."""
    data = {'_DATA': bytearray(), 'CONST': bytearray()}
    public, private, operands, order = [], [], [], {}
    for unit in names:
        blob = (stage / (unit + '.obj')).read_bytes()
        local = []
        sections, exports = read_object(blob, local_symbols=local)
        externals = read_externals(blob)
        for symbols, output in ((exports, public), (local, private)):
            for index, offset, name in symbols:
                section = sections[index]['name']
                output.append((section, len(data[section]) + offset, name))

        for ordinal, fix, part in data_fixups(blob, sections):
            require(sections[fix.segment]['name'] == '_DATA' and not fix.relative and
                    fix.location == 9 and fix.width == 4 and fix.target[0] == 2,
                    f'Unexpected {unit} data operand')
            operands.append((len(data['_DATA']) + fix.offset, fix.frame,
                             externals[fix.target[1]], fix.displacement))
            order[unit, fix.offset] = part, ordinal
        for section in sections[1:]:
            if section['data']:
                data[section['name']].extend(section['data'])
    require(len(order) == len(operands), 'Repeated DATA field')
    return (data, sorted(public), sorted(private), operands), order


def encounter_order(page):
    """Undo WLINK's reversed 512-byte blocks on the pinned DATA pages.

    These pages contain single-site LE 7 records with 16- or 32-bit targets.
    Verify the boundary with the next record before accepting each block.
    """
    pending = list(page)
    output = []
    previous = None
    while pending:
        used = 0
        end = len(pending)
        while end:
            row = pending[end - 1]
            require(row['kind'] == 'LE:7' and row['target_width'] in (2, 4) and
                    row['flags'] == (16 if row['target_width'] == 4 else 0),
                    'Unexpected LE record on a DATA page')
            size = 5 + row['target_width']
            if used + size > 512:
                break
            used += size
            end -= 1
        require(previous is None or previous + 5 + pending[end]['target_width'] > 512,
                'Inconsistent fixup boundary')
        previous = used
        output.extend(pending[end:])
        del pending[end:]
    return output


def differences(rows, positions, early):
    seen = set()
    changed = set()
    for _, group in groupby(rows, key=lambda r: r['page']):
        page = [r for r in group if r['object'] == 2]
        if not any(r['site'] in positions for r in page):
            continue
        sites = [r['site'] for r in encounter_order(page) if r['site'] in positions]
        require(len(set(sites)) == len(sites) and not seen.intersection(sites), 'Repeated loader site')
        seen.update(sites)

        def key(site):
            base, part, ordinal = positions[site]
            return base, part, -ordinal if early else ordinal

        changed.update(a for a, b in zip(sites, sorted(sites, key=key)) if a != b)
    require(seen == positions.keys(), 'Missing DATA relocation')
    return changed


def locate(rekit, stage, names, image, rows, order, *, demo=False):
    options = [] if demo else ['--wlink-map', image.with_suffix('.map'), '--require-clean-map']
    proof = report(rekit, 'omf-candidates', image, *(stage / (n + '.obj') for n in names),
                   '--data', '--object', '2', '--min-literal-bytes', '1', *options)
    fields = {r['site']: r['target'] for r in rows if r['object'] == 2}
    positions, roles = {}, []
    for name, obj in zip(names, proof['inputs'], strict=True):
        match, = obj['matches']
        pos, = match['placements']
        require(demo or pos['wlink']['supported'], f'Unconfirmed {name} contribution')
        for field in pos['bindings']:
            offset = field['site']
            address = pos['address'] + offset
            require(address not in positions and field['object'] == 2 and not field['relative'] and
                    fields[address] == {'object': 2, 'offset': field['offset']}, f'Wrong {name} field')
            positions[address] = (pos['address'], *order[name, offset])
            roles.append((name, offset, field['frame'], field['target'], field['addend']))
    require(len(positions) == len(order), 'Incomplete OMF placements')
    return positions, roles


def symbols(path):
    return sorted(re.findall(r'^(000[12]):([0-9a-f]+)[+* ]+(\S+)$', path.read_text('ascii'), re.M))


def compare_links(control, ordered, first, second, sites, count, byte_count):
    require(sorted(first, key=str) == sorted(second, key=str), 'Changed LE fixup or target')
    delta = [(a, b) for a, b in zip(first, second) if a != b]
    require(len(delta) == count and {a['site'] for a, _ in delta} == sites and
            all(a['page'] == b['page'] for a, b in delta), 'Unexpected loader record movement')
    diff = [i for i, (a, b) in enumerate(zip(control, ordered, strict=True)) if a != b]
    header = unpack_from('<I', control, 60)[0]

    def number(off):
        return unpack_from('<I', control, header + off)[0]

    start = header + number(0x6c)
    size = number(number(0x68) + number(0x14) * 4)
    require(len(diff) == byte_count and all(start <= i < start + size for i in diff),
            'Image differs outside the expected LE record changes')


def verify(stage, repeat, rekit, reference):
    require(not stage.samefile(repeat), 'Supply an independent second stage')
    require(sha256(reference.read_bytes()).hexdigest() == DEMO, 'Unexpected demo executable')
    name, = [p.stem.lower() for p in (stage / 'order').iterdir() if p.suffix.lower() == '.exe']
    menu = name == 'menus'
    originals, names = (MENUS, DIALOGS) if menu else (('setupdat',), ('setup', 'video'))
    control = stage / (name + '.exe')
    ordered = stage / 'order' / control.name
    before, after = control.read_bytes(), ordered.read_bytes()
    key, = [key for key, v in LINKS.items() if key[0] == name and v[0] == sha256(before).hexdigest()]
    early = key[1]
    digest, alternate, count, byte_count = LINKS[key]
    require(sha256(after).hexdigest() == (alternate or digest), 'Unexpected ordered image')
    layout, order = contributions(stage, names)
    require(contributions(stage, originals)[0] == layout, 'Changed DATA, CONST, symbol or fixup')
    data, exports, local, fields = layout
    stats = (len(data['_DATA']), len(data['CONST']), len(exports), len(local), len(fields))
    require(stats == ((1628, 960, 118, 9, 65) if menu else (148, 1380, 85, 1, 13)), 'Wrong scope')
    for unit in originals + names:
        path = unit + '.obj'
        require(content_digest((stage / path).read_bytes()) == content_digest((repeat / path).read_bytes()),
                f'Different {unit} object on repeat')
    public = symbols(control.with_suffix('.map'))
    require(len(public) > 400 and {n for _, _, n in exports} <= {n for _, _, n in public}, 'Missing DATA export')
    for image in (control, ordered):
        other = repeat / image.relative_to(stage)
        require(image.read_bytes() == other.read_bytes() and
                symbols(image.with_suffix('.map')) == symbols(other.with_suffix('.map')) == public,
                'Changed image or mapped public address')
    demo, first, second = [report(rekit, 'relocs', exe) for exe in (reference, control, ordered)]
    original, roles = locate(rekit, stage, names, reference, demo, order, demo=True)
    linked, actual = locate(rekit, stage, names, ordered, second, order)
    require(roles == actual and not differences(demo, original, True), 'Different demo operands or order')
    require(not differences(second, linked, early), 'Unexpected native fixup order')
    compare_links(before, after, first, second, differences(first, linked, early), count, byte_count)
    return dict(target=name, legacy=early, control=digest, ordered=alternate or digest,
                data=stats[0], const=stats[1], exports=stats[2], fields=stats[4],
                relocations=len(first), moved=count, file_bytes_changed=byte_count)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', required=True, type=Path)
    parser.add_argument('--repeat', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.stage, args.repeat, args.rekit, args.reference), indent=2))
