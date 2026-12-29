"""September-only network diagnostic ASCIIZ literals in Object 3."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

SEPTEMBER = RELEASES[2]
DECLARATIONS = (
    ('net_syncing_msg', 'input.c', 'Syncing...\n'),
    ('net_sending_sync_msg', 'input.c', 'Sending NET_SYNC to node %d\n'),
    ('net_waiting_sync_msg', 'input.c', 'Waiting for NET_SYNC signal from %d nodes...\n'),
    ('net_received_sync_msg', 'input.c', 'Received NET_SYNC from node %d\n'),
    ('net_weird_packet_msg', 'input.c', 'Weird net packet type %d received...\n'),
    ('net_locate_nodes_msg', 'net.c', '\nAttempting to Locate %d Nodes.\n'),
)
ORIGINS = (0x0010c8, 0x0010d4, 0x0010f1, 0x00111f, 0x001204, 0x003597)
BODY_PIN = '33713e489b6b46f9c23451673f3d60f93ba99814f5ac4c346d9187520d1571b1'
ORIGIN_PIN = '2135466b7eb87d2527566cee8d58febbe5a537691249068010a63de30e37309a'
SOURCE_KINDS = {'september_net_diagnostics.s': 'september_net_diagnostic_fields'}


@dataclass(frozen=True)
class DiagnosticField:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, SEPTEMBER_NET_DIAGNOSTIC_FIELD=self.selector)


def diagnostic_fields(release):
    require(release in RELEASES, 'Unknown September net diagnostic release')
    if release != SEPTEMBER:
        return ()
    result = tuple(
        DiagnosticField(ORIGINS[index], index, text.encode('ascii') + b'\0')
        for index, (_, _, text) in enumerate(DECLARATIONS)
    )
    require(sha256(b''.join(field.body for field in result)).hexdigest() == BODY_PIN and
            sha256(pack(f'<{len(result)}I', *(field.origin for field in result))).hexdigest() == ORIGIN_PIN,
            'September net diagnostics differ from independent original inventory')
    return result


def verify_fields(span, row, code=None):
    release = row.get('release')
    require(release == SEPTEMBER, 'September net diagnostics apply only to September release')
    selector = row.get('field')
    require(type(selector) is int and 0 <= selector < len(DECLARATIONS), 'Invalid September net diagnostic selector')
    model = diagnostic_fields(release)[selector]
    expected = dict(offset=0, size=len(model.body), kind='september_net_diagnostic_fields',
                    release=release, field=selector)
    require(span.get('object') == 3 and span['source'] == 'september_net_diagnostics.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'September net diagnostic text, placement, fixups or classification differs')
    delta = span['offset'] - model.origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid September net diagnostic physical-page context')
