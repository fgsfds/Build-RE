"""Verify the resident HMI assembly and the shared DOS reader against the demo."""
from le_fixups import pointer_range


# Native object base, then public name, demo address, size and absolute sites.
MODULES = {
    'hmiprot': (0x164d0, (
        ('lock_memory_region_', 0x66391, 61, 0),
        ('unlock_memory_region_', 0x663ce, 61, 0),
        ('allocate_driver_memory_', 0x6640b, 172, 3),
        ('release_driver_memory_', 0x664b7, 54, 0),
        ('get_driver_alias_', 0x664ed, 93, 0),
        ('release_dos_buffer_', 0x66580, 43, 0),
        ('copy_far_driver_interface_', 0x665e5, 92, 0),
        ('read_driver_command_table_', 0x666cb, 89, 0),
        ('copy_driver_record_', 0x668f5, 74, 3),
        ('allocate_exchange_block_', 0x669bd, 65, 0),
        ('query_dpmi_buffer_', 0x66a2c, 108, 3),
        ('free_dpmi_buffer_', 0x66a98, 77, 2),
        ('map_dpmi_buffer_', 0x66ae5, 54, 0),
        ('driver_command_11_', 0x66b45, 38, 0),
        ('timer_irq_', 0x64cfd, 114, 9),
        ('install_timer_vector_', 0x64db5, 187, 11),
        ('restore_timer_vector_', 0x64ec8, 124, 6),
        ('chain_original_timer_', 0x64f44, 89, 10),
    )),
    'dosio': (0x16b0c, (
        ('_dos_read_', 0x6e666, 42, 0),
        ('_dos_write_', 0x6e690, 7, 0),
    )),
    'dossstat': (0x16b3d, (
        ('dos_search_status_', 0x6e78e, 19, 0),
    )),
}


CALLS = {'timer_irq_': '__GETDS', '_dos_read_': 'dos_search_status_',
         'dos_search_status_': 'set_dos_errno_'}


def ranges(*, include_shared=False):
    # The stream trial already owns the two DOS I/O entries and status helper.
    return [(start, size, count) for name, (_, entries) in MODULES.items()
            if include_shared or name == 'hmiprot' for _, start, size, count in entries]


def destinations():
    targets = {}
    for base, entries in MODULES.values():
        for symbol, address, size, _ in entries:
            targets[symbol] = address, base
            base += size
    return targets


def read32(code, offset):
    if offset < 0 or offset + 4 > len(code):
        raise ValueError('Truncated HMI field')
    return int.from_bytes(code[offset:offset + 4], 'little')


def check_call(code, site, base, target):
    displacement = (target - base - site - 4) & 0xffffffff
    if not 1 <= site <= len(code) - 4 or code[site - 1] != 0xe8 or read32(code, site) != displacement:
        raise ValueError('Wrong HMI relative call')


def check_entry(symbol, demo, native, fields, sites, data, runtime):
    """Match every byte, including both code pointers installed by the IRQ setup."""
    targets = destinations()
    targets.update(runtime)
    original, linked = targets[symbol]
    if len(demo) != len(native) or set(sites) != {f['site'] for f in fields if not f['relative']}:
        raise ValueError('Unexpected HMI absolute sites')
    previous = 0
    called = []
    vectors = []
    for field in fields:
        site = field['site']
        if site < previous or site + 4 > len(demo) or demo[previous:site] != native[previous:site]:
            raise ValueError('Changed HMI opcode or overlapping operands')
        previous = site + 4
        target = field['target'].get('external')
        if field['relative']:
            if (field['object'] != 1 or field['addend'] or target != CALLS.get(symbol)
                    or target not in targets or field['offset'] != targets[target][1] - 0x10000
                    or field['inferred_base'] != field['offset']):
                raise ValueError('Unexpected HMI service call')
            check_call(demo, site, original, targets[target][0])
            check_call(native, site, linked, targets[target][1])
            called.append(target)
            continue
        if field['object'] == 1:
            start, offset = targets['timer_irq_']
            base = MODULES['hmiprot'][0]
            if (symbol != 'install_timer_vector_' or site not in (0x61, 0x8d)
                    or field['target'].get('name') != '_TEXT' or field['target'].get('segment') != 1
                    or field['addend'] != offset - base
                    or field['inferred_base'] != base - 0x10000):
                raise ValueError('Unexpected HMI vector binding')
            vectors.append(site)
            reference, value = start - 0x10000, offset - 0x10000
        elif field['object'] == 2 and target in data and not field['addend']:
            start, value = data[target]
            reference = start - 0x80000
            if field['inferred_base'] != value:
                raise ValueError('Wrong HMI DATA provider')
        else:
            raise ValueError('Unexpected HMI operand')
        if (sites[site] != start or read32(demo, site) != reference
                or read32(native, site) != value or field['offset'] != value):
            raise ValueError('Wrong HMI pointer')
    if vectors != ([0x61, 0x8d] if symbol == 'install_timer_vector_' else []):
        raise ValueError('Missing HMI vector binding')
    if called != ([CALLS[symbol]] if symbol in CALLS else []) or demo[previous:] != native[previous:]:
        raise ValueError('Changed HMI service calls or trailing bytes')


def verify(modules, scopes, data, demo, linked, page, pointers, legacy):
    # Both versions bind these calls to the selected CRT. The procedures in
    # the runtime itself are outside the HMI coverage totals.
    runtime = {'__GETDS': (0x601d4, 0x174bc if legacy else 0x174f0),
               'set_dos_errno_': (0x6571d, 0x16b7d if legacy else 0x16b7c)}
    for (name, (base, entries)), row in zip(MODULES.items(), modules, strict=True):
        module, = row['matches']
        pos, = module['placements']
        if (module['member'] or pos['address'] != base or not pos['wlink']['supported']
                or module['publics'] != scopes[name]['symbols']):
            raise ValueError(f'Wrong HMI object placement for {name}')
        cursor = used = 0
        for (symbol, start, size, absolute), public in zip(entries, module['publics'], strict=True):
            if public['local'] or public['name'] != symbol or public['offset'] != cursor:
                raise ValueError(f'Wrong HMI entry at {name}+{cursor}')
            src, dst = start + 0x25600, page + base - 0x10000 + cursor
            fields = [dict(f, site=f['site'] - cursor) for f in pos['bindings']
                      if cursor <= f['site'] < cursor + size]
            sites = pointer_range(pointers, start, size)
            if len(sites) != absolute or src + size > len(demo) or dst + size > len(linked):
                raise ValueError(f'Wrong HMI range for {symbol}')
            check_entry(symbol, demo[src:src + size], linked[dst:dst + size], fields, sites, data, runtime)
            cursor += size
            used += len(fields)
        if cursor != module['segment']['size'] or used != len(pos['bindings']):
            raise ValueError(f'Incomplete HMI fields or bytes in {name}')
