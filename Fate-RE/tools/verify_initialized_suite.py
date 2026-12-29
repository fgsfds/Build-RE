"""Verify source-generated initialized DATA ranges without counting BSS or duplicates."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from compare_exe import TARGET_SHA256
from le_fixups import read_le_fixups
from verify_assembly_suite import require_disjoint


def section_verifiers():
    """Use the same module owners for verification and exact image construction."""
    import verify_menu_records
    import verify_hmi_state
    import verify_runtime_tables
    import verify_startup_data
    owners = {}
    for verifier in (verify_menu_records, verify_hmi_state, verify_runtime_tables, verify_startup_data):
        for name in verifier.UNITS:
            if name in owners:
                raise ValueError(f'Duplicate initialized data owner for {name}')
            owners[name] = verifier
    return owners


def verification_views(exe, loaded, pointers):
    if loaded is None:
        from check_start_hook import image
        if hashlib.sha256(exe).hexdigest() != TARGET_SHA256:
            raise ValueError('Unknown FATE.EXE')
        loaded = image(exe)
    if pointers is None:
        pointers = read_le_fixups(exe)['pointers']
    return loaded, pointers


def verify_crt_records(exe, crt_blob, loaded=None, pointers=None):
    """Check all eight callbacks including the loader-supplied final byte."""
    loaded, pointers = verification_views(exe, loaded, pointers)
    raw, ds = 0xb4fb4, 0x199b4
    from bind_crt_records import TARGETS as targets, bind_crt_records
    tables = bind_crt_records(crt_blob)
    size = 6 * len(targets)
    header = struct.unpack_from('<I', exe, 0x3c)[0]
    pages, = struct.unpack_from('<I', exe, header + 0x14)
    page_size, final_page_size = struct.unpack_from('<II', exe, header + 0x28)
    page_data, = struct.unpack_from('<I', exe, header + 0x80)
    stored_end = page_data + (pages - 1) * page_size + final_page_size
    stored_size = size - 1
    address = 0x80000 + ds
    expected = {address + 6 * i + 2: target for i, target in enumerate(targets)}
    if (len(tables) != size or stored_end != len(exe) or stored_end != raw + stored_size
            or tables[:stored_size] != exe[raw:stored_end] or tables[stored_size:] != b'\0'
            or {site: target for site, target in pointers.items()
                if address <= site < address + size} != expected):
        raise ValueError('CRT table DATA differs')
    relocated = bytearray(tables)
    for site, target in expected.items():
        offset = site - address
        if struct.unpack_from('<I', tables, offset)[0] + 0x10000 != target:
            raise ValueError('CRT table CODE operand differs')
        struct.pack_into('<I', relocated, offset, target)
    if relocated != loaded[address:address + size]:
        raise ValueError('Loaded CRT table DATA differs')
    return dict(kind='CRT initializer and finalizer records',
                object='crtinitr.obj', object_sha256=hashlib.sha256(crt_blob).hexdigest(),
                bytes=stored_size, loaded_bytes=size,
                payload_sha256=hashlib.sha256(tables).hexdigest(),
                raw_offset=hex(raw), ds_offset=hex(ds), le_targets=len(expected))


def verify_descriptors(exe, descriptor_object, loaded=None, pointers=None):
    """Check the complete descriptor table and its self-reference in either validation path."""
    loaded, pointers = verification_views(exe, loaded, pointers)
    raw, ds = 0xb20b4, 0x16ab4
    from bind_dos_descriptor_defaults import bind_descriptor_defaults
    descriptor_defaults, _ = bind_descriptor_defaults(descriptor_object)
    address = 0x80000 + ds
    size, pointer_offset, table_offset = 88, 84, 4
    targets = {address + pointer_offset: address + table_offset}
    if (len(descriptor_defaults) != size or descriptor_defaults != exe[raw:raw + size]
            or {site: target for site, target in pointers.items()
                if address <= site < address + size} != targets
            or struct.unpack_from('<I', descriptor_defaults, pointer_offset)[0] != ds + table_offset):
        raise ValueError('DOS descriptor defaults DATA differs')
    relocated = bytearray(descriptor_defaults)
    struct.pack_into('<I', relocated, pointer_offset, address + table_offset)
    if relocated != loaded[address:address + size]:
        raise ValueError('Loaded DOS descriptor defaults DATA differs')
    return dict(kind='runtime DOS descriptor defaults', object='dosdesc.obj', bytes=size,
                object_sha256=hashlib.sha256(descriptor_object).hexdigest(),
                payload_sha256=hashlib.sha256(descriptor_defaults).hexdigest(),
                raw_offset=hex(raw), ds_offset=hex(ds), le_targets=len(targets))


def verify_graphics_table(name, exe, blob, loaded=None, pointers=None):
    """Verify the initialized segment and every callback's loaded CODE target."""
    from graphics_device_data import TABLES, bind_table
    loaded, pointers = verification_views(exe, loaded, pointers)
    kind, ds, size, _ = TABLES[name]
    payload, targets = bind_table(name, blob)
    address, raw = 0x80000 + ds, 0x9b600 + ds
    actual = {site: target for site, target in pointers.items() if address <= site < address+size}
    expected = {address+offset: target for offset, target in targets.items()}
    relocated = bytearray(payload)
    for offset, target in targets.items():
        struct.pack_into('<I', relocated, offset, target)
    if (actual != expected or payload != exe[raw:raw+size]
            or relocated != loaded[address:address+size]):
        raise ValueError(f'{kind} callback DATA differs')
    return dict(kind=kind, object=name, object_sha256=hashlib.sha256(blob).hexdigest(),
                bytes=size, payload_sha256=hashlib.sha256(payload).hexdigest(),
                raw_offset=hex(raw), ds_offset=hex(ds), le_targets=len(targets))


def verify(exe, directory, binaries):
    from verify_cache_unit import verify as cache_verify
    from verify_network_defaults import verify as defaults_verify
    from check_realcom import verify as handler_verify
    from verify_nearby_force_constants import verify as force_verify
    from verify_startup_strings import verify as strings_verify
    if hashlib.sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown FATE.EXE')
    cache = cache_verify(exe, (directory/'cacheunt.obj').read_bytes())
    defaults = defaults_verify(exe, (directory/'netdefs.obj').read_bytes())
    handler = handler_verify(exe, (binaries/'realcom.bin').read_bytes())
    force = force_verify(exe, (directory/'forcecon.obj').read_bytes())
    rows = [dict(kind='nearby-force floating constants', object='forcecon.obj',
                 object_sha256=force['object_sha256'], bytes=force['bytes'],
                 raw_offset=force['raw_file_offset'], ds_offset=force['data_object_offset'])]
    for segment, size in [('CONST', cache['diagnostic_bytes']),
                          ('DATA', cache['matching_initialized_data_bytes']-cache['diagnostic_bytes'])]:
        rows.append(dict(kind='cache '+segment, object='cacheunt.obj',
                         object_sha256=cache['object_sha256'], bytes=size,
                         raw_offset=cache['initialized_raw_offsets'][segment]))
    for row in defaults['scalars']:
        rows.append(dict(row, kind='network scalar', object='netdefs.obj',
                         object_sha256=defaults['object_sha256']))
    rows.append(dict(kind='real-mode handler stored in DATA', binary='realcom.bin',
                     payload_sha256=handler['payload_sha256'], bytes=handler['initialized_bytes'],
                     raw_offset=handler['raw_offset'], ds_offset=handler['ds_offset']))
    strings = strings_verify(exe, (directory/'maintext.obj').read_bytes())
    rows.append(dict(kind='startup strings', object='maintext.obj',
                     object_sha256=strings['object_sha256'], bytes=strings['bytes'],
                     raw_offset=strings['raw_offset'], ds_offset=strings['ds_offset']))
    from verify_animation_defaults import SCALAR_OBJECTS
    for name, kind in [('animdefs', 'animation defaults'),
                       ('arcdefs', 'text archive defaults'), ('menudefs', 'menu defaults'),
                       ('lvldefs', 'level clocks, HUD state and board names'),
                       ('navdata', 'board navigation layouts'), ('framedat', 'board scripts and animation tables'),
                       ('svtext', 'save game file and status strings'),
                       ('sprdefs', 'interaction defaults and sprite templates'),
                       ('seqtexts', 'sequence and sprite diagnostics'),
                       ('termdata', 'terminal records and inventory defaults'),
                       ('actstate', 'inventory, actor waypoints and sprite templates'),
                       ('cfgdata', 'interaction configuration and defaults')]:
        obj = name + '.obj'
        verified = SCALAR_OBJECTS[name](exe, (directory / obj).read_bytes())
        row = dict(kind=kind, object=obj, object_sha256=verified['object_sha256'], bytes=verified['bytes'],
                   raw_offset=verified['raw_offset'], ds_offset=verified['ds_offset'])
        if name != 'animdefs':
            row['payload_sha256'] = verified['payload_sha256']
        rows.append(row)
    from check_start_hook import image
    loaded = image(exe)
    pointers = read_le_fixups(exe)['pointers']
    from verify_key_bindings import verify as verify_keys
    rows.extend(verify_keys(exe, (directory/'keyunit.obj').read_bytes(), loaded, pointers))
    for name, verifier in section_verifiers().items():
        blob = (directory / (name + '.obj')).read_bytes()
        rows.extend(verifier.verify(name, exe, blob, loaded, pointers))
    import verify_plain_data
    for name in verify_plain_data.UNITS:
        blob = (directory / (name + '.obj')).read_bytes()
        rows.extend(verify_plain_data.verify(name, exe, blob, loaded, pointers))
    from verify_runtime_data_defaults import verify as verify_runtime_defaults
    rows.extend(verify_runtime_defaults(exe, (directory/'rtdefs.obj').read_bytes()))
    payload = (binaries/'ipx_receive_callback.bin').read_bytes()
    raw, ds, size = 0xaf466, 0x13e66, 384
    address = 0x80000 + ds
    if (len(payload) != size or payload != exe[raw:raw + size]
            or payload != loaded[address:address + size]
            or any(address <= site < address + size for site in pointers)):
        raise ValueError('Real-mode IPX callback DATA differs')
    rows.append(dict(kind='real-mode IPX callback stored in DATA', binary='ipx_receive_callback.bin',
                     bytes=size, payload_sha256=hashlib.sha256(payload).hexdigest(),
                     raw_offset=hex(raw), ds_offset=hex(ds)))
    from graphics_device_data import TABLES
    for name in TABLES:
        rows.append(verify_graphics_table(name, exe, (directory/name).read_bytes(), loaded, pointers))
    rows.append(verify_descriptors(exe, (directory / 'dosdesc.obj').read_bytes(), loaded, pointers))
    rows.append(verify_crt_records(exe, (directory/'crtinitr.obj').read_bytes(), loaded, pointers))
    residual = (binaries/'remaining_initialized_data.bin').read_bytes()
    offset = 0
    for ds, size in (
        (0x56, 2), (0x61b, 1), (0x1346, 2), (0x1359, 3), (0x1366, 2),
        (0x18cb, 1), (0x1c4a, 2), (0x1e7e, 2), (0x1e8b, 1), (0x1efb, 1),
        (0x1f17, 1), (0x1f1d, 3), (0x2021, 3), (0x12d91, 3), (0x12dd2, 2),
        (0x13cd9, 3), (0x16c06, 2), (0x16d19, 3), (0x17ec2, 2), (0x199a6, 2),
        (0x199a9, 3),
    ):
        payload = residual[offset:offset + size]
        raw, address = 0x9b600 + ds, 0x80000 + ds
        if (payload != bytes(size) or payload != exe[raw:raw + size]
                or payload != loaded[address:address + size]
                or any(address <= site < address + size for site in pointers)):
            raise ValueError(f'Initialized alignment differs at DS:{ds:#x}')
        rows.append(dict(kind='stored alignment', binary='remaining_initialized_data.bin',
                         binary_offset=offset, bytes=size,
                         payload_sha256=hashlib.sha256(payload).hexdigest(),
                         raw_offset=hex(raw), ds_offset=hex(ds), le_targets=0))
        offset += size
    if len(residual) != offset:
        raise ValueError('Remaining initialized DATA size differs')
    require_disjoint([(int(row['raw_offset'], 16), int(row['raw_offset'], 16)+row['bytes'])
                      for row in rows])
    # Preserve raw OMF provenance and also pin content without its source timestamp.
    from omf_identity import content_digest
    from graphics_device_data import TABLES
    for row in rows:
        if 'object' in row:
            blob = (directory / row['object']).read_bytes()
            if hashlib.sha256(blob).hexdigest() != row['object_sha256']:
                raise ValueError('Initialized object provenance differs')
            if row['object'] not in TABLES:
                row['object_content_sha256'] = content_digest(blob)
    return dict(target_sha256=TARGET_SHA256, initialized_data_bytes=sum(row['bytes'] for row in rows),
                bss_initialized_coverage=0, final_linked_placement_verified=False,
                complete_original_modules=0, spans=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('objects', type=Path)
    parser.add_argument('binaries', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.executable.read_bytes(), args.objects, args.binaries)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(f"PASS: {result['initialized_data_bytes']} initialized DATA bytes, no overlapping ranges or BSS coverage")
