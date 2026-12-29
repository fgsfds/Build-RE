"""Check initialized data and pointers in complete runtime members."""
from bind_initialized_data import LOCAL_STRINGS, bind_data_fields, bind_initialized_data, verify_data_span
from graphics_device_data import TABLES
from match_objects import read_code_object, read_object
from omf_fixups import read_externals, read_fixups
from verify_c_leaf import DATA_OFFSETS, LEAVES, PROCESS_MEMBERS, check_hook_object, check_runtime_member


# The token cursor is module-private. The delimiter masks are a public constant.
STRINGS = {
    'rttok': ('strtok_', 149, '_DATA', '_nexttok', 4, 'token continuation pointer'),
    'delimmap': ('__setbits_', 62, 'CONST2', '__Bits', 8, 'delimiter bit masks'),
}
PROCESS_STRINGS = {
    'system': ('system_', 'runtime shell names'),
    'spve': ('spawnve_', 'runtime spawn extensions and shell names'),
    'spvpe': ('spawnvpe_', 'runtime PATH variable name'),
}
STATE = {
    'randcrt': ('initrandnext_', '_next', 'runtime random seed'),
    'dosstate': ('_heapenable_', '___heap_enabled', 'runtime heap enable flag'),
}
GRAPH_TABLES = {
    'setmode': ('_ValidMode_', 193, '_ModeTable', 74, 'graphics adapter mode masks and no-clear flag'),
    'oldpal': ('_CnvColour_', 37, '__VGA_Colours', 64, 'graphics legacy VGA colors'),
    'palrepl': ('_remappalette_', 499, '_EGA_Intensity', 4, 'graphics EGA component bits'),
}
UNITS = (*STRINGS, *STATE, *GRAPH_TABLES, 'strmdefs', *PROCESS_STRINGS, 'gfxmode', 'hook387',
         'noefgfmt', 'svgainfo', 'save8087', 'enterdb')


def sections(name, blob, *, layout=None):
    if name == 'strmdefs':
        from omf_identity import content_digest
        segments, symbols = read_object(blob)
        if (content_digest(blob) != '07aa483233c42c66cfd7f98eccb87b7a0424ea04f0141c197fe4eb1b16d58eea'
                or symbols != [(4, 0, '___iob'), (4, 520, '___tmpfnext'), (4, 521, '__fmode'),
                               (5, 0, '___ClosedStreams')]
                or layout or len(segments[5]['data']) != 4):
            raise ValueError('Unexpected static stream member')
        first = DATA_OFFSETS['_static_streams']
        head = DATA_OFFSETS['_open_streams']
        payload, targets = bind_data_fields(4, segments[4]['data'], read_externals(blob),
                                            read_fixups(blob, allow_unfixed_lidata=True),
                                            {'___OpenStreams': head}, frame=(5, None))
        if len(payload) != 529 or first + 521 != DATA_OFFSETS['_default_file_mode'] or targets != {525: head}:
            raise ValueError('Unexpected static stream layout or list pointer')
        return {'_DATA': ('runtime static streams, file mode and list pointer', first, payload, targets, set())}
    if name in GRAPH_TABLES:
        entry, size, anchor, length, kind = GRAPH_TABLES[name]
        check_runtime_member(blob, entry)
        segments, symbols = read_code_object(blob)
        code = [(sym, offset) for section, offset, sym in symbols if section == 1]
        parts = [(i, s['name'], s['cls'], len(s['data'])) for i, s in enumerate(segments) if s and s['data']]
        if (parts != [(1, 'graph_text', 'CODE', size), (4, '_DATA', 'DATA', length)]
                or (layout is not None and layout != code)
                or any(fix.segment != 1 for fix in read_fixups(blob))):
            raise ValueError(f'Unexpected {name} graphics table layout or DATA relocation')
        if name == 'setmode':
            if (code != [('_ValidMode_', 0), ('_SetMode_', 74)]
                    or [(i, off, sym) for i, off, sym in symbols if i != 1] != [(4, 72, '__NoClear')]
                    or DATA_OFFSETS['__NoClear'] != DATA_OFFSETS[anchor] + 72):
                raise ValueError('Unexpected GRAPH mode exports or no-clear offset')
        return {'_DATA': (kind, DATA_OFFSETS[anchor], bytes(segments[4]['data']), {}, set())}
    if name in STATE:
        first, anchor, kind = STATE[name]
        check_runtime_member(blob, first)
        segments, symbols = read_code_object(blob)
        entries = [(sym, offset) for section, offset, sym in symbols if section == 1]
        if ((layout is not None and layout != entries) or len(segments[4]['data']) != 4
                or any(fix.segment != 1 for fix in read_fixups(blob))):
            raise ValueError(f'Unexpected {name} state layout')
        return {'_DATA': (kind, DATA_OFFSETS[anchor], bytes(segments[4]['data']), {}, set())}
    if name in PROCESS_STRINGS or name == 'enterdb':
        entries, _ = PROCESS_MEMBERS[name]
        check_runtime_member(blob, entries[0])
        segments, symbols = read_code_object(blob)
        base = LEAVES[entries[0]][0]
        expected = [(sym, LEAVES[sym][0] - base) for sym in entries]
        exports = [(1, off, sym) for sym, off in expected]
        if name == 'enterdb':
            exports.append((4, 0, '___WD_Present'))
            section, size, anchor, kind = '_DATA', 1, '___WD_Present', 'WVIDEO presence flag'
        else:
            label, kind = PROCESS_STRINGS[name]
            anchor, size, _ = LOCAL_STRINGS[label]
            section = 'CONST'
        data = [s for s in segments[1:] if s['cls'] == 'DATA' and s['data']]
        if (sorted(exports) != sorted(symbols) or (layout is not None and layout != expected)
                or len(data) != 1 or data[0]['name'] != section or len(data[0]['data']) != size
                or any(fix.segment != 1 for fix in read_fixups(blob))):
            raise ValueError(f'Unexpected {name} runtime sections')
        return {section: (kind, DATA_OFFSETS[anchor], bytes(data[0]['data']), {}, set())}

    if name == 'svgainfo':
        public = '_SuperVGAType_'
        check_runtime_member(blob, public)
        segments, symbols = read_object(blob)
        if (symbols != [(1, 0, public)] or (layout is not None and layout != [(public, 0)])
                or segments[2]['name'] != 'CONST' or len(segments[2]['data']) != 27
                or any(fix.segment != 1 for fix in read_fixups(blob))):
            raise ValueError('Unexpected graphics adapter object layout')
        return {'CONST': ('graphics adapter ROM signatures', DATA_OFFSETS['_graphics_rom_signatures'],
                          bytes(segments[2]['data']), {}, set())}

    if name in ('noefgfmt', 'save8087'):
        if name == 'save8087':
            callback, first, second = '_do_nothing_', '___Save8087', '___Rest8087'
        else:
            callback, first, second = '_no_support_loaded_', '___EFG_printf', '___EFG_scanf'
        check_runtime_member(blob, callback)
        segments, symbols = read_code_object(blob)
        if (symbols != [(1, 0, callback), (4, 0, first), (4, 4, second)]
                or (layout is not None and layout != [(callback, 0)])):
            raise ValueError('Unexpected floating-point fallback layout')
        # Both function pointers refer to the same private CODE entry.
        target = LEAVES[callback][0] - 0x25600 - 0x10000
        payload, targets = bind_data_fields(4, segments[4]['data'], read_externals(blob),
                                            [fix for fix in read_fixups(blob) if fix.segment == 4],
                                            {callback: target}, frame=(5, None))
        if len(payload) != 8 or targets != {0: target, 4: target}:
            raise ValueError(f'Wrong {name} callback pointers')
        if name == 'save8087':
            return {'_DATA': ('runtime spawn callback defaults', DATA_OFFSETS[first],
                              payload, targets, set(targets))}
        return {
            'CONST': ('missing floating-point support message', DATA_OFFSETS['_float_support_message'],
                      bytes(segments[2]['data']), {}, set()),
            '_DATA': ('runtime floating-point callback defaults', DATA_OFFSETS['_float_formatter'],
                      payload, targets, set(targets)),
        }
    if name == 'hook387':
        check_hook_object(blob)
        segments, symbols = read_object(blob)
        if layout is not None and layout != [(n, off) for _, off, n in symbols]:
            raise ValueError('Unexpected hook387 callback layout')
        data = {s['name']: bytes(s['data']) for s in segments if s and s['cls'] == 'DATA' and s['data']}
        # FPArea occupies 128 bytes of BSS and contributes no stored bytes.
        return {
            'CONST': ('runtime DPMI vendor name', DATA_OFFSETS['_dpmi_vendor'], data['CONST'], {}, set()),
            '_DATA': ('x87 hook flags', DATA_OFFSETS['_hooked'], data['_DATA'], {}, set()),
        }
    if name == 'gfxmode':
        # Each mode selects one complete row of 20 pointers in an adapter table.
        bases, devices = {}, set()
        for _, base, size, symbols in TABLES.values():
            if isinstance(symbols, str):
                bases[symbols] = base
                devices.update(range(base, base + size, 80))
            else:
                # Super VGA exports each device separately after the mode
                # numbers and page selectors in the same DATA segment.
                for symbol, offset in symbols.items():
                    bases[symbol] = base + offset
                    devices.add(base + offset)
        payload, targets = bind_initialized_data(blob, '_video_device_table', 140, bases)
        if (set(targets) != set(range(2, 134, 6)) or not set(targets.values()) <= devices
                or payload[-8:] != b'\xff\xff' + bytes(6)):
            raise ValueError('Invalid mode map pointers, sentinel or alignment')
        return {'_DATA': ('graphics mode device map', DATA_OFFSETS['_video_device_table'],
                          payload, targets, set())}

    public, size, section, anchor, length, kind = STRINGS[name]
    segments, symbols = read_object(blob)
    parts = [(i, s['name'], s['cls'], len(s['data'])) for i, s in enumerate(segments) if s and s['data']]
    if [part[1:] for part in parts] != [('_TEXT', 'CODE', size), (section, 'DATA', length)]:
        raise ValueError(f'Unexpected {name} segments')
    code, data = (part[0] for part in parts)
    expected = [(code, 0, public)]
    if name == 'delimmap':
        expected.append((data, 0, anchor))
    if (symbols != expected or (layout is not None and layout != [(public, 0)])
            or any(fix.segment != code for fix in read_fixups(blob))):
        raise ValueError(f'Unexpected {name} public layout or DATA relocation')
    return {section: (kind, DATA_OFFSETS[anchor], bytes(segments[data]['data']), {}, set())}


def verify(name, exe, blob, loaded=None, pointers=None):
    rows = []
    for segment, (kind, offset, payload, targets, code_sites) in sections(name, blob).items():
        row = verify_data_span(exe, blob, name + '.obj', kind, offset, payload, targets,
                               code_sites=code_sites, loaded=loaded, pointers=pointers)
        rows.append(dict(row, object_segment=segment))
    return rows
