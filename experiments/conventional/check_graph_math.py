"""Verify the complete source-built GRAPH arithmetic block in the paired link."""
from check_library import check_sections
from verify import report, require


# Resolve the compiler's actual import names at library search time. Using
# WLINK ALIAS here pulls the math library before the first GRAPH request.
EXPORTS = {'_GR__' + name: '__' + name for name in
           ('FDFS', 'FSS', 'FSM', 'FSD', 'FSA', 'FSFD', 'I4FS', 'FSI4')}

# Object stem, historical member ordinal, CODE bytes, ordered rel32 fields.
UNITS = (('fdfs386', 6, 76, 0), ('grmath', 47, 430, 7), ('fsi386', 3, 132, 0),
         ('ifs386', 1, 60, 1), ('fsfd386', 4, 86, 0), ('dummyr', 48, 14, 0))
MEMBERS = tuple((name, ((('MATH_TEXT' if i < 2 else 'math_text'), size, count),))
                for i, (name, _, size, count) in enumerate(UNITS))
NAMES = tuple('grmath.asm' if name == 'grmath' else name for name, *_ in UNITS)
# The numeric trial already counts the four C members.
RANGES = ((0x73cca, 76, 0), (0x73d16, 430, 0))
EXITS = {172: '_GRF4UnderFlow', 179: '_GRF4OverFlow', 290: '_GRF4UnderFlow', 298: '_GRF4OverFlow',
         307: '_GRF4DivZero', 420: '_GRF4UnderFlow', 426: '_GRF4OverFlow'}


def marker_words(rekit, image, archive, ordinal):
    info = report(rekit, 'omf-storage', image, archive, '--members', str(ordinal),
                  '--wlink-map', image.with_suffix('.map'))
    module, = info['modules']
    part, = module['contributions']
    require(module['name'] == 'dummyr' and (part['segment'], part['size'], part['object']) == ('_BSS', 4, 2)
            and info['bss_bytes'] == 4 and not info['stack_bytes'], 'Wrong GRAPH marker storage')
    return sorted((p['symbol'], p['offset']) for p in part['providers'])


def entries(match):
    return sorted((p['name'], p['offset']) for p in match['publics']
                  if not p['local'] and p['segment'] == match['segment']['segment'])


def arithmetic_section(section):
    # Name the arithmetic suffix separately so the complete bitmap
    # driver can precede it. Preserve every other segment property.
    names = {'GRAPH_TEXT': 'MATH_TEXT', 'graph_text': 'math_text'}
    require(section['name'] in names and section['class'] == 'CODE', 'Unknown GRAPH section')
    return dict(section, name=names[section['name']])


def check_member(index, old, new, demo, delta):
    name, ordinal, size, fields = UNITS[index]
    prior, = old['placements']
    require((old['member']['ordinal'], old['member']['name']) == (ordinal, name)
            and (new['member']['ordinal'], new['member']['name']) == (index + 1, NAMES[index])
            and sorted((EXPORTS.get(n, n), off) for n, off in entries(old)) == entries(new) == entries(demo),
            f'{name} arithmetic entry points')
    segment = old['segment'].copy()
    if name == 'grmath':
        require(segment.pop('metaware_80386', False) and segment['attributes'] == 0x28,
                'Unknown GRMATH control format')
        segment['attributes'] |= 1
    elif name in ('fsi386', 'ifs386', 'fsfd386'):
        # WCC386 uses byte alignment in math_text. Both images must
        # still satisfy the original word alignment at the actual site.
        require(segment['attributes'] == 0x49 and segment['name'] == 'GRAPH_TEXT'
                and delta % 2 == 0, 'Unexpected conversion alignment')
        segment.update(attributes=0x29, name='graph_text')
    require(arithmetic_section(segment) == new['segment'] == demo['segment'] and segment['size'] == size
            and prior['address'] == 0x73cca + delta, f'{name} arithmetic segment')
    if name == 'fsi386':
        local = {p['name']: p['offset'] for p in demo['publics'] if p['local']}
        modes = ('i32', 'u32', 'i16', 'u16', 'i8', 'u8')
        require(local == dict(truncate_float_=60, truncate_magnitude_=72, truncate_shift_left_=109,
                              truncate_limit_=116, truncate_float_zero_=129,
                              **{f'truncate_for_{m}_': 60 for m in modes}), 'Changed private truncation entries')
    for m, base in ((new, 0xc2fa), (demo, 0x63cca)):
        place, = m['placements']
        refs = place['bindings']
        require(place['offset'] == base + delta and (m is demo or place['wlink']['supported']) and
                len(refs) == fields and m['literal_bytes'] == size - 4 * fields,
                f'{name} arithmetic placement')
        if name == 'ifs386':
            # The historical assembler resolves this CALL locally. WLINK
            # resolves the C object's reference back to the unsigned entry.
            require(not prior['bindings'] and refs[0]['site'] == 50 and refs[0]['relative']
                    and refs[0]['target']['external'] == '_GR__U4FS' and refs[0]['object'] == 1
                    and not refs[0]['addend'] and refs[0]['offset'] == place['offset'], 'Wrong signed conversion')
        else:
            expected = [dict(r, frame=arithmetic_section(r['frame'])) for r in prior['bindings']]
            require(demo['placements'] == [dict(prior, bindings=expected)], 'Arithmetic demo targets changed')
            for ref in refs:
                symbol = EXITS[ref['site']]
                require(ref['relative'] and ref['target']['external'] == symbol and ref['object'] == 1
                        and ref['offset'] == base + 784 + (0 if symbol == '_GRF4UnderFlow' else 3),
                        'Wrong arithmetic exit')


def verify(stage, rekit, reference, image, link, digest):
    archive = stage / 'rmath.lib'
    vendor = stage / 'lib386/dos/graph.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    narrow = report(rekit, 'omf-layout', vendor, '--member', '6')
    require(narrow.pop('member')['name'] == 'fdfs386' and not narrow['relocations'], 'Wrong FDFS386 control')
    narrow['segment'] = arithmetic_section(narrow['segment'])
    entry, = narrow['layout']['publics']
    entry['name'] = EXPORTS[entry['name']]
    require(narrow == report(rekit, 'omf-layout', stage / 'fdfs386.obj'), 'Changed FDFS386 object')
    require(marker_words(rekit, stage / 'front.exe', vendor, 48) == marker_words(rekit, image, archive, 6) ==
            [('_GR_fltused_', 0x1298c0), ('_GR_small_code_', 0x1298c2)], 'Changed GRAPH marker positions')
    # The older GRMATH marks USE32 in a MetaWare comment, the new one
    # in SEGDEF. Check every decoded field, including its frame and addend.
    original = report(rekit, 'relocs', vendor, '--member', '47')
    actual = report(rekit, 'relocs', stage / 'grmath.obj')
    for record in original:
        require(record.pop('member')['name'] == 'grmath', 'Wrong GRMATH control')
        for key in ('section', 'frame'):
            record[key] = arithmetic_section(record[key])
    require(original == actual and
            [(r['site'], r['target']['external']) for r in actual] == list(EXITS.items()) and
            all(r['relative'] and r['width'] == 4 and not r['addend'] for r in actual),
            'Wrong arithmetic jump records')
    linked = report(rekit, 'omf-candidates', image, archive, '--wlink-map', link,
                    '--require-all-members', '--require-clean-map')
    control = report(rekit, 'omf-candidates', reference, archive, '--compare-providers', image)
    selection = ','.join(str(ordinal) for _, ordinal, _, _ in UNITS)
    historical = report(rekit, 'omf-candidates', reference, vendor, '--all-code', '--members', selection)
    comparison = control['provider_comparison']
    shared, = comparison['shared']
    require(comparison['equal'] and comparison['control_sha256'] == digest and
            (comparison['external_names'], comparison['providers']) == (4, 3) and shared['object'] == 1
            and set(shared['references']) == set(shared['publics']) == {'_GRF4DivZero', '_GRF4OverFlow'},
            'Arithmetic exits must share the finite-result handler')
    proof = linked['wlink_map']
    require((proof['supported_placements'], proof['public_names'], proof['referenced_names']) == (6, 17, 4),
            'Incomplete arithmetic map')
    old = {m['member']['name']: m for m in historical['inputs'][0]['matches']}
    require(len(old) == len(UNITS), 'Incomplete GRAPH controls')
    delta = 0
    for i, (new, demo, unit) in enumerate(zip(linked['inputs'][0]['matches'],
                                              control['inputs'][0]['matches'], UNITS, strict=True)):
        check_member(i, old[unit[0]], new, demo, delta)
        delta += unit[2]
    return dict(code=delta, entries=sum(len(entries(m)) for m in old.values()), relative=8, bss=4)
