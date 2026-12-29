"""Compare the viewport group with all three separate compiler objects."""
import argparse
from pathlib import Path

import bind_display_clear as pages
import bind_view_clear as group
import check_clearallviews as all_views
import check_clearview as viewport
from check_runtime_copy_interiors import mutate_code, mutate_external
from check_start_hook import image
from le_fixups import read_le_fixups
from verify_c_leaf import parsed_leaf_object, verify_leaf_relocations


def operands(parsed, start, size):
    """Normalize object-relative switch addresses and preserve every OMF field in order."""
    segments, _, names, flat, fixes = parsed
    data = segments[1]['data']
    for fix in fixes:
        if not start <= fix.offset < start + size:
            continue
        assert fix.segment == 1 and fix.width == 4 and fix.location == 9
        assert fix.frame[0] == 1 and fix.frame[1] in flat and not fix.displacement
        assert fix.offset + 4 <= start + size
        value = int.from_bytes(data[fix.offset:fix.offset+4], 'little')
        if fix.target == (0, 1):
            assert not fix.relative and start <= value < start + size
            value -= start
            name = None
        else:
            assert fix.target[0] == 2
            name = names[fix.target[1]]
        yield fix.offset - start, name, fix.relative, value


def check_inputs(build, parsed):
    combined = parsed[0][1]['data']
    for name, start, length, count in (
            ('setview', 0, 631, 57), ('viewfill', 631, 751, 36), ('pagefill', 1384, 445, 24)):
        other = parsed_leaf_object((build / (name + '.obj')).read_bytes())
        single = other[0][1]['data']
        assert len(single) == length
        original = list(operands(other, 0, length))
        assert len(original) == count and original == list(operands(parsed, start, length))
        assert [(seg, pc-start, symbol) for seg, pc, symbol in parsed[1]
                if start <= pc < start+length] == list(other[1])
        # Only the nine same-segment addresses depend on the prefix.
        local = {i for pc, target, _, _ in original if target is None for i in range(pc, pc+4)}
        assert len(local) == (36 if name == 'pagefill' else 0)
        assert all(b == combined[start+i] or i in local for i, b in enumerate(single))


def check(exe, build):
    blob = (build / 'vpclear.obj').read_bytes()
    single = (build / 'pagefill.obj').read_bytes()
    parsed = parsed_leaf_object(blob)
    check_inputs(build, parsed)
    raw = group.BASE + 0x25600
    code, data, local, calls = group.bind(blob)
    assert code == exe[raw:raw+group.SIZE]
    assert (len(data), len(local), len(calls)) == (44, 9, 7)
    verify_leaf_relocations(code, data | local, read_le_fixups(exe)['pointers'],
                            group.BASE, code_bindings=local)
    linked = image(exe)
    for delta in (0, 0x18000):
        base = group.BASE + delta
        body, relocated, table, targets = group.bind(blob, True, base)
        assert targets == calls
        assert relocated == {site: addr + 0x80000 for site, addr in data.items()}
        assert table == {site: addr + 0x10000 + delta for site, addr in local.items()}
        assert body[group.TABLE:] == pages.bind(single, True, base+group.TABLE)[0]
        for case in viewport.CASES:
            viewport.run_case(body[:group.VIEW], linked, case, base)
        for case in all_views.CASES:
            all_views.run_case(body[group.TABLE:], linked, case, base+group.PAGE)

    def reject(changed):
        try:
            group.bind(changed)
        except ValueError:
            return
        raise AssertionError('Accepted modified viewport group')

    unbound = parsed[0][1]['data']
    for site in (0, group.CONTEXT, group.CONTEXT+group.VIEW, group.CONTEXT+group.VIEW+1,
                 *(group.CONTEXT+pc for pc in local)):
        reject(mutate_code(blob, site, unbound[site] ^ 1))
    reject(mutate_external(blob, b'setactivepage_', b'setactivepagX_'))
    cases = len(viewport.CASES) + len(all_views.CASES)
    print(f'PASS: {len(code)} contiguous bytes, 117 ordered fields, {cases} cases at two bases')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    check(args.executable.read_bytes(), args.build)
