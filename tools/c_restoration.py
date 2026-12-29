"""Bind registered compiler sections into EPB's existing production spans."""
import json
from pathlib import Path
import re
from link_omf import INPUTS, link_section, load_module, omf_key
from le import PAGE
from omf_sections import read_object
from omf_fixups import read_externals, read_fixups
from omf_data import DataMember
from restoration_build import MANIFEST, assert_fresh, load_units, staged_sources
from inline_audit import validate_schema as validate_inline_schema, validate_inline_audit


def registrations():
    load_units()  # Validate source names, DOS aliases, flags and duplicates.
    rows = json.loads(MANIFEST.read_text(encoding='utf-8'))
    seen = set()
    for row in rows:
        if not row.get('targets'):
            raise ValueError('Restoration unit needs explicit target placements')
        for target, placement in row['targets'].items():
            validate_inline_schema(placement)
            if 'data_only' in placement and (
                    placement['data_only'] is not True or
                    set(placement) != {'omf', 'address', 'section', 'bindings', 'data_only'}
                    or placement['bindings'] != {}):
                raise ValueError('Literal DATA cannot carry code, bindings or secondary mappings')
            if ('source' in placement) == ('omf' in placement):
                raise ValueError('Placement needs exactly one runtime source or OMF identity')
            if 'omf' in placement:
                identity = placement['omf']
                if (not isinstance(identity, dict) or set(identity) != {'sha256', 'section'}
                        or not isinstance(identity.get('sha256'), str)
                        or not re.fullmatch(r'[0-9a-f]{64}', identity['sha256'])
                        or type(identity.get('section')) is not int or identity['section'] < 1
                        or type(placement.get('address')) is not int
                        or placement['address'] < 0
                        or type(placement.get('section')) is not int or placement['section'] < 1
                        or not isinstance(placement.get('bindings'), dict)):
                    raise ValueError('Invalid pinned OMF placement identity')
                key = (target, 'omf', identity['sha256'], identity['section'], placement['address'])
                if placement.get('data_only') and placement['section'] != identity['section']:
                    raise ValueError('Literal DATA must preserve the section index')
            else:
                key = (target, 'runtime', placement['source'], placement.get('address'))
            compiled_ids, original_ids = set(), set()
            for field, label in (('data_sections', 'DATA'), ('bss_sections', 'BSS')):
                if field not in placement:
                    continue
                mappings = placement[field]
                if ('omf' not in placement or not isinstance(mappings, list) or not mappings):
                    raise ValueError(f'Pinned {label} sections require a historical placement')
                for item in mappings:
                    if (not isinstance(item, dict) or set(item) != {'section', 'omf_section'}
                            or any(type(item.get(k)) is not int or item[k] < 1
                                   for k in ('section', 'omf_section'))
                            or item['section'] in compiled_ids or item['omf_section'] in original_ids):
                        raise ValueError(f'Invalid/duplicate pinned {label} section')
                    compiled_ids.add(item['section'])
                    original_ids.add(item['omf_section'])
            if target not in ('retail-1.0', 'update') or key in seen:
                raise ValueError(f'Unknown/duplicate C placement: {key}')
            seen.add(key)
    return rows


def validate_bss_sections(placement, original, module, original_module, objects):
    """Prove retained zero storage and every owned definition before CODE binding.

    Original and compiled entry tables must include private LPUBDEF definitions.
    This maps existing virtual storage; it never adds or writes executable bytes.
    """
    sections, entries, _, operands = module
    validated = set()
    for item in placement.get('bss_sections', []):
        if 'omf' not in placement or original_module is None or objects is None:
            raise ValueError('Compiled BSS needs its pinned original module and LE objects')
        compiled_id, native_id = item['section'], item['omf_section']
        native_sections, native_entries, _, native_operands = original_module
        if (not 0 < compiled_id < len(sections) or not 0 < native_id < len(native_sections)
                or not sections[compiled_id] or not native_sections[native_id]):
            raise ValueError('Missing compiled/original BSS section')
        compiled, native = sections[compiled_id], native_sections[native_id]
        if (compiled['cls'] != 'BSS' or native['cls'] != 'BSS'
                or compiled['name'] != native['name']):
            raise ValueError('Compiled BSS class/name differs')
        size = len(native['data'])
        if (not size or len(compiled['data']) != size
                or any(compiled['data']) or any(native['data'])):
            raise ValueError('Compiled BSS extent/zero storage differs')
        if (any(f.segment == compiled_id for f in operands)
                or any(f.segment == native_id for f in native_operands)):
            raise ValueError('Relocated BSS is unsupported')
        # Segment names select direct fixup bindings; duplicate names would make
        # even an explicit section-index mapping ambiguous.
        for table in (sections, native_sections):
            if sum(bool(sec) and sec['name'] == native['name'] for sec in table) != 1:
                raise ValueError('Ambiguous BSS segment name')
        compiled_definitions = sorted((offset, name) for seg, offset, name in entries if seg == compiled_id)
        native_definitions = sorted((offset, name) for seg, offset, name in native_entries if seg == native_id)
        if compiled_definitions != native_definitions:
            raise ValueError('Compiled BSS definitions differ from the pinned original')
        for table, own in ((entries, compiled_definitions), (native_entries, native_definitions)):
            for offset, name in own:
                if (not 0 <= offset <= size
                        or sum(n == name for _, _, n in table) != 1):
                    raise ValueError('Invalid/ambiguous BSS definition')

        symbol = '@segment:' + native['name']
        bindings = original.get('bindings', {})
        bases = set()
        def binding(value):
            if (not isinstance(value, (list, tuple)) or len(value) != 2
                    or any(type(v) is not int for v in value)
                    or not 1 <= value[0] <= len(objects) or not 0 <= value[1] <= 0xffffffff):
                raise ValueError('Invalid BSS binding')
            return tuple(value)
        if symbol in bindings:
            bases.add(binding(bindings[symbol]))
        for offset, name in native_definitions:
            if name not in bindings:
                continue
            obj, address = binding(bindings[name])
            if address < offset:
                raise ValueError('BSS binding precedes its original definition')
            bases.add((obj, address - offset))
        if len(bases) != 1:
            raise ValueError('Missing/inconsistent pinned BSS base proof')
        expected = next(iter(bases))
        if binding(placement['bindings'].get(symbol)) != expected:
            raise ValueError('Compiled BSS base binding differs')
        obj, base = expected
        if base + size > objects[obj - 1][0]:
            raise ValueError('BSS extent exceeds its LE virtual object')
        if base < objects[obj - 1][4] * PAGE:
            raise ValueError('BSS overlaps file-backed LE pages')
        for offset, name in compiled_definitions:
            if name in placement['bindings']:
                if binding(placement['bindings'][name]) != (obj, base + offset):
                    raise ValueError('Compiled BSS symbol binding differs')
            elif name in bindings:
                raise ValueError('Missing compiled BSS symbol binding')
        validated.add(compiled_id)
    return validated


def local_callbacks(module, data_id, code_id):
    """Describe retained absolute pointers to entries in the same CODE section."""
    sections, entries, externals, operands = module
    data = sections[data_id]['data']
    result = []
    end = 0
    for fixup in operands:
        if fixup.segment != data_id:
            continue
        method, index = fixup.target
        offset = fixup.offset
        if (fixup.relative or fixup.width != 4 or fixup.location != 9
                or fixup.frame[0] != 1 or not fixup.frame[1]
                or method != 2 or not 0 < index < len(externals)
                or offset < end or offset + 4 > len(data)
                or fixup.displacement or any(data[offset:offset + 4])):
            raise ValueError('Relocated literal DATA requires ordered absolute callback slots')
        name = externals[index]
        definitions = [(s, p) for s, p, symbol in entries if symbol == name]
        if (not name or len(definitions) != 1 or definitions[0][0] != code_id
                or not 0 <= definitions[0][1] < len(sections[code_id]['data'])):
            raise ValueError('Relocated literal DATA requires a unique local CODE target')
        result.append((offset, fixup.frame, name, definitions[0][1]))
        end = offset + 4
    return result


def validate_data_sections(placement, original, module, original_module, objects=None):
    """Retained native DATA and explicitly mapped BSS must match compiled storage."""
    sections, entries, externals, operands = module
    validated = validate_bss_sections(placement, original, module, original_module, objects)
    for item in placement.get('data_sections', []):
        if 'omf' not in placement or original_module is None:
            raise ValueError('Compiled literal DATA needs its pinned original module')
        compiled_id, native_id = item['section'], item['omf_section']
        native_sections = original_module[0]
        if (compiled_id >= len(sections) or native_id >= len(native_sections)
                or not sections[compiled_id] or not native_sections[native_id]):
            raise ValueError('Missing compiled/original literal DATA section')
        compiled, native = sections[compiled_id], native_sections[native_id]
        if (compiled['cls'] != 'DATA' or native['cls'] != 'DATA'
                or compiled['name'] != native['name']):
            raise ValueError('Compiled literal DATA class/name differs')
        if bytes(compiled['data']) != bytes(native['data']):
            raise ValueError('Compiled literal DATA differs from the pinned original')
        # Original DATA remains the owner. Compare symbolic OMF records in
        # order without resolving them here or constructing new LE records.
        callbacks = local_callbacks(module, compiled_id, placement.get('section'))
        expected_callbacks = local_callbacks(original_module, native_id, original.get('section'))
        if callbacks != expected_callbacks:
            raise ValueError('Relocated literal DATA callbacks differ from the pinned original')
        if callbacks:
            owner = original['object']
            if not objects or not 1 <= owner <= len(objects):
                raise ValueError('Relocated literal DATA needs its original CODE object')
            base = original['address'] - objects[owner - 1][1]
            for _, _, name, offset in callbacks:
                if placement['bindings'].get(name) != [owner, base + offset]:
                    raise ValueError('Relocated literal DATA callback binding differs')
        symbol = '@segment:' + compiled['name']
        bindings = original.get('bindings', {})
        bases = {tuple(bindings[symbol])} if symbol in bindings else set()
        # Some original CODE names its own DATA globals instead of a segment.
        # Pinned native definitions plus their original bindings independently
        # establish that segment base; every available proof must agree.
        for seg, offset, name in original_module[1]:
            if seg != native_id or name not in bindings:
                continue
            definitions = {(s, o) for s, o, n in original_module[1] if n == name}
            obj, address = bindings[name]
            if (len(definitions) != 1 or not 0 <= offset < len(native['data'])
                    or address < offset):
                raise ValueError('Compiled literal DATA binding differs from the pinned original')
            bases.add((obj, address - offset))
        expected = next(iter(bases)) if len(bases) == 1 else None
        if expected is None or tuple(placement['bindings'].get(symbol, ())) != expected:
            raise ValueError('Compiled literal DATA binding differs from the pinned original')
        validated.add(compiled_id)

    for fixup in operands:
        if fixup.segment != placement['section']:
            continue
        method, index = fixup.target
        targets = {index} if method == 0 else set()
        if method == 2:
            symbol = externals[index]
            definitions = {(seg, offset) for seg, offset, name in entries if name == symbol}
            targets = {seg for seg, _ in definitions}
            for seg, offset in definitions:
                if seg in validated:
                    base = placement['bindings']['@segment:' + sections[seg]['name']]
                    expected = [base[0], base[1] + offset]
                    if len(definitions) != 1 or placement['bindings'].get(symbol) != expected:
                        raise ValueError('Compiled literal DATA symbol binding differs')
        for target in targets:
            if (target < len(sections) and sections[target]
                    and sections[target]['cls'] in ('DATA', 'BSS')
                    and sections[target]['data'] and target not in validated):
                raise ValueError('Compiled DATA reference needs a pinned DATA section')


def bind_payload(row, placement, original, objects, build, original_module=None):
    blob = assert_fresh(Path(build), [row['name']])[row['name']]
    return _bind_object(row, placement, original, objects, blob, original_module)


def _bind_object(row, placement, original, objects, blob, original_module, staged=None):
    if placement.get('data_only'):
        if not isinstance(original_module, DataMember):
            raise ValueError('Literal DATA needs a pinned data member')
        return original_module.bind(blob, original, objects)
    # Local calls can use LEXTDEF/LPUBDEF names just like global calls. Their
    # registered addresses must agree with the compiled entries as well.
    sections, publics = read_object(blob, include_locals=True)
    module = sections, publics, read_externals(blob), read_fixups(blob)
    if 'omf' in placement and (placement['section'] >= len(sections)
            or not sections[placement['section']]
            or sections[placement['section']]['cls'] != 'CODE'):
        raise ValueError('Compiled historical replacement must be CODE')
    validate_data_sections(placement, original, module, original_module, objects)
    if 'inline_assembly' in placement:
        instruction_count(placement, original['size'])
    validate_inline_audit(row, placement, module, original['size'], staged=staged)
    linked_row = dict(original, section=placement['section'],
                      bindings=placement['bindings'], object=original.get('object', 1))
    payload, fixups = link_section(linked_row, module, objects)
    records = tuple((site - original['address'], *record) for site, record in sorted(fixups.items()))
    return bytes(payload), records


def select_section(placement, sections):
    matches = [s for s in sections if s['source'] == placement['source']
               and ('address' not in placement or s['address'] == placement['address'])]
    if len(matches) != 1:
        raise ValueError(f'Ambiguous/missing section placement: {placement}')
    return matches[0]


def select_omf_section(placement, sections):
    identity = placement['omf']
    matches = [s for s in sections if s['sha256'] == identity['sha256']
               and s['section'] == identity['section'] and s['address'] == placement['address']]
    if len(matches) != 1:
        raise ValueError(f'Ambiguous/missing pinned OMF section: {placement}')
    return matches[0]


def instruction_count(placement, size):
    """Count independently audited instruction ranges; omitted bytes are data/padding."""
    ranges = placement.get('instruction_ranges')
    if not isinstance(ranges, list) or not ranges:
        raise ValueError('Placement needs audited instruction ranges')
    end = 0
    total = 0
    for item in ranges:
        if (not isinstance(item, list) or len(item) != 2
                or any(type(value) is not int for value in item)):
            raise ValueError('Invalid instruction range')
        start, length = item
        if start < end or length <= 0 or start + length > size:
            raise ValueError('Overlapping/out-of-bounds instruction range')
        end = start + length
        total += length
    return total


def omf_original(placement, manifest, target):
    original = select_omf_section(placement, manifest['targets'][target])
    digest = original['sha256']
    entry = manifest['inputs'][digest]
    if placement.get('data_only'):
        return original, DataMember.read(INPUTS / 'omf' / entry['file'], original,
                                         manifest['targets'][target])
    module = load_module(INPUTS / 'omf' / entry['file'], digest,
                         include_locals=bool(placement.get('bss_sections') or placement.get('data_sections')))
    if original['object'] not in (1, 2) or module[0][original['section']]['cls'] != 'CODE':
        raise ValueError('Historical C replacement requires a complete CODE section')
    instruction_count(placement, original['size'])
    return original, module


def replacements(target, sections, objects, build, manifest=None, *, sources=None):
    result = {}
    rows = [row for row in registrations() if target in row['targets']]
    if manifest is None and any('omf' in row['targets'][target] for row in rows):
        raise ValueError('OMF replacement requires the pinned object manifest')
    if not rows:
        return result
    # Scope the snapshot to this one target. A new link rechecks every input.
    checked = assert_fresh(Path(build), {row['name'] for row in rows})
    staged = staged_sources(load_units())
    for row in rows:
        placement = row['targets'][target]
        original_module = None
        if 'omf' in placement:
            original, original_module = omf_original(placement, manifest, target)
            key = omf_key(original)
        else:
            original = select_section(placement, sections)
            key = (original['source'], original['address'])
        if key in result:
            raise ValueError(f'Duplicate C section placement: {key}')
        result[key] = _bind_object(row, placement, original, objects, checked[row['name']],
                                   original_module, staged)
        if sources is not None and 'omf' in placement:
            # Resolve DATA imports from this exact validated object. Some
            # registered replacements use a different CODE segment index.
            sources[key] = placement['section'], checked[row['name']]
    return result
