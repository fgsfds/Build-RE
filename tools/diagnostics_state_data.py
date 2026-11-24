"""Complete named format/string operands and consumer-bounded runtime fields."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / 'inputs' / 'diagnostics.json'
TEXT_SHA256 = 'fe752ab864f3af0f14f415b9bc2d9a823c895db158994b1e0945493bb5f6b87b'
ORIGIN_SHA256 = dict(zip(RELEASES, (
    'cd53f56c426fe0188bfc5568137a6a91bb03a399cdfed062f5e39078bb0cdac4',
    '90254e745ab677e9183afce06469569a25225ed004d4b2fce121f8cadf72cd02',
    '0945372f1591d22457916a74575045446d26a21f18a80a1aabe3ab0f390e8966')))
STATE_ORIGINS = dict(zip(RELEASES, ((45112, 45148), (44680, 44716), (45616, 45652))))
CONSUMERS = (('Error_',) * 5 + ('SoftwareError_',) * 6 + ('Error_',) * 3 + ('_stricmp_',) +
             ('Error_',) * 5 + ('printf_',) + ('Error_',) * 20 + ('sscanf_',) * 2 + ('inline ASCIIZ append',))


@dataclass(frozen=True)
class Fields:
    source: str
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        selector = 'DIAGNOSTIC_FIELD' if self.source == 'formatted_diagnostics.s' else 'RUNTIME_STATE_GROUP'
        return dict(CODE_ORG=self.origin, **{selector: self.selector})


@lru_cache(maxsize=3)
def default_diagnostics(release):
    return diagnostics(release, json.loads(CATALOG.read_text(encoding='ascii')))


def diagnostics(release, catalog=None):
    require(release in RELEASES, 'Unknown diagnostic release')
    if catalog is None:
        return default_diagnostics(release)
    keys(catalog, ('format_version', 'fields'))
    require(catalog['format_version'] == 1 and isinstance(catalog['fields'], list) and len(catalog['fields']) == 44,
            'Diagnostic field inventory differs')
    result, labels, consumers, newline_count = [], set(), Counter(), 0
    for index, field in enumerate(catalog['fields']):
        keys(field, ('field', 'label', 'owner', 'consumer', 'text', 'releases'))
        label, text = field['label'], field['text']
        owner = 'zone.c' if index < 14 else 'wad.c' if index < 28 else 'scriplib.c'
        prefix = {'zone.c': 'zone_', 'wad.c': 'wad_', 'scriplib.c': 'script_'}[owner]
        require(type(field['field']) is int and field['field'] == index and field['owner'] == owner and
                isinstance(label, str) and re.fullmatch(r'[a-z][a-z0-9_]*', label) and label.startswith(prefix)
                and label not in labels, 'Diagnostic label/order/owner differs')
        require(isinstance(text, str) and text and all(32 <= ord(c) < 127 or c in '\t\n\r' for c in text),
                'Diagnostic field must be complete ASCII text without embedded NUL')
        require(field['consumer'] == CONSUMERS[index], 'Diagnostic consumer differs from proved use')
        labels.add(label)
        consumers[field['consumer']] += 1
        newline_count += text.count('\n')
        keys(field['releases'], RELEASES)
        placement = field['releases'][release]
        keys(placement, ('offset', 'size', 'sha256'))
        origin = placement['offset']
        body = text.encode('ascii') + b'\0'
        require(type(origin) is int and 0 < origin < 65536 and
                (len(body), sha256(body).hexdigest()) == (placement['size'], placement['sha256']),
                'Diagnostic field failed original size/hash pin')
        result.append(Fields('formatted_diagnostics.s', origin, index, body))
    require(consumers == Counter({'Error_': 33, 'SoftwareError_': 6, 'printf_': 1, 'sscanf_': 2,
                                  '_stricmp_': 1, 'inline ASCIIZ append': 1}) and newline_count == 29,
            'Diagnostic consumer/text inventory differs')
    require(sum(len(field.body) for field in result) == 1653 and
            sha256(b''.join(field.body for field in result)).hexdigest() == TEXT_SHA256 and
            sha256(pack('<44I', *(field.origin for field in result))).hexdigest() == ORIGIN_SHA256[release],
            'Diagnostic ordered text or placement differs from original inventory')
    end = 0
    for field in sorted(result, key=lambda field: field.origin):
        require(field.origin > end, 'Diagnostic fields overlap or absorb an unproved gap')
        end = field.origin + len(field.body)
    return tuple(result)


def state_fields(release, group):
    require(release in RELEASES and type(group) is int and group in (0, 1), 'Unknown runtime state group')
    # Eight memory-zone pointers, or a flag, null section pointer and save flag.
    body = pack('<8I', *([0] * 8)) if group == 0 else pack('<iIi', 0, 0, 0)
    return Fields('zone_script_state.s', STATE_ORIGINS[release][group], group, body)


def verify_fields(span, row, code=None):
    release = row.get('release')
    if row['kind'] == 'formatted_diagnostic_fields':
        selector = row.get('field')
        require(type(selector) is int and 0 <= selector < 44, 'Unknown diagnostic field')
        model = diagnostics(release)[selector]
        selector_name = 'field'
    elif row['kind'] == 'zone_script_state_fields':
        selector = row.get('group')
        model, selector_name = state_fields(release, selector), 'group'
    else:
        raise ValueError('Unknown diagnostic/state data kind')
    expected = dict(offset=0, size=len(model.body), kind=row['kind'], release=release, **{selector_name: selector})
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Diagnostic/state fields, placement, fixups or classification differ')
