"""Matched debug argument declarations; retail RET stubs are not active consumers."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

DECLARATIONS = (
    ('network_hex_dump_newline', 'net.c', 'DumpHexData_', '\n'),
    ('network_hex_dump_byte_format', 'net.c', 'DumpHexData_', '%02x'),
    ('serial_register_set_bit', 'serial.c', 'DumpRegisters_', '1'),
    ('serial_register_clear_bit', 'serial.c', 'DumpRegisters_', '0'),
    ('serial_register_dump_newline', 'serial.c', 'DumpRegisters_', '\n'),
)
ORIGINS = dict(zip(RELEASES, ((13325,13327,14216,14218,14220),
                            (12801,12803,13724,13726,13728),
                            (13409,13411,14092,14094,14096))))
NEW_FIELDS = dict(zip(RELEASES, ((0,1,2,3,4),(0,1,2,3,4),(2,3))))
PINS = dict(zip(RELEASES, (
    ('c1d0919fc76f636d974452fd6c413659fb44bc15e6567884c2ad127bb9f50222',
     'cd82882c83a6fb5cbf2780bcc4137d698a11ae6104a98ced3a4f000e90c96ccc'),
    ('c1d0919fc76f636d974452fd6c413659fb44bc15e6567884c2ad127bb9f50222',
     '99d7bb3538424b8f8736293a308376021588069ea40948719e291bbb5fb138ca'),
    ('6293cfd466c303614e6d60a7bb6f33aaec14bf2f00a267138e324113874aa0f6',
     '26743070c77e67b865a5ec583a938780b0eb69c202888c2b16fe05a4df33c353'))))


@dataclass(frozen=True)
class DebugText:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, CROSSVERSION_DEBUG_FIELD=self.selector)


def debug_fields(release):
    require(release in RELEASES, 'Unknown cross-version debug release')
    result = tuple(DebugText(ORIGINS[release][index], index, DECLARATIONS[index][3].encode('ascii') + b'\0')
                   for index in NEW_FIELDS[release])
    require((sha256(b''.join(field.body for field in result)).hexdigest(),
             sha256(pack(f'<{len(result)}I', *(field.origin for field in result))).hexdigest()) == PINS[release],
            'Debug declarations differ from independent original inventory')
    return result


def verify_fields(span, row, code=None):
    selector = row.get('field')
    require(type(selector) is int, 'Invalid cross-version debug selector')
    model = next((field for field in debug_fields(row.get('release')) if field.selector == selector), None)
    require(model is not None, 'Debug counterpart is already covered or not proved here')
    expected = dict(offset=0, size=len(model.body), kind='crossversion_debug_text_fields',
                    release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == 'crossversion_debug_text.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Cross-version debug text, placement, fixups or data attribution differs')
