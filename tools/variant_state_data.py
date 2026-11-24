"""Consumer-proved subsystem fields and explicitly release-specific ASCIIZ text."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / 'inputs' / 'variant-literals.json'
MEMBERS = dict(zip(RELEASES, ((0, 1), (0, 1, 2), tuple(range(3, 37)))))
VARIANT_PINS = dict(zip(RELEASES, (
    (2, 8, '044f616ceb5dd30b68b979348f5cf0f692bfab9462bf1f3d58f85c8b2ebdc12d',
     '0224bf02c3a518402a7dc40046fbede8825b811d7e6a3baf0ba1758f462d6695'),
    (3, 13, '446bfe4f0fb065093d83ec83abd38fe057b08f99f9631602abc78f13bc469f54',
     '1cedc9ce2231064483851e7dd865d45de5d0c6d172d1e45155fea6a5ddbcac40'),
    (34, 894, '306c1e7ec72ddcabb7ca1aad2ecb65aafe0890b5dea883c0709a66610f2b7904',
     '0c640212cbea4db38f199f634bea556adc5169e5d42703f9956be46cba8583ec'))))
SEMANTIC_SHA256 = 'e83c7befefe3e4d08e743325f24d9a4338865c46b2803920a08155088a9e8f99'
STATE_FIELDS = (
    (('_SoftwareErrorStarted', 'flag32'), ('_SoftwareErrorHandle', 'int32')),
    (('_CONTROL_GamePadPresent', 'flag32'), ('_CONTROL_MouseEnabled', 'flag32'),
     ('_CONTROL_JoystickEnabled', 'flag32'), ('_CONTROL_JoystickPort', 'observed_selector_byte')),
    (('_locked', 'flag32'),),
    (('_entry', 'flag32'), ('_locked', 'flag32')),
    (('_entry', 'flag32'), ('_locked', 'flag32')),
)
STATE_ORIGINS = (48192, 48200, 48728, 48868, 49004)
STATE_DELTA = dict(zip(RELEASES, (0, -440, 492)))
FORMATS = {'flag32': '<I', 'int32': '<i', 'observed_selector_byte': '<B'}


@dataclass(frozen=True)
class Fields:
    source: str
    origin: int
    selector: int
    selector_name: str
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, **{self.selector_name: self.selector})


def subsystem_fields(release, group):
    require(release in RELEASES and type(group) is int and 0 <= group < 5, 'Unknown subsystem field group')
    # Initializers are the stored values, not later startup flag/descriptor values.
    body = b''.join(pack(FORMATS[kind], 0) for _, kind in STATE_FIELDS[group])
    return Fields('subsystem_state.s', STATE_ORIGINS[group] + STATE_DELTA[release], group,
                  'SUBSYSTEM_STATE_GROUP', body)


@lru_cache(maxsize=3)
def default_variants(release):
    return variant_fields(release, json.loads(CATALOG.read_text(encoding='ascii')))


def variant_fields(release, catalog=None):
    require(release in RELEASES, 'Unknown variant literal release')
    if catalog is None:
        return default_variants(release)
    keys(catalog, ('format_version', 'fields'))
    require(catalog['format_version'] == 1 and isinstance(catalog['fields'], list) and len(catalog['fields']) == 37,
            'Variant literal inventory differs')
    result, semantic, labels = {}, [], set()
    for index, field in enumerate(catalog['fields']):
        keys(field, ('field', 'label', 'owner', 'text', 'role', 'family', 'releases'))
        require(type(field['field']) is int and field['field'] == index, 'Variant selector order differs')
        label, owner, text, role, family = (field[k] for k in ('label', 'owner', 'text', 'role', 'family'))
        require(isinstance(label, str) and re.fullmatch(r'[a-z][a-z0-9_]*', label) and label not in labels and
                isinstance(owner, str) and re.fullmatch(r'[A-Za-z0-9_.]+', owner) and
                isinstance(role, str) and re.fullmatch(r'[a-z][a-z0-9_]*', role) and isinstance(family, str) and family,
                'Variant literal identity/ownership differs')
        require(isinstance(text, str) and text and all(32 <= ord(c) < 127 or c in '\t\n\r' for c in text),
                'Variant literal must be complete ASCII text without embedded NUL')
        labels.add(label)
        expected_releases = tuple(r for r in RELEASES if index in MEMBERS[r])
        keys(field['releases'], expected_releases)
        body, uses = text.encode('ascii') + b'\0', []
        for variant in expected_releases:
            placement = field['releases'][variant]
            keys(placement, ('offset', 'size', 'sha256', 'consumers'))
            origin, consumers = placement['offset'], placement['consumers']
            require(type(origin) is int and 0 < origin < 65536 and
                    (len(body), sha256(body).hexdigest()) == (placement['size'], placement['sha256']),
                    'Variant literal failed original size/hash pin')
            require(isinstance(consumers, list) and consumers and all(isinstance(c, str) and
                    re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', c) for c in consumers) and consumers == sorted(set(consumers)),
                    'Invalid variant consumer inventory')
            require('DebugOut_' not in consumers or variant == 'powerslave-1996-09-24-modified',
                    'RET-only retail debug calls do not prove string storage')
            uses.append((variant, consumers))
            if variant == release:
                result[index] = Fields('variant_literals.s', origin, index, 'VARIANT_LITERAL_FIELD', body)
        semantic.append((index, label, owner, text, role, family, uses))
    require(tuple(result) == MEMBERS[release], 'Variant literal availability differs')
    count, size, text_pin, origin_pin = VARIANT_PINS[release]
    require((len(result), sum(len(f.body) for f in result.values())) == (count, size) and
            sha256(b''.join(f.body for f in result.values())).hexdigest() == text_pin and
            sha256(pack(f'<{count}I', *(f.origin for f in result.values()))).hexdigest() == origin_pin,
            'Variant text/order/placement differs from independent original inventory')
    require(sha256(json.dumps(semantic, separators=(',', ':'), ensure_ascii=True).encode('ascii')).hexdigest() ==
            SEMANTIC_SHA256, 'Variant semantic declarations differ from reviewed evidence')
    end = 0
    for field in sorted(result.values(), key=lambda f: f.origin):
        require(field.origin >= end, 'Overlapping variant literals')
        end = field.origin + len(field.body)
    return result


def verify_fields(span, row, code=None):
    if row['kind'] == 'subsystem_state_fields':
        selector, key = row.get('group'), 'group'
        model = subsystem_fields(row.get('release'), selector)
    elif row['kind'] == 'variant_literal_fields':
        selector, key = row.get('field'), 'field'
        require(type(selector) is int and selector in MEMBERS.get(row.get('release'), ()),
                'Literal is not proved for this release')
        model = variant_fields(row.get('release'))[selector]
    else:
        raise ValueError('Unknown subsystem/variant kind')
    expected = dict(offset=0, size=len(model.body), kind=row['kind'], release=row['release'], **{key: selector})
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Subsystem/variant fields, placement, fixups or full-span classification differ')
