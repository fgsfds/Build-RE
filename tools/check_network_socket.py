"""Exercise the three IPX socket calls and the address updates in a bounded guest."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack

from unicorn import UC_HOOK_INTR

from bind_network_init import DATA as INIT_DATA
from check_network_init import MEMORY
from check_serial_init import DS, STACK, STOP, put
from differential import (Contract, Machine, Observation, Region, bind_bodies,
                          first_difference, require_mutations_detected)
from verify_c_leaf import DATA_OFFSETS


ENTRY, SIZE = 0x43734, 214
OFFSETS = {name: DATA_OFFSETS[name] for name in
           ('_transport', '_socket', '_compaddr', '_mycompaddr', '_ecbget', '_ecbput')}
LOCATIONS = ((ENTRY, DS, 0x26450), (0x320000, 0x100000, 0x17230))
# Transport, old socket, requested port in EAX, open result in AL.
CASES = {
    'local': (0, 0x1234, 0x9876, 0),
    'serial': (4, 0xffff, 0xface0123, 0),
    'ipx': (5, 0x9876, 0xa5a52345, 0),
    'negative_dx': (6, 0x7fff, 0x8000, 0),
    'zero': (255, 0x8000, 0, 0),
    'reopen': (5, 0xffa1, 0xffa1, 0),
    'busy': (5, 0xfedc, 0x4678, 1),
    'high_status_bit': (255, 0, 0x5321ffff, 0x80),
}


def initial(case, event):
    mode, old, _, _ = case
    data = bytearray(MEMORY)
    put(data, OFFSETS['_transport'], mode, 1)
    put(data, OFFSETS['_socket'], old, 2)
    put(data, OFFSETS['_ecbget'], event)
    put(data, OFFSETS['_ecbput'], event + 48)
    return data, bytearray(b'\xa5' * 48 + b'\x5a' * 48)


def expected(case, event):
    mode, old, requested, error = case
    new = requested & 0xffff
    data, ecb = initial(case, event)
    port = pack('<H', new)
    put(data, OFFSETS['_socket'], new, 2)
    calls = []
    result = 0
    if mode >= 5:
        # The old socket is still visible during the first close. Errors
        # on either close are ignored. The new port stays set on failure.
        for ax, bx, value in ((0, 1, old), (0, 1, new), (255, 0, new)):
            dx = value if value < 0x8000 else value | 0xffff0000
            calls.append(('int', 0x7a, ax, bx, 0, dx, value))
        if error:
            result = 0xfffffffe
        else:
            ecb[10:12] = port
            at = OFFSETS['_mycompaddr']
            data[at + 10:at + 12] = port
            for i in range(16):
                at = OFFSETS['_compaddr'] + 12 * i
                data[at + 10:at + 12] = port
    return Observation({'eax': result}, {'DS': bytes(data), 'ECBs': bytes(ecb)}, tuple(calls))


def exercise(body, case, location=LOCATIONS[0]):
    entry, ds, event = location
    data, ecb = initial(case, event)
    contract = Contract(entry, STOP, STACK, 4, results=('eax',), instruction_limit=512,
                        preserved=('ebx', 'ecx', 'edx', 'ebp', 'esi', 'edi'))
    m = Machine(contract, body, [Region('DS', ds, len(data)), Region('ECBs', event, len(ecb))])
    m.write(ds, data)
    m.write(event, ecb)

    def interrupt(_cpu, number, _user):
        value = int.from_bytes(m.read(ds + OFFSETS['_socket'], 2), 'little')
        m.record('int', number, m.register('eax'), m.register('ebx'),
                 m.register('ecx'), m.register('edx'), value)
        status = 0xfe if m.register('ebx') == 1 else case[3]
        m.set_register('eax', 0x12345600 | status)
        for reg in ('ebx', 'ecx', 'edx'):
            m.set_register(reg, 0xbaadfedc)

    hook = m.cpu.hook_add(UC_HOOK_INTR, interrupt)
    try:
        return m.run(dict(eax=case[2], ebx=0x11111111, ecx=0x22222222, edx=0x33333333,
                          esi=0x44444444, edi=0x55555555, ebp=0x66666666, eflags=0x202))
    finally:
        m.cpu.hook_del(hook)


def verify(exe, obj):
    for name, offset in OFFSETS.items():
        if name != '_compaddr':
            assert offset == INIT_DATA[name], name
    for location in LOCATIONS:
        reference, candidate, count = bind_bodies(
            exe, obj, 'set_network_socket_', ENTRY, SIZE, OFFSETS, {}, data_base=location[1])
        assert reference == candidate and count == 17
        for name, case in CASES.items():
            want = expected(case, location[2])
            for source, body in (('original', reference), ('candidate', candidate)):
                diff = first_difference(want, exercise(body, case, location))
                assert not diff, f'{source} {name} at {location[0]:#x}: {diff}'
        if location == LOCATIONS[0]:
            original = reference

    mutations = []
    for name, case, site, old, new in (
            ('transport-threshold', 'ipx', 0x0f, 5, 6),
            ('wrong-close', 'ipx', 0x31, 1, 2),
            ('partial-status', 'high_status_bit', 0x58, 255, 1),
            ('last-peer', 'ipx', 0xcc, 16, 15)):
        body = bytearray(original)
        assert body[site] == old
        body[site] = new
        mutations.append((name, bytes(body), CASES[case]))
    return require_mutations_detected('network-socket', original, mutations, exercise)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    obj = (args.build / 'ipxsock.obj').read_bytes()
    detected = verify(args.exe.read_bytes(), obj)
    report = dict(fixture='network-socket', status='PASS', inventory_eligible=False,
                  exact_verified=True, candidate_object_sha256=sha256(obj).hexdigest(),
                  candidate_bytes=SIZE, candidate_absolute_fixups=17, cases=list(CASES),
                  cases_passed=len(CASES) * len(LOCATIONS), locations=LOCATIONS,
                  negative_controls_detected=detected)
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"PASS: {report['cases_passed']} socket cases, {len(detected)} negative controls")


if __name__ == '__main__':
    main()
