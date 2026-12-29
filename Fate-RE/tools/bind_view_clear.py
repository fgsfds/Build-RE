"""Bind the contiguous viewport and page clears, including switch alignment."""
from hashlib import sha256

from bind_melee_group import bind_switch_groups
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, parsed_leaf_object,
                           parsed_record_digest)


BASE, SIZE = 0x5cd99, 1198
CONTEXT = 631
VIEW, TABLE, PAGE = 751, 753, 785
PARTS = (
    (0, VIEW, 'clearview_', None, 33),
    (VIEW, TABLE, None, 'compiler alignment', 0),
    (TABLE, PAGE, None, 'compiler-generated jump table', 8),
    (PAGE, SIZE, 'clearallviews_', None, 12),
)
LAYOUT = (
    (0, 0, 384, 'setview_'),
    (384, 0, CONTEXT, 'setaspect_'),
    (CONTEXT, 0, CONTEXT + VIEW, 'clearview_'),
    (CONTEXT + TABLE, PAGE - TABLE, CONTEXT + SIZE, 'clearallviews_'),
)
CODE = '03d49016b09e5a3287a32b21ddca5fb30d7298f765f7915c3dcf8ea58ae1a720'
RECORDS = 'fbdea92ce5e4b61636e0a9699d3fdb67c62b7fc7caafd2583a1de55611279e90'


def bind(blob, loaded=False, base=BASE):
    segments, _, names, groups, fixes = parsed_leaf_object(blob)
    code = segments[1]['data']
    if (len(code) != CONTEXT + SIZE or sha256(code).hexdigest() != CODE or
            parsed_record_digest(names, groups, fixes) != RECORDS):
        raise ValueError('Changed viewport context or ordered operands')
    # The first two functions stay together at their own location. No
    # reference from either clear may depend on their temporary address.
    result = bind_switch_groups(blob, base=base-CONTEXT, loaded=loaded,
                                tables=LAYOUT, data_targets=DATA_OFFSETS,
                                call_targets=FUNCTION_ADDRESSES)
    code, data, local, calls = result
    if (len(data), len(local), len(calls)) != (97, 9, 11):
        raise ValueError('Unexpected viewport group bindings')
    for fix in fixes:
        if fix.offset >= CONTEXT and fix.relative and (fix.target[0] != 2 or
                names[fix.target[1]] in ('setview_', 'setaspect_')):
            raise ValueError('Viewport clear branches into the unplaced context')
    if code[CONTEXT+VIEW:CONTEXT+TABLE] != bytes.fromhex('8bc0'):
        raise ValueError('Viewport switch alignment differs')

    def placed(bindings):
        return {pc-CONTEXT: target for pc, target in bindings.items() if pc >= CONTEXT}

    return code[CONTEXT:], placed(data), placed(local), placed(calls)
