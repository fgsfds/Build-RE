"""Check all combined startup DATA fixups against OMF input order in both images."""
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re
import sys

from startup_bindings import stored_data
from verify import report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from historical_vendor import PACKAGES
from match_objects import read_object
from omf_fixups import Reader, read_fixups
from omf_identity import records


# Original DATA offsets, independent of the trial map. The same dialog
# translation unit is compiled several times for separate contributions.
DATA = {
    'setup': 0x12cf0, 'video': 0x12d18, 'joined': 0x12dd4, 'keyunit': 0x13154,
    'demo': 0x138cc, 'help': 0x1390c, 'mcap': 0x139e0, 'mset': 0x139f4,
    'diff': 0x13a90, 'audio': 0x13ae4, 'limits': 0x13b60, 'exit': 0x141ac,
    'vidmode': 0x141c4, 'iob': 0x14254, 'crwd386': 0x14468, 'timstate': 0x144f8,
    'hmidata': 0x16534, 'iomode': 0x16ab4, 'grglobal': 0x16c64, 'grcga': 0x16d74,
    'grhgc': 0x16e64, 'grega': 0x16ec0, 'grvga': 0x17058, 'grsvga': 0x17148,
    'noefgfmt': 0x173d0, 'save8087': 0x17408, 'font8x8': 0x17ec4, 'bit': 0x199ac,
}
XI = {'argcv386': 0x199b4, '386inite': 0x199ba, '_8087386': 0x199c0,
      'stinit': 0x199c6, 'stk386': 0x199cc, 'environ': 0x199d2}
YI = {'386inite': 0x199d8, 'stinit': 0x199de}
SECTIONS = {'_DATA': DATA, 'XI': XI, 'YI': YI}


def map_rows(stage, modules):
    """Read verbose contributions in extraction order, retaining repeated THEADRs."""
    text = (stage / 'group.map').read_text(encoding='ascii').split('Module          Segment')
    require(len(text) == 2, 'Missing WLINK contribution list')
    unit = None
    index = -1
    for line in text[1].splitlines()[2:]:
        if line and not line[0].isspace():
            index += 1
            if index == len(modules):
                break
            path, title = modules[index][:-1].split('(')
            require(line[:16].strip() == title, f'Changed WLINK module order at {title}')
            unit = path[:-4] if path.endswith('.obj') else title.removeprefix('C:\\').removesuffix('.c')
        if unit is not None:
            yield index, unit, line


def placements(stage, modules):
    result = {}
    for index, unit, line in map_rows(stage, modules):
        row = re.search(r'\s(_DATA|XI|YI)\s+DATA\s+0002:([0-9a-f]+)\s+!\s+([0-9a-f]+)$', line)
        if row and int(row[3], 16) and unit in SECTIONS[row[1]]:
            key = (unit, row[1])
            require(key not in result, f'Ambiguous DATA contribution {key}')
            result[key] = index, int(row[2], 16), int(row[3], 16)
    require(result.keys() == {(n, s) for s, table in SECTIONS.items() for n in table},
            'Missing DATA contributions')
    return result


def check_fonts(stage, rekit, modules):
    """The three precompiled data objects must be exact GRAPH members."""
    library = stage / 'lib386/dos/graph.lib'
    require(sha256(library.read_bytes()).hexdigest() == PACKAGES['graphics'][1], 'Wrong font library')
    rows = report(rekit, 'relocs', library, '--members')
    previous = -1
    for name, ordinal in (('std', 157), ('font8x8', 76), ('hercfont', 61)):
        row = rows[ordinal - 1]
        blob = (stage / (name + '.obj')).read_bytes()
        index = modules.index(f'{name}.obj({name})')
        require(previous < index and row['name'] == name and sha256(blob).hexdigest() == row['sha256'],
                f'Changed GRAPH member or order for {name}')
        previous = index


def contribution(blob, section, size, is_font):
    """Locate the LEDATA record containing each pointer, keeping the original FIXUPP order."""
    if is_font:
        # The pinned MetaWare font has one segment, including iterated
        # fills. Its two four-byte pointers are in the final LEDATA.
        segment, literal = 1, None
        require(size == 3224 and section == '_DATA', 'Wrong font contribution')
    else:
        segments, _ = read_object(blob)
        segment, = [i for i, s in enumerate(segments) if s and s['name'] == section and s['data']]
        literal = bytes(segments[segment]['data'])
        require(len(literal) == size, 'Wrong WLINK contribution size')
    blocks = []
    for record, row in enumerate(records(blob)):
        if row[0] in (0xa0, 0xa1):
            reader = Reader(row[3:-1])
            if reader.index() == segment:
                start = reader.number(4 if is_font or row[0] == 0xa1 else 2)
                blocks.append((record, start, start + len(reader.data) - reader.pos))
    fields = {}
    for ordinal, fix in enumerate(read_fixups(blob, allow_unfixed_lidata=True, metaware=is_font)):
        if fix.segment != segment:
            continue
        require(fix.width == 4 and fix.location == 9 and not fix.relative and fix.offset not in fields,
                'Unexpected DATA pointer')
        block, = [i for i, lo, hi in blocks if lo <= fix.offset <= hi - 4]
        fields[fix.offset] = block, ordinal
    require(fields, 'Empty pointer contribution')
    if is_font:
        require(list(fields) == [3202, 3206], 'Unexpected font pointers')
    return literal, fields


def page_order(page, order):
    # Within a module WLINK takes LEDATA blocks in input order but their
    # FIXUPP fields in reverse. Flush each complete block of at most 512
    # bytes before the next record overflows it, then write blocks last
    # to first. Mixed target widths make backward inference ambiguous.
    def key(site):
        module, record, field = order[site]
        return module, record, -field

    chunks = [[]]
    used = 0
    for site in sorted(page, key=key):
        width = page[site]
        require(width in (2, 4), 'Unexpected LE target width')
        if used + 5 + width > 512:
            used = 0
            chunks.append([])
        chunks[-1].append(site)
        used += 5 + width
    return [site for block in reversed(chunks) for site in block]


def targets(rows, order, data):
    by_site = {r['object_offset']: r for r in rows if r['object'] == 2}
    require(len(by_site) == sum(r['object'] == 2 for r in rows) == len(order) == 801
            and by_site.keys() == order.keys(), 'Missing or repeated DATA sites')
    for _, records_on_page in groupby(by_site.values(), key=lambda r: r['page']):
        page = {r['object_offset']: r['target_width'] for r in records_on_page}
        require(page_order(page, order) == list(page), 'Changed DATA loader order')
    result = {}
    for offset, row in by_site.items():
        target = row['target']
        require(row['kind'] == 'LE:7' and row['width'] == 4 and row['addend'] == 0
                and data[offset:offset + 4] == target['offset'].to_bytes(4, 'little')
                and row['flags'] == (16 if row['target_width'] == 4 else 0)
                and row['target_width'] == (2 if target['offset'] < 65536 else 4),
                'Wrong pointer or target width')
        result[order[offset]] = target['object'], target['offset']
    require(len(result) == 801, 'Ambiguous fixup order')
    return result


# These segments have no public CODE symbol. Their procedure tables
# in DATA anchor each private range, including the one-byte x87 return.
# Original address, length and number of DATA references into the range.
PRIVATE = {
    'noefgfmt': (0x6747f, 18, 2), 'save8087': (0x6792b, 1, 2),
    'grcga': (0x70064, 389, 14), 'grhgc': (0x701e9, 403, 5),
    'grvga': (0x705f7, 333, 12), 'grsvga': (0x70744, 1779, 22),
}


def code_pointers(first, second, layout):
    counts = dict.fromkeys(PRIVATE, 0)
    delta = layout['start'] - layout['linked_start']
    seen = 0
    for site, (obj, offset) in first.items():
        if obj != 1:
            continue
        address = offset + 0x10000
        require(layout['start'] <= address < layout['end'] and second[site] == (1, offset - delta),
                'Moved CODE pointer in DATA')
        for name, (start, size, _) in PRIVATE.items():
            if start <= address < start + size:
                counts[name] += 1
        seen += 1
    require(all(counts[name] == item[2] for name, item in PRIVATE.items()), 'Missing private CODE references')
    return seen


def data_run(original, linked, before, after, start, end, count):
    """Match literals between consecutive pointers, including implicit zero fill."""
    positions = sorted(site for site in before if start <= site < end)
    require(len(positions) == count and count > 0, 'Changed initialized pointer count')
    # The first pair fixes the translation for the entire run. The
    # module, LEDATA and FIXUPP ordinals must follow it through the end.
    first = positions[0]
    other, = [site for site in after if after[site] == before[first]]
    delta = first - other
    require(0 <= start - delta < end - delta <= len(linked) and 0 <= start < end <= len(original),
            'Truncated initialized DATA')
    cursor = start
    for site in positions:
        require(cursor <= site <= end - 4 and after.get(site - delta) == before[site],
                'Moved initialized pointer')
        require(original[cursor:site] == linked[cursor - delta:site - delta], 'Changed DATA between pointers')
        cursor = site + 4
    require(original[cursor:end] == linked[cursor - delta:end - delta], 'Changed DATA tail')
    return delta


def data_references(regions, begin, end, delta):
    """Require both directions of the CODE to DATA mapping for a continuous range."""
    count = 0
    for name, first, second, slide, _ in regions:
        old = first['placements'][0]['bindings']
        new = second['placements'][0]['bindings']
        stop = slide + first['segment']['size']
        for a, b in zip(old, (item for item in new if slide <= item['site'] < stop), strict=True):
            inside = a['object'] == 2 and begin <= a['offset'] < end
            mapped = b['object'] == 2 and begin <= b['offset'] + delta < end
            if inside or mapped:
                require(inside and mapped and a['offset'] == b['offset'] + delta,
                        f'Moved initialized DATA reference from {name}')
                count += 1
    return count


def verify_data(stage, rekit, demo, modules, layout, regions, runtime):
    image = stage / 'group.exe'
    old, new = stored_data(demo.read_bytes()), stored_data(image.read_bytes())
    before, after = {}, {}
    for (name, section), (module, address, size) in placements(stage, modules).items():
        origin = SECTIONS[section][name]
        blob = (stage / (name + '.obj')).read_bytes()
        literal, fields = contribution(blob, section, size, name == 'font8x8')
        start = 0
        for offset in [*sorted(fields), size]:
            require(start <= offset, f'Overlapping DATA fields in {name}')
            chunk = old[origin + start:origin + offset]
            require(len(chunk) == offset - start and chunk == new[address + start:address + offset]
                    and (literal is None or chunk == literal[start:offset]), f'Changed literals in {name}')
            if offset != size:
                block, ordinal = fields[offset]
                before[origin + offset] = after[address + offset] = (module, block, ordinal)
            start = offset + 4
    # The high byte of the last YI pointer lies in the zero-filled tail
    # of the final LE page in both links. Check the actual stored extent.
    require(len(old) == max(before) + 3 and len(new) == max(after) + 3, 'Changed last YI pointer extent')
    old += bytes(1)
    new += bytes(1)
    # Encounter defaults through the network options, then the startup
    # entry's DATA through the final YI record. The real-mode network
    # handlers and initial video state between these runs are separate.
    spans = ((0x127f4, 0x13ce4, 389), (0x14194, 0x199e4, 412))
    slides = [data_run(old, new, before, after, *span) for span in spans]
    references = [[data_references(units, a, b, delta) for (a, b, _), delta in zip(spans, slides, strict=True)]
                  for units in (regions, runtime)]
    require(references == [[512, 857], [0, 608]], 'Changed number of initialized DATA references')
    require(len(old) == 0x199e4 and len(new) == len(old) - slides[1], 'Wrong end of initialized DATA')
    first = targets(report(rekit, 'relocs', demo), before, old)
    second = targets(report(rekit, 'relocs', image), after, new)
    require(first.keys() == second.keys(), 'Unpaired pointers')
    mapping = {}
    for key, original in first.items():
        target = second[key]
        require(original[0] == target[0] and mapping.setdefault(original, target) == target,
                'DATA reference changed object or split provider')
    require(len(mapping) == len(set(mapping.values())) == 409, 'Merged or missing DATA providers')
    code = code_pointers(first, second, layout)
    sizes = [sum(7 if offset < 65536 else 9 for _, offset in image.values()) for image in (first, second)]
    require(code == 359 and sizes == [6433, 6379], 'Changed DATA target mix')
    return dict(fields=len(first), targets=len(mapping), code_pointers=code, encoded_bytes=sizes,
                bytes=sum(end - start for start, end, _ in spans), slides=slides, references=references)
