"""Match complete WLINK driver objects to individual demo procedures."""
import hmi_hardware
from le_fixups import pointer_range


# WLINK base, then each public in object order with demo address, bytes and LE sites.
# The demo places the PIT and allocation routines before their sibling entries.
BRIDGES = {
    'timerirq': (0x132ec, (
        ('mask_timer_irq_', 0x64e70, 44, 1),
        ('unmask_timer_irq_', 0x64e9c, 44, 1),
        ('program_pit_', 0x64d6f, 70, 1),
    )),
    'audiocmd': (0x161b4, (
        ('driver_command_5_', 0x66641, 35, 0),
        ('driver_command_0_', 0x66664, 35, 0),
        ('read_driver_parameters_', 0x66687, 68, 4),
        ('driver_command_3_', 0x66724, 48, 0),
        ('driver_secondary_command_1_', 0x66754, 35, 0),
        ('driver_configure_secondary_', 0x66777, 53, 0),
        ('driver_secondary_command_4_', 0x667ac, 41, 0),
        ('driver_secondary_command_2_', 0x667d5, 38, 0),
        ('driver_secondary_command_3_', 0x667fb, 39, 0),
        ('allocate_dos_buffer_', 0x6654a, 54, 0),
    )),
    'windi': (0x16372, (
        ('windows_driver_interrupt_', 0x6684c, 53, 0),
        ('windows_driver_interrupt_stop_', 0x66881, 53, 0),
    )),
    'gdt': (0x163dc, (
        ('get_driver_tables_', 0x668b6, 63, 4),
    )),
    'sdc': (0x1641b, (
        ('set_driver_callback_', 0x6693f, 54, 1),
    )),
    'qwin': (0x16451, (
        ('query_dpmi_memory_', 0x66975, 43, 2),
        ('query_windows_version_', 0x669a0, 29, 0),
    )),
    'rds': (0x16499, (
        ('release_dos_selector_', 0x669fe, 46, 0),
    )),
    'audcmds': (0x164c7, (
        ('get_audio_data_selector_', 0x66b6b, 4, 0),
        ('get_audio_code_selector_', 0x66b6f, 4, 0),
    )),
}


def ranges():
    return [(start, size, count) for _, entries in BRIDGES.values()
            for _, start, size, count in entries]


def check_procedure(original, linked, sites, fields, data):
    """Check both encodings of each data pointer and every other byte."""
    if len(original) != len(linked) or set(sites) != {field['site'] for field in fields}:
        raise ValueError('HMI procedure size or relocation sites differ')
    end = 0
    for field in fields:
        site = field['site']
        if site < end or site + 4 > len(original):
            raise ValueError('Overlapping or out-of-bounds HMI operand')
        if original[end:site] != linked[end:site]:
            raise ValueError('HMI instruction bytes differ')
        target = field['target'].get('external')
        if field['relative'] or field['object'] != 2 or field['addend'] or target not in data:
            raise ValueError('Unexpected HMI data binding')
        demo_address, native_offset = data[target]
        if (sites[site] != demo_address
                or int.from_bytes(original[site:site + 4], 'little') != demo_address - 0x80000
                or int.from_bytes(linked[site:site + 4], 'little') != native_offset
                or field['inferred_base'] != native_offset or field['offset'] != native_offset):
            raise ValueError(f'Wrong HMI data provider for {target}')
        end = site + 4
    if original[end:] != linked[end:]:
        raise ValueError('HMI instruction bytes differ')


def verify_bridges(modules, scopes, data, demo, linked, page, pointers):
    """Keep whole native objects intact even where the demo splits the publics."""
    for (name, (base, entries)), item in zip(BRIDGES.items(), modules, strict=True):
        module, = item['matches']
        pos, = module['placements']
        if (module['member'] or pos['address'] != base or not pos['wlink']['supported']
                or module['publics'] != scopes[name]['symbols']):
            raise ValueError(f'Unverified HMI bridge placement for {name}')
        cursor = 0
        total = 0
        for (symbol, address, size, count), public in zip(entries, module['publics'], strict=True):
            if public['local'] or public['name'] != symbol or public['offset'] != cursor:
                raise ValueError(f'Unexpected HMI public at {name}+{cursor}')
            fields = [dict(row, site=row['site'] - cursor) for row in pos['bindings']
                      if cursor <= row['site'] < cursor + size]
            if len(fields) != count:
                raise ValueError(f'Unexpected HMI fixup count for {symbol}')
            src = address + 0x25600
            dst = page + base - 0x10000 + cursor
            if src + size > len(demo) or dst + size > len(linked):
                raise ValueError(f'Truncated HMI procedure {symbol}')
            check_procedure(demo[src:src + size], linked[dst:dst + size],
                            pointer_range(pointers, address, size), fields, data)
            cursor += size
            total += count
        if cursor != module['segment']['size'] or total != len(pos['bindings']):
            raise ValueError(f'Unaccounted HMI bytes or bindings in {name}')


def verify_calls(positions, demo):
    """Check every call from recovered HMI code to a driver or IRQ public."""
    targets = {}
    for base, entries in BRIDGES.values():
        for symbol, address, size, _ in entries:
            targets[symbol] = (address if demo else base) - 0x10000
            base += size
    for symbol, pair in hmi_hardware.destinations().items():
        targets[symbol] = pair[0 if demo else 1] - 0x10000
    targets['query_extender_'] = targets['query_windows_version_']
    targets['release_exchange_block_'] = targets['release_dos_selector_']
    targets['read_driver_image_'] = targets['_dos_read_']
    # Five earlier entries have no direct callers in the archive. Two have
    # alternate names above. The timer vector is installed through pointers.
    for name in ('query_dpmi_memory_', 'query_windows_version_', 'release_dos_selector_',
                 'get_audio_data_selector_', 'get_audio_code_selector_', 'timer_irq_',
                 '_dos_read_', '_dos_write_', 'dos_search_status_'):
        del targets[name]
    calls = []
    for name, position in positions.items():
        for field in position['bindings']:
            target = field['target'].get('external')
            if target not in targets:
                continue
            if (not field['relative'] or field['object'] != 1 or field['addend']
                    or field['inferred_base'] != targets[target] or field['offset'] != targets[target]):
                raise ValueError(f'Wrong HMI call target for {target}')
            calls.append((name, field['site'], target))
    if (len(calls) != 124 or len({(name, site) for name, site, _ in calls}) != 124
            or {target for _, _, target in calls} != targets.keys()):
        raise ValueError('Unexpected set of HMI bridge calls')
    return calls
