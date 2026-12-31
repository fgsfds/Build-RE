"""Verify stored process state and the private bindings of the startup link."""
from struct import pack, unpack_from


MESSAGE = b'Not enough memory to allocate file structures\r\n\0'
HOOKS = ('___atexit', '___int23_exit', '___FPE_handler_exit')
EXEC_FIELDS = (0, 4, 12, 18, 16, 22, 24, 28, 6, 10, 36, 32, 38, 0, 36, 32, 38)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stored_data(blob):
    """Use the second LE object's stored pages, excluding its virtual tail."""
    def word(offset):
        return unpack_from('<I', blob, offset)[0]

    header = word(60)
    require(blob[header:header + 2] == b'LE' and word(header + 0x28) == 4096
            and word(header + 0x44) >= 2, 'Unexpected startup LE layout')
    obj = header + word(header + 0x40) + 24
    size, _, _, first, pages, _ = unpack_from('<6I', blob, obj)
    require(first and pages, 'Missing stored startup DATA')
    start = word(header + 0x80) + (first - 1) * 4096
    return blob[start:start + min(size, pages * 4096)]


def check_storage(data, records, hooks, block, message, entry):
    # The callback table has no literal anchor. The EXEC block has no LEDATA.
    # Prove the stored ranges at their CODE operands, including absent fixups.
    regions = ((hooks, pack('<III', entry, entry, entry)), (block, bytes(40)), (message, MESSAGE))
    for offset, content in regions:
        require(data[offset:offset + len(content)] == content, f'Wrong startup DATA at {offset:#x}')
    sites = [r for r in records if r['object'] == 2 and any(
        offset - r['width'] < r['object_offset'] < offset + len(content) for offset, content in regions)]
    require(len(sites) == 3 and sorted(r['object_offset'] for r in sites) == [hooks, hooks + 4, hooks + 8]
            and all(r['kind'] == 'LE:7' and r['width'] == 4 and r['addend'] == 0
                    and r['target'] == dict(object=1, offset=entry) for r in sites),
            'Wrong exit hook or extra startup DATA relocation')


def check_file_storage(data, records, positions, demo):
    """Check the initialized pointer as well as the memory its users address."""
    heap, errors, modes, streams = ((0x141b8, 0x16a9c, 0x16ab4, 0x14254) if demo else
                                    (0x1344, 0x13a4, 0x13bc, 0x10d8))
    expected = {
        '___nheapbeg': heap, '___MiniHeapRover': heap + 4, '___LargestSizeB4MiniHeapRover': heap + 8,
        '_xlat': errors, '___NFiles': modes, '__iomode': modes + 84, '___iob': streams,
    }
    seen = set()
    for name, pos in positions.items():
        for field in pos['bindings']:
            symbol = field['target'].get('external')
            if symbol in expected:
                require(field['object'] == 2 and field['inferred_base'] == expected[symbol],
                        f'Wrong {name} DATA reference to {symbol}')
                seen.add(symbol)
    require(seen == set(expected), 'Missing stream, heap, error or mode reference')
    table = pack('<20b', 0, 9, 1, 1, 11, 6, 4, 5, 5, 5, 2, 3, -1, -1, 7, 8, 6, 8, 1, -1)
    modes_data = pack('<22I', 20, 1, 2, 2, 3, 2, *([0] * 15), modes + 4)
    regions = ((heap, bytes(12)), (errors, table), (modes, modes_data))
    for offset, content in regions:
        require(data[offset:offset + len(content)] == content, f'Wrong CRT storage at {offset:#x}')
    fields = [r for r in records if r['object'] == 2 and any(
        offset - r['width'] < r['object_offset'] < offset + len(content) for offset, content in regions)]
    require(len(fields) == 1 and fields[0]['object_offset'] == modes + 84 and
            fields[0]['width'] == 4 and fields[0]['kind'] == 'LE:7' and fields[0]['addend'] == 0 and
            fields[0]['target'] == dict(object=2, offset=modes + 4), 'Wrong initial descriptor mode pointer')


def check_data(data, records, positions, demo):
    hooks, block, message, iob = ((0x141ac, 0x173e0, 0x1ec0, 0x14254) if demo else
                                  (0x1338, 0x1358, 0x78, 0x10d8))
    check_storage(data, records, hooks, block, message, positions['exit']['offset'])

    def fields(name):
        return positions[name]['bindings']

    require([(b['target'].get('external'), b['offset']) for b in fields('exit') if not b['relative']]
            == [(HOOKS[i], hooks + 4 * i) for i in (0, 1, 1, 2)], 'Wrong exit hook loads')
    private = [b for b in fields('spawn386') if 'segment' in b['target']]
    require(tuple(b['addend'] for b in private) == EXEC_FIELDS
            and all(b['object'] == 2 and b['inferred_base'] == block
                    and b['target'] == {'segment': 2, 'name': '_DATA', 'size': 40, 'class': 'DATA'}
                    for b in private), 'Wrong DOS EXEC parameter block')
    text, = [b for b in fields('initfile') if 'segment' in b['target']]
    require((text['site'], text['object'], text['offset'], text['addend'],
             text['target']['name'], text['target']['size']) == (69, 2, message, 0, 'CONST', len(MESSAGE)),
            'Wrong stream allocation message')
    for name, expected in [('initfile', [65, 65, 0, 65]), ('ioexit', [0, 130])]:
        actual = [(b['object'], b['inferred_base'], b['addend']) for b in fields(name)
                  if b['target'].get('external') == '___iob']
        require(actual == [(2, iob, delta) for delta in expected], f'Wrong {name} stream fields')
    for name, site, symbol, local, target, delta in (
        ('cmain386', 70, 'exit_', False, 'exit', 1),
        ('exit', 19, '_exit_', False, 'exit', 25),
        ('ioexit', 3, 'docloseall_', True, 'ioexit', 17),
    ):
        call, = [b for b in fields(name) if b['site'] == site]
        require(call['relative'] and call['object'] == 1 and not call['addend']
                and call['target'] == dict(external=symbol, local=local)
                and call['offset'] == positions[target]['offset'] + delta, f'Wrong call to {symbol}')


def check_hooks(fields):
    pointers = [field for field in fields if field['section']['name'] != '_TEXT']
    private = dict(external='_null_exit_rtn_', local=True)
    public = dict(external='__null_int23_exit_', local=False)
    require([p['target'] for p in pointers] == [private, public, private], 'Wrong exit callback scope')
    require(len(fields) == 55 and [p['site'] for p in pointers] == [0, 4, 8] and all(
        p['member']['name'] == 'exit' and p['section']['name'] == '_DATA' and p['section']['size'] == 12
        and p['frame'] == 'target' and p['displacement'] == 0 and p['stored'] == '00000000'
        and not p['relative'] and not p['addend'] and p['kind'] == 'OMF:9' and p['width'] == 4
        for p in pointers), 'Changed CRT callback table')


# WLINK flushes pending fixups between LEDATA writes. In the two ranges
# below it also interleaves writes from other modules on the same page.
# Offsets are relative to the owning function in the selected layout.
INTERLEAVED = {
    ('chk8087', 'demo'): (99, (13, 126, 120, 111, 81, 71, 60, 46, 38, 32, 26, 21)),
    ('grownear', '10.0a'): (55, (1125, 1116, 1100, 1084, 1060, 1393, 1363, 1354, 1345,
                                 173, 70, 36, 23, 17, 4, 459, 421, 691, 594, 588, 572, 553, 536,
                                 862, 842, 829, 720, 701, 1044, 1022, 1013, 1004, 1177)),
    # Restoring the file and heap archive puts the first three fields
    # at the end of this page's order under both 10.5 startup links.
    ('grownear', '10.5'): (55, (1084, 1100, 1116, 1125, 1177, 1345, 1354, 1363, 1393,
                                4, 17, 23, 36, 70, 173, 421, 459, 536, 553, 572, 588,
                                594, 691, 701, 720, 829, 842, 862, 1004, 1013, 1022, 1044, 1060)),
}


def check_service_order(relocations, positions, table, *, demo, legacy):
    """Check CODE site order and both DATA callbacks in loader order."""
    layout = 'demo' if demo else ('10.0a' if legacy else '10.5')
    mode = 'reverse_within_blocks' if demo or legacy else 'input'
    for name, pos in positions.items():
        order = pos['fixup_order']
        fields = {b['site']: dict(object=b['object'], offset=b['offset'])
                  for b in pos['bindings'] if not b['relative']}
        require(order['unique_sites'] == len(fields), f'Incomplete {name} absolute bindings')
        pages = order['pages']
        special = INTERLEAVED.get((name, layout))
        if special:
            count, expected = special
            sites = []
            for r in relocations:
                site = r['site'] - pos['address']
                if site in fields and r['object'] == 1:
                    require(r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                            and r['target'] == fields[site], f'Changed {name} target')
                    sites.append(site)
            require(len(pages) == 1 and pages[0]['interleaved'] == count
                    and pages[0]['fields'] == len(fields) == len(expected) and tuple(sites) == expected,
                    f'Changed interleaved {name} fixups')
        else:
            require(sum(p['fields'] for p in pages) == len(fields)
                    and all(mode in p['compatible'] and not p['interleaved'] for p in pages),
                    f'Changed {name} loader order')
    callbacks = [r for r in relocations if r['object'] == 2 and
                 table - r['width'] < r['object_offset'] < table + 8]
    expected = [table + 4, table] if demo or legacy else [table, table + 4]
    require([r['object_offset'] for r in callbacks] == expected
            and all(r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == dict(object=1, offset=positions['noefgfmt']['offset'])
                    for r in callbacks), 'Wrong startup service callback order or target')
