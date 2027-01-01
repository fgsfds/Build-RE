"""Generate/check the coverage overview from independent checked-in inventories."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from build_watcom100a import MODULES as WATCOM100A_MODULES
from code_attribution import assembly_bytes, default_library_counts
from compare_exe import TARGET_SHA256
from restoration_diagram import progress_table, trial_details

ROOT = Path(__file__).resolve().parents[1]
START = '<!-- restoration-coverage:start -->'
END = '<!-- restoration-coverage:end -->'
ATTR_START = '<!-- code-attribution:start -->'
ATTR_END = '<!-- code-attribution:end -->'
def text_sha_matches(data, expected):
    """Verify text content across Git's LF and CRLF checkout conversions."""
    lf = data.replace(b'\r\n', b'\n')
    return any(sha256(value).hexdigest() == expected
               for value in (data, lf, lf.replace(b'\n', b'\r\n')))


def check_standalone_revision(transfer, source, changes):
    """Join an earlier assembly replacement to its first inline reduction."""
    headers = transfer.get('source_headers', {})
    # A wrapper may stay identical when a function in an included file
    # moves from inline assembly to C. Verify that transition as well.
    if text_sha_matches(source, transfer['source_sha256']) and not (headers and changes):
        return
    if not changes:
        raise ValueError('Invalid standalone transfer evidence')
    first = changes[0]
    # A source may supply multiple units built with different switches.
    # Use the baseline for the object named by the follow-up measurement.
    baseline = transfer
    if 'objects' in transfer:
        baseline = transfer['objects'].get(first.get('object'), {})
    if (first.get('before_source_sha256') != transfer['source_sha256']
            or first.get('before_source_headers', {}) != headers
            or not headers.keys() <= first.get('source_headers', {}).keys()
            or first.get('target_sha256') != transfer['target_sha256']
            or not baseline.get('marker_object_sha256')
            or first.get('baseline_marker_sha256') != baseline['marker_object_sha256']):
        raise ValueError('Invalid standalone transfer baseline')

    # Changes in another public of the same source need not repeat this one.
    # For shared publics, reconstruct the entire old inline set at its origin.
    previous = {row['symbol']: row for row in transfer.get('transfers', [transfer])}
    for public in first.get('publics', []):
        row = previous.get(public['symbol'])
        if row is None:
            continue
        start, size = public['offset'], public['bytes']
        old = {i for a, b in row['inline_offsets'] for i in range(a, b)}
        kept = {i for a, b in public['inline_offsets'] for i in range(a, b)}
        removed = {i - start for a, b in first['transferred_ranges']
                   for i in range(max(a, start), min(b, start + size))}
        if (row.get('object', first.get('object')) != first.get('object')
                or row['raw_offset'] != public['raw_offset'] or size != row['bytes']
                or row['inline_bytes'] != public['previous_inline']
                or kept & removed or kept | removed != old):
            raise ValueError('Standalone transfer inline ranges differ')


def check_header_revision(prior, update):
    """Advance a dependency hash without counting unchanged code as progress."""
    old = prior.get('source_headers', {})
    new = update.get('source_headers', {})
    if (not old or old.keys() != new.keys() or new == old
            or old != update.get('before_source_headers')
            or update.get('object') != prior.get('object')
            or update.get('target_sha256') != TARGET_SHA256
            or update.get('before_source_sha256') != prior.get('source_sha256')
            or update.get('source_sha256') != prior.get('source_sha256')
            or update.get('baseline_marker_sha256') != prior.get('marker_object_sha256')
            or update.get('baseline_ordinary_sha256') != prior.get('ordinary_object_sha256')
            or 'transferred_ranges' in update or 'transferred' in update
            or update.get('measured_publics', 0) <= 0 or update.get('measured_bytes', 0) <= 0
            or any(update.get(k) not in ('identical', 'dependency-times')
                   for k in ('marker_comparison', 'ordinary_comparison'))):
        raise ValueError('Invalid shared header revision')


def revision_baseline(prior, inventory):
    """Bind an early symbol-only transfer to its unique measured object."""
    if 'object' in prior:
        return prior
    if prior.get('ordinary_object_sha256') and prior.get('marker_object_sha256'):
        # The timer transfer predates the object field. All its public
        # procedures must still belong to a single measured object.
        if not prior.get('publics'):
            return prior
        expected = {(p['symbol'], p['bytes']) for p in prior['publics']}
        members = [r for r in inventory['spans'] if (r['symbol'], r['bytes']) in expected]
        owners = {r['object'] for r in members}
        if (len(owners) != 1 or len(members) != len(expected) or
                {(r['symbol'], r['bytes']) for r in members} != expected):
            raise ValueError('Ambiguous transfer members')
        return dict(prior, object=owners.pop())
    matches = [row['object'] for row in inventory['spans']
               if row['symbol'] == prior.get('symbol') and row['bytes'] == prior.get('bytes')]
    if len(matches) != 1 or not prior.get('after_sha256') or not prior.get('after_marker_sha256'):
        raise ValueError('Incomplete source revision baseline')
    return dict(prior, object=matches[0], ordinary_object_sha256=prior['after_sha256'],
                marker_object_sha256=prior['after_marker_sha256'])


def check_source_revision(prior, update):
    """Keep inline counts fixed when a source also joins a conventional module."""
    if (update.get('target_sha256') != TARGET_SHA256
            or update.get('object') != prior.get('object')
            or update.get('before_source_sha256') != prior.get('source_sha256')
            or not update.get('source_sha256') or update['source_sha256'] == prior['source_sha256']
            or update.get('source_headers', {}) != prior.get('source_headers', {})
            or 'transferred_ranges' in update or 'transferred' in update
            or update.get('measured_publics', 0) <= 0 or update.get('measured_bytes', 0) <= 0):
        raise ValueError('Invalid source revision')
    for kind in ('ordinary', 'marker'):
        if (update.get(f'prior_{kind}_sha256') != prior.get(f'{kind}_object_sha256')
                or not update.get(f'{kind}_object_sha256')
                or not update.get(f'baseline_{kind}_sha256')
                or not update.get(f'{kind}_content_sha256')
                or update.get(f'{kind}_content_sha256') != update.get(f'baseline_{kind}_content_sha256')):
            raise ValueError(f'Changed {kind} content in source revision')


def check_sequence_binding(prior, update):
    """Move the board tile operand to the shared sequence base without C credit."""
    shared = 'src/fate/objseq.h'
    headers = update.get('source_headers', {})
    unchanged = ('object', 'symbol', 'raw_offset', 'bytes', 'inline_bytes', 'inline_offsets')
    if (prior.get('object') != 'boardact.obj' or update.get('target_sha256') != TARGET_SHA256
            or any(update.get(k) != prior[k] for k in unchanged)
            or update.get('before_source_sha256') != prior['source_sha256']
            or not update.get('source_sha256') or update['source_sha256'] == prior['source_sha256']
            or not headers.get(shared) or headers != {**prior['source_headers'], shared: headers[shared]}
            or 'transferred_ranges' in update or 'transferred' in update
            or update.get('site') != 213 or update.get('before') != ['_inactive_actor_tiles', 0x68080, 0]
            or update.get('after') != ['_object_sequence_definitions', 0x6807c, 4]):
        raise ValueError('Invalid board sequence binding')
    for kind, size in (('ordinary', 737), ('marker', 739)):
        record = update.get(kind, {})
        if (update.get(f'prior_{kind}_sha256') != prior[f'{kind}_object_sha256']
                or not record.get('baseline_sha256') or not record.get('updated_sha256')
                or record['updated_sha256'] != update.get(f'{kind}_object_sha256')
                or record.get('code_bytes') != size or record.get('fixups') != 54
                or not record.get('baseline_resolved')
                or record['baseline_resolved'] != record.get('updated_resolved')):
            raise ValueError(f'Changed {kind} board sequence binding')


def check_absorbed_slices(previous, owners):
    """A whole routine can retire a measured slice without losing its C bytes."""
    if previous.keys() != owners.keys():
        raise ValueError('Standalone transfer is absent from the C inventory')
    for name, row in previous.items():
        owner = owners[name]
        offset = row['raw_offset'] - owner['raw_offset']
        if offset < 0 or offset + row['bytes'] > owner['bytes']:
            raise ValueError('Retired slice outside replacement')
        old = {offset + i for a, b in row['inline_offsets'] for i in range(a, b)}
        new = {i for a, b in owner['inline_offsets'] for i in range(a, b)}
        if (new & set(range(offset, offset + row['bytes']))) - old:
            raise ValueError('Retired compiler bytes became inline')


def check_retired_transfer(source, transfer, owners):
    """Keep historical slice evidence after merging a helper into one complete public."""
    rows = transfer.get('transfers', [transfer])
    owner = owners.get(rows[0]['symbol'])
    if (not owner or not transfer.get('source_sha256')
            or owner.get('retired_sources', {}).get(source) != transfer['source_sha256']
            or any(owners.get(row['symbol']) is not owner for row in rows)
            or owner.get('compiler_slice') != [0, owner['bytes']]
            or owner.get('compiler_public_bytes') != owner['bytes']):
        raise ValueError('Retired source lacks a complete measured replacement')


def public_sites(ranges, size):
    result = set()
    end = 0
    for a, b in ranges:
        if not end <= a < b <= size:
            raise ValueError('Consolidated inline range outside public or overlapping')
        result.update(range(a, b))
        end = b
    return result


def check_standalone_inline(transfer, rows):
    """Track every change, including the two slices of the original MCGA loop."""
    total = gain = removed = restored = 0
    for row in rows:
        size = row['bytes']
        standalone = public_sites(row.get('previous_standalone_ranges', ()), size)
        before = public_sites(row.get('previous_inline_ranges', ()), size)
        after = public_sites(row['inline_offsets'], size)
        moved = public_sites(row.get('standalone_to_inline_ranges', ()), size)
        recovered = public_sites(row.get('transferred_ranges', ()), size)
        original = set()
        if 'compiler_to_original_inline_ranges' in row:
            from graph_text_modes import original_font_sites
            original = original_font_sites(transfer, row, after)
            if restored or original & (standalone | before):
                raise ValueError('Original font sites counted more than once')
            restored = len(original)
        if (standalone & before or not moved <= standalone or not recovered <= before
                or after != (before - recovered) | moved | original or len(after) != row['inline_bytes']):
            raise ValueError('Changed standalone and inline byte ownership')
        total += len(standalone)
        removed += len(recovered)
        gain += len(standalone - moved) + len(recovered) - len(original)
    if (total != transfer['previous_standalone_bytes'] or gain != transfer['net_compiler_bytes']
            or restored != transfer.get('compiler_to_original_inline_bytes', 0)
            or transfer.get('previous_inline_transferred', 0) != removed):
        raise ValueError('Incorrect standalone transfer totals')


def check_consolidated_fragments(prior, owner):
    """Verify a packed marker report against the original, disjoint CODE sites."""
    old = owner['consolidates']
    rows = prior.get('publics', [])
    names = [item['symbol'] for item in rows]
    if (not rows or names != old['fragments'] or len(set(names)) != len(names)
            or prior.get('target_sha256') != TARGET_SHA256
            or prior.get('source_sha256') != old['source_sha256']
            or prior.get('object') != old['object']
            or owner.get('compiler_slice') != [0, owner['bytes']]
            or owner.get('compiler_public_bytes') != owner['bytes']):
        raise ValueError('Incomplete consolidation of measured fragments')
    packed, last = 0, 0
    for item in rows:
        if item['offset'] != packed or item['raw_offset'] < last or item['bytes'] <= 0:
            raise ValueError('Overlapping or displaced measured fragments')
        packed += item['bytes']
        last = item['raw_offset'] + item['bytes']
    # This consolidation is for already recovered instructions. A mixed
    # history needs an explicit mapping of the old inline ranges.
    if (packed != prior['bytes'] or prior['inline_bytes'] or prior.get('inline_offsets')
            or any(item['inline_offsets'] or item['inline_bytes'] for item in rows)):
        raise ValueError('Expected fully recovered compiler fragments')
    check_absorbed_slices({item['symbol']: item for item in rows}, dict.fromkeys(names, owner))


def check_moved_render_public(symbol, public, revisions, replacements, spans):
    """Follow a complete public that left a still-active rendering source."""
    # Find the split that removed the helper. Older and later retained sets
    # belong to different objects and cannot vouch for its new placement.
    steps = [new for old, new in zip(revisions, revisions[1:])
             if symbol in old['retained'] and symbol not in new['retained']]
    if len(steps) != 1:
        raise ValueError('Missing or ambiguous rendering split')
    change, = steps
    rows = [row for _, record in replacements
            if record.get('retained_sources', {}).get(public['source']) == change
            for row in record.get('transfers', ())
            if row.get('previous_symbol') == symbol and row.get('previous_object') == change['object']]
    if len(rows) != 1:
        raise ValueError('Expected one moved rendering public')
    row, = rows
    size = row['bytes']
    if (not public.get('public_sha256') or row.get('public_sha256') != public['public_sha256']
            or row.get('compiler_public') != row['symbol'] or row.get('compiler_slice') != [0, size]
            or row.get('compiler_public_bytes') != size or row.get('compiler_bytes') != size
            or public['inline_ranges'] or row.get('previous_inline_ranges') or row.get('inline_bytes')
            or (row['symbol'], row['raw_offset'], size) not in spans):
        raise ValueError('Moved rendering public changed')


def check_retired_render_source(public, rows, replacements, spans):
    """Trace every use of a retired renderer helper to an existing or larger C owner."""
    source = public['source']
    measured = [row for _, transfer in replacements for row in transfer.get('transfers', [transfer])]
    owners = [row for row in measured if row.get('retired_sources', {}).get(source) == public['source_sha256']]
    if not owners or not rows:
        raise ValueError('Missing retired rendering evidence')
    # A shared fragment can join a complete routine before or after the
    # source retires. Require a named, measured owner in either case.
    earlier = {}
    for owner in owners:
        for symbol, target in owner.get('prior_render_owners', {}).items():
            if symbol in earlier or not any(item['symbol'] == symbol for item in rows):
                raise ValueError('Invalid prior rendering slice')
            earlier[symbol] = [row for row in measured if row['symbol'] == target]
    for item in rows:
        start = int(item['raw_offset'], 16)
        name, size = item['symbol'], item['bytes']
        if name not in earlier and (name, start, size) in spans:
            continue
        matches = [row for row in earlier.get(name, owners) if row['raw_offset'] <= start
                   and start + size <= row['raw_offset'] + row['bytes']
                   and (row['symbol'], row['raw_offset'], row['bytes']) in spans]
        if len(matches) != 1:
            raise ValueError('Unaccounted retired rendering slice')
        check_absorbed_slices({name: dict(raw_offset=start, bytes=size, inline_offsets=[])},
                              {name: matches[0]})


def check_consolidated_placements(prior, owner):
    """Project a measured helper's compiler-only slices into a complete routine."""
    old = owner['consolidates']
    size = owner['bytes']
    if (not old['compiler_placements'] or owner.get('compiler_slice') != [0, size]
            or owner.get('compiler_public_bytes') != size
            or prior.get('symbol') != old['symbol'] or prior.get('bytes') != old['bytes']
            or not prior.get('ordinary_object_sha256')
            or prior['ordinary_object_sha256'] != old['ordinary_object_sha256']
            or prior['source_sha256'] != old['source_sha256']
            or prior['before_source_sha256'] != owner['retired_sources'][old['source']]):
        raise ValueError('Invalid retired helper measurement')
    excluded = public_sites(prior['inline_offsets'], old['bytes'])
    changed = (public_sites(owner['previous_standalone_ranges'], size)
               | public_sites(owner['previous_inline_ranges'], size)
               | public_sites(owner['inline_offsets'], size))
    end = 0
    for target, start, length in old['compiler_placements']:
        if (not end <= target < target + length <= size or not 0 <= start < start + length <= old['bytes']
                or excluded.intersection(range(start, start + length))
                or changed.intersection(range(target, target + length))):
            raise ValueError('Invalid retired compiler placement')
        end = target + length


def check_consolidated_public(changes, row):
    """Keep a retired one-public C unit's measurement chain attached to its new owner."""
    prior = next((item for item in reversed(changes) if item.get('kind') != 'header_revision'), {})
    old = row['consolidates']
    if 'compiler_placements' in old:
        return check_consolidated_placements(prior, row)
    if 'fragments' in old:
        return check_consolidated_fragments(prior, row)
    expected = (old['symbol'], row['raw_offset'], row['bytes'])
    publics = prior.get('publics', [])
    if (prior.get('target_sha256') != TARGET_SHA256
            or prior.get('source_sha256') != old['source_sha256']
            or prior.get('object') != old['object']
            or prior.get('bytes') != row['bytes'] or len(publics) != 1
            or (publics[0]['symbol'], publics[0]['raw_offset'], publics[0]['bytes']) != expected
            or publics[0]['offset'] != 0):
        raise ValueError('Consolidated C public differs from its recorded measurement')

    # Account for the exact sites moving in both directions. A return to
    # the original hardware macros requires full public evidence in the
    # historical engine. Equal totals could conceal unrelated changes.
    def sites(ranges):
        return public_sites(ranges, row['bytes'])

    before = sites(prior.get('inline_offsets', ()))
    current = sites(row.get('inline_offsets', ()))
    gained = sites(row.get('transferred_ranges', ()))
    restored = sites(row.get('restored_inline_ranges', ()))
    if restored:
        from build_inline_evidence import column_inline_sites
        proven = column_inline_sites(row.get('historical_function'), row['raw_offset'], row['bytes'])
        if current != proven:
            raise ValueError('Consolidated helpers differ from historical engine')
    if (len(before) != prior['inline_bytes'] or len(current) != row['inline_bytes']
            or before != sites(publics[0].get('inline_offsets', ()))
            or len(before) != publics[0].get('inline_bytes', 0)
            or before - current != gained or current - before != restored):
        raise ValueError('Consolidated inline sites differ from prior measurement')


def revised_inputs(source, transfer, revision):
    """Advance source pins only for an unchanged set of measured ordinary and marker objects."""
    inputs = {source: transfer['source_sha256'], **transfer.get('source_headers', {})}
    updated = revision.get('inputs', {})
    objects = transfer.get('objects', {})
    added = revision.get('added_headers', [])
    if added:
        # A shared layout can replace a private struct. Account for every
        # new include, including nested engine headers, using the build's
        # actual DOS name resolution. Never retire an earlier dependency.
        from restoration_build import dependencies, staged_sources
        found = dependencies(ROOT / source, staged_sources([]))
        if (added != sorted(updated.keys() - inputs.keys())
                or any(not path.endswith('.h') for path in added)
                or found.keys() != updated.keys()
                or any(not text_sha_matches((ROOT / path).read_bytes(), pin)
                       for path, pin in updated.items())):
            raise ValueError('Invalid standalone input revision headers')
    if (revision.get('target_sha256') != TARGET_SHA256
            or revision.get('before_inputs') != inputs or inputs.keys() | set(added) != updated.keys()
            or updated == inputs or not objects or revision.get('objects') != sorted(objects)
            or revision.get('measured_publics', 0) <= 0 or revision.get('measured_bytes', 0) <= 0):
        raise ValueError('Invalid standalone input revision')
    for kind in ('ordinary', 'marker'):
        baseline = revision.get('baseline_' + kind + '_content_sha256')
        if (not baseline or len(baseline) != 64 or baseline != revision.get(kind + '_content_sha256')):
            raise ValueError('Changed object content in standalone input revision')
    return dict(transfer, source_sha256=updated[source],
                source_headers={k: v for k, v in updated.items() if k != source})


def retained_source_pin(prior, update):
    """Verify retained public ranges after moving a subset to a complete module."""
    previous = prior['source_sha256']
    if update is None:
        return previous
    names = update.get('retained', [])
    if (not names or len(names) != len(set(names)) or previous != update.get('before_source_sha256')
            or not update.get('source_sha256') or previous == update['source_sha256']
            or not update.get('object') or update['object'] != prior.get('object')):
        raise ValueError('Invalid retained source revision')
    for kind in ('ordinary', 'marker'):
        result = update[kind]
        if (not result.get('baseline_sha256') or not result.get('object_sha256')
                or result.get('prior_object_sha256') != prior[kind + '_object_sha256']
                or not result.get('content_sha256')
                or result['content_sha256'] != result.get('baseline_content_sha256')
                or result.get('code_bytes', 0) < len(names) or result.get('fixups', 0) <= 0):
            raise ValueError('Retained public content or fixups changed')
    return update['source_sha256']


def check_retained_inline(prior, retained, update, placements, *, pin='object'):
    """Verify instruction transfers after a split or merge, using the original pin type."""
    obj = prior['object']
    if (update['target_sha256'] != TARGET_SHA256 or update['object'] != obj
            or update['before_source_sha256'] != prior['source_sha256']
            or not update['source_sha256'] or update['source_sha256'] == prior['source_sha256']):
        raise ValueError('Retained inline source or object differs')
    for field in (f'ordinary_{pin}_sha256', f'marker_{pin}_sha256'):
        if update['before_' + field] != prior[field] or not update[field]:
            raise ValueError('Retained inline object baseline differs')
    seen = set()
    recovered = 0
    for row in update['publics']:
        symbol = row['symbol']
        size = row['bytes']
        if (symbol in seen or symbol not in retained
                or (obj, symbol, row['raw_offset'], size) not in placements):
            raise ValueError('Retained inline public differs')
        seen.add(symbol)
        old = public_sites(row['previous_inline_offsets'], size)
        new = public_sites(row['inline_offsets'], size)
        moved = public_sites(row['transferred_ranges'], size)
        if not moved or not new < old or moved != old - new:
            raise ValueError('Retained inline ranges differ')
        recovered += len(moved)
    if not recovered or recovered != update['recovered_bytes']:
        raise ValueError('Retained inline total differs')


def retained_source_chain(prior, revisions, updates=(), placements=()):
    """Walk splits and inline edits in source order, including members split again."""
    previous = None
    changes = iter(updates)
    update = next(changes, None)
    measured = {}
    revisions = tuple(revisions)
    for index, revision in enumerate(revisions):
        moved = revision.get('moved_publics', ())
        if moved:
            names = {row['previous_symbol'] for row in moved}
            if (not previous or len(names) != len(moved)
                    or names != set(previous['retained']) - set(revision['retained'])):
                raise ValueError('Split does not account for each moved public')
            # A marker edit may precede several splits. Recreate names still present
            # at that point, only at their verified destination addresses and sizes.
            old = {(part['object'], row['previous_symbol'], hex(row['raw_offset']), row['bytes'])
                   for part in revisions[index:] for row in part.get('moved_publics', ())}
            while update and prior['source_sha256'] != revision['before_source_sha256']:
                check_retained_inline(prior, previous['retained'], update, set(placements) | old)
                measured.update((row['symbol'], row['inline_offsets']) for row in update['publics'])
                prior = update
                update = next(changes, None)
            for row in moved:
                name = row['previous_symbol']
                if name in measured and measured[name] != row['previous_inline_offsets']:
                    raise ValueError('Moved public differs from its last inline measurement')
        digest = retained_source_pin(prior, revision)
        if previous:
            if not set(revision['retained']) < set(previous['retained']):
                raise ValueError('Retained public set must shrink')
            for kind in ('ordinary', 'marker'):
                if revision[kind]['baseline_sha256'] != prior[kind + '_object_sha256']:
                    raise ValueError('Retained object baseline differs')
        prior = dict(source_sha256=digest, object=revision['object'],
                     ordinary_object_sha256=revision['ordinary']['object_sha256'],
                     marker_object_sha256=revision['marker']['object_sha256'])
        previous = revision
    while update:
        if not previous:
            raise ValueError('Missing retained object for inline transfer')
        check_retained_inline(prior, previous['retained'], update, placements)
        prior = update
        update = next(changes, None)
    return prior['source_sha256']


def check_measured_input(obj, item, prior):
    """Follow older measurements that cover only a subset of a C object."""
    # Historical records include timestamps. Keep those pins separate from
    # the objects rebuilt for this comparison, then match each recorded span.
    if (prior.get('object', obj) != obj
            or any(item.get('prior_' + kind + '_sha256') != prior[kind + '_object_sha256']
                   for kind in ('ordinary', 'marker'))):
        raise ValueError('Merged input differs from historical object')
    for public in prior.get('publics', [prior]):
        rows = [row for row in item['publics'] if row['previous_symbol'] == public['symbol']]
        if (len(rows) != 1 or rows[0]['bytes'] != public['bytes']
                or rows[0]['raw_offset'] != public.get('raw_offset', rows[0]['raw_offset'])
                or rows[0]['previous_inline_offsets'] != public['inline_offsets']):
            raise ValueError('Merged input differs from measured public')


def check_merged_output(obj, item, rows, updates):
    """Follow later C changes from the measured output, not the pre-merge inputs."""
    prior = dict(item, object=obj)
    ranges = {row['symbol']: row['inline_offsets'] for row in rows}
    placements = {(obj, row['symbol'], hex(row['raw_offset']), row['bytes']) for row in rows}
    for update in updates:
        check_retained_inline(prior, ranges, update, placements, pin='content')
        if update['ordinary_content_sha256'] != prior['ordinary_content_sha256']:
            raise ValueError('Merged ordinary content changed')
        for row in update['publics']:
            if row['previous_inline_offsets'] != ranges[row['symbol']]:
                raise ValueError('Merged inline baseline differs')
            ranges[row['symbol']] = row['inline_offsets']
        prior = update
    if not text_sha_matches((ROOT / item['source']).read_bytes(), prior['source_sha256']):
        raise ValueError('Invalid merged C source')


def check_consumed_output(unit, output, rows, following):
    """Join an intermediate member to its next use, including every inline site."""
    pins = ('source', 'source_sha256', 'ordinary_content_sha256', 'marker_content_sha256')
    old = sorted((r['symbol'], r['raw_offset'], r['bytes'], r['inline_offsets']) for r in rows)
    new = sorted((r['previous_symbol'], r['raw_offset'], r['bytes'], r['previous_inline_offsets'])
                 for r in following['publics'])
    if not old or old != new or any(output[key] != following[key] for key in pins):
        raise ValueError(f'Changed intermediate member {unit}')


def merged_ranges(rows):
    """Only verified reuses of a slice can appear outside a contiguous member."""
    from verify_c_leaf import LEAVES, LEAF_CODE_SLICES
    members = {r['symbol']: r for r in rows if 'reuse_of' not in r}
    for row in rows:
        if 'reuse_of' not in row:
            continue
        parent = members.get(row['reuse_of'])
        entry = LEAF_CODE_SLICES.get(row['symbol'])
        if (not parent or not entry or entry[0] != parent['symbol'] or entry[3] != parent['bytes']
                or entry[2] - entry[1] != row['bytes']
                or LEAVES[row['symbol']] != (row['raw_offset'], row['bytes'])
                or parent['inline_offsets'] or row['inline_offsets'] or row['recovered_bytes']):
            raise ValueError('Invalid reused compiler slice')
    return sorted((r['raw_offset'], r['raw_offset'] + r['bytes']) for r in rows if 'reuse_of' not in r)


def check_merged_unit(transfer, history, inventory, inline_updates=None, successors=None):
    """Track each executable span through a merge or a split into whole members."""
    outputs = transfer.get('outputs')
    if outputs is None:
        outputs = {transfer['unit']: transfer}
    paths = {item['source'] for item in outputs.values()}
    if (transfer.get('target_sha256') != TARGET_SHA256 or len(transfer['inputs']) < 2
            or not paths or len(paths) != len(outputs)
            or any(not text_sha_matches((ROOT / path).read_bytes(), pin)
                   for path, pin in transfer.get('source_headers', {}).items())):
        raise ValueError('Invalid merged C source')

    spans = [(row['object'], row['symbol'], int(row['raw_offset'], 16), row['bytes'])
             for row in inventory['spans'] if row['object'] in outputs]
    measured = []
    output_rows = {obj: [] for obj in outputs}
    sources = set()
    split_inputs = transfer.get('retained_sources', {})
    total = before = after = 0
    for obj, item in transfer['inputs'].items():
        source = item['source']
        rows = item['publics']
        if (not rows or source in sources or
                (source not in paths and source not in split_inputs and (ROOT / source).exists())):
            raise ValueError('Ambiguous merged C input')
        sources.add(source)
        changes = history.get(source, ())
        if source in split_inputs:
            # A partial input still has a live source and its own revision chain.
            # Join that chain at the exact objects used for this merge.
            split = split_inputs[source]
            if (split['object'] != obj or source in paths or
                    item['source_sha256'] != split['before_source_sha256'] or
                    any(item[k + '_object_sha256'] != split[k]['baseline_sha256']
                        for k in ('ordinary', 'marker'))):
                raise ValueError('Merged input differs from retained split')
        elif changes:
            # Source-only revisions keep all measurements from the prior records.
            last = changes[-1]
            if last.get('source_sha256') != item['source_sha256']:
                raise ValueError('Merged source differs from its revision')
            if 'unit' in last:
                if (last['unit'] != obj or last.get('measured_publics') != len(rows)
                        or last.get('measured_bytes') != sum(row['bytes'] for row in rows)
                        or any(item[key] != last[key] for key in ('ordinary_content_sha256', 'marker_content_sha256'))):
                    raise ValueError('Merged object differs from its revision')
            elif 'ordinary_object_sha256' in last and 'marker_object_sha256' in last:
                check_measured_input(obj, item, last)
            elif (last.get('object') != obj or len(rows) != 1 or rows[0]['bytes'] != last['bytes']
                  or int(last['raw_offset'], 16) != rows[0]['raw_offset']
                  or last['after_sha256'] != item['ordinary_object_sha256']
                  or last['after_marker_sha256'] != item['marker_object_sha256']):
                raise ValueError('Merged object differs from its single-public measurement')
            recorded = {}
            for change in changes:
                if 'symbol' in change:
                    recorded[change['symbol']] = change['inline_offsets']
                recorded.update((entry['symbol'], entry['inline_offsets']) for entry in change.get('publics', ()))
            if any(not any(row['previous_symbol'] == name and row['previous_inline_offsets'] == ranges
                           for row in rows) for name, ranges in recorded.items()):
                raise ValueError('Merged public differs from previous inline measurement')
        for row in rows:
            start, size = row['raw_offset'], row['bytes']
            unit = row.get('unit', transfer.get('unit'))
            if size <= 0 or unit not in outputs:
                raise ValueError('Unknown or empty merged CODE span')
            old = public_sites(row['previous_inline_offsets'], size)
            new = public_sites(row['inline_offsets'], size)
            if not new <= old or len(old - new) != row['recovered_bytes']:
                raise ValueError('Changed merged inline ranges')
            before += len(old)
            after += len(new)
            total += size
            measured.append((unit, row['symbol'], start, size))
            output_rows[unit].append(row)
    for unit, item in outputs.items():
        updates = inline_updates.pop(item['source'], ()) if inline_updates else ()
        if successors and unit in successors:
            if updates or any(row[0] == unit for row in spans):
                raise ValueError('Intermediate member still has live outputs')
            following = successors.pop(unit)
            check_consumed_output(unit, item, output_rows[unit], following)
            spans.extend((unit, r['previous_symbol'], r['raw_offset'], r['bytes'])
                         for r in following['publics'])
        else:
            check_merged_output(unit, item, output_rows[unit], updates)
        ranges = merged_ranges(output_rows[unit])
        if not ranges or any(end != following for (_, end), (following, _) in zip(ranges, ranges[1:])):
            raise ValueError('Merged CODE is not contiguous')
    if (sorted(spans) != sorted(measured) or total != transfer['bytes']
            or before != transfer['previous_inline'] or after != transfer['inline_bytes']
            or before - after != transfer['recovered_bytes']):
        raise ValueError('Merged C measurement differs from inventory or totals')
    return sources - split_inputs.keys()


def finish_retained_input(obj, item, prior, revisions, updates):
    """Check the last public set of a split object before it is fully merged."""
    rows = item['publics']
    names = {r['previous_symbol'] for r in rows}
    if (not revisions or len(names) != len(rows) or set(revisions[-1]['retained']) != names
            or revisions[-1]['object'] != obj or prior.get('object', obj) != obj):
        raise ValueError('Final split public set differs')
    placements = {(obj, r['previous_symbol'], hex(r['raw_offset']), r['bytes']) for r in rows}
    pin = retained_source_chain(dict(prior, object=obj), revisions, updates, placements)
    last = revisions[-1]
    expected = {k: last[k]['object_sha256'] for k in ('ordinary', 'marker')}
    if updates and updates[-1]['source_sha256'] == pin:
        expected = {k: updates[-1][k + '_object_sha256'] for k in expected}
    if (pin != item['source_sha256']
            or any(item[k + '_object_sha256'] != digest for k, digest in expected.items())):
        raise ValueError('Final split source or objects differ')
    measured = {r['symbol']: r['inline_offsets'] for edit in updates for r in edit['publics']}
    if any(r['previous_inline_offsets'] != measured[r['previous_symbol']]
           for r in rows if r['previous_symbol'] in measured):
        raise ValueError('Final split inline ranges differ')


def read_attribution_audit():
    audit = json.loads((ROOT / 'tools/data/watcom-attribution-audit.json').read_text(encoding='utf-8'))
    inventory = json.loads((ROOT / 'tools/data/matching-routines.json').read_bytes())
    spans = {(row['symbol'], int(row['raw_offset'], 16), row['bytes'])
             for row in inventory['spans']}
    replacements = []
    header_heads = {}
    previous, owners, consolidated, retained = {}, {}, {}, {}
    for entry in audit.get('standalone_transfers', []):
        evidence = (ROOT / entry['evidence']).read_bytes()
        if not text_sha_matches(evidence, entry['sha256']):
            raise ValueError('Standalone transfer evidence digest differs')
        transfer = json.loads(evidence)
        for change in entry.get('input_revisions', []):
            revision = (ROOT / change['evidence']).read_bytes()
            if not text_sha_matches(revision, change['sha256']):
                raise ValueError('Standalone input revision digest differs')
            transfer = revised_inputs(entry['source'], transfer, json.loads(revision))
        if transfer['target_sha256'] != TARGET_SHA256:
            raise ValueError('Invalid standalone transfer evidence')
        if transfer.get('source_headers'):
            if entry['source'] in header_heads:
                raise ValueError('Ambiguous standalone input history')
            header_heads[entry['source']] = transfer['source_headers']
        for source, revision in transfer.get('retained_sources', {}).items():
            retained.setdefault(source, []).append(revision)
        replacements.append((entry['source'], transfer))
        rows = transfer.get('transfers', [transfer])
        if not rows:
            raise ValueError('Empty standalone transfer evidence')
        if any('standalone_to_inline_ranges' in row or 'previous_standalone_ranges' in row for row in rows):
            check_standalone_inline(transfer, rows)
        for row in rows:
            if (row['compiler_bytes'] + row['inline_bytes'] != row['bytes']
                    or sum(b-a for a, b in row['inline_offsets']) != row['inline_bytes']):
                raise ValueError('Invalid standalone transfer evidence')
            if (row['symbol'], row['raw_offset'], row['bytes']) not in spans:
                if row['symbol'] in previous or row.get('absorbs'):
                    raise ValueError('Ambiguous retired slice')
                previous[row['symbol']] = row
            if 'consolidates' in row:
                source = row['consolidates']['source']
                if source in consolidated or row['symbol'] in previous or (ROOT / source).exists():
                    raise ValueError('Ambiguous consolidated C public')
                consolidated[source] = row
            for name in row.get('absorbs', []):
                if name in owners:
                    raise ValueError('Duplicate replacement for retired slice')
                owners[name] = row
    check_absorbed_slices(previous, owners)
    source_heads = {}
    source_transfers = {}
    revisions = {'header_revision': check_header_revision, 'source_revision': check_source_revision,
                 'sequence_binding': check_sequence_binding}
    for entry in audit.get('additional_transfers', []):
        evidence = (ROOT / entry['evidence']).read_bytes()
        if not text_sha_matches(evidence, entry['sha256']):
            raise ValueError('Additional transfer evidence digest differs')
        transfer = json.loads(evidence)
        if transfer.get('kind') in revisions:
            source = entry['source']
            if not source_transfers.get(source):
                raise ValueError('Missing baseline for measured revision')
            prior = source_transfers[source][-1]
            if transfer['kind'] == 'source_revision':
                prior = revision_baseline(prior, inventory)
            revisions[transfer['kind']](prior, transfer)
            source_transfers[source].append(transfer)
            source_heads[source] = transfer['source_sha256']
            header_heads[source] = transfer.get('source_headers', {})
            continue
        ranges = transfer.get('transferred_ranges', [transfer.get('transferred')])
        if (not ranges or any(not 0 <= a < b <= transfer['bytes'] for a, b in ranges)
                or any(b > c for (_, b), (c, _) in zip(ranges, ranges[1:]))
                or transfer['previous_inline'] - sum(b-a for a, b in ranges) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']
                or transfer.get('before_source_headers', {}) != header_heads.get(entry['source'], {})
                or (entry['source'] in source_heads and transfer['before_source_sha256']
                    != source_heads[entry['source']])):
            raise ValueError('Invalid additional transfer evidence')
        source_transfers.setdefault(entry['source'], []).append(transfer)
        source_heads[entry['source']] = transfer['source_sha256']
        header_heads[entry['source']] = transfer.get('source_headers', {})
    inline_updates = {}
    for entry in audit.get('retained_inline_transfers', []):
        evidence = (ROOT / entry['evidence']).read_bytes()
        if not text_sha_matches(evidence, entry['sha256']):
            raise ValueError('Retained inline evidence digest differs')
        inline_updates.setdefault(entry['source'], []).append(json.loads(evidence))
    merged, finished = set(), {}
    transfers, successors = [], {}
    mode_source = 'src/runtime/set_video_mode.c'
    mode_input = None
    for entry in audit.get('merged_units', []):
        evidence = (ROOT / entry['evidence']).read_bytes()
        if not text_sha_matches(evidence, entry['sha256']):
            raise ValueError('Merged unit evidence digest differs')
        transfer = json.loads(evidence)
        transfers.append(transfer)
        for obj, item in transfer['inputs'].items():
            if item.get('previous_output'):
                if obj in successors:
                    raise ValueError('Duplicate intermediate input')
                successors[obj] = item
    for transfer in transfers:
        history = source_transfers.copy()
        for obj, item in transfer['inputs'].items():
            if obj in successors and item is successors[obj]:
                raise ValueError('Missing earlier merge for intermediate input')
            source = item['source']
            if source in retained and source not in transfer.get('retained_sources', {}):
                # A final merge must consume every remaining public. Check the
                # split and inline history before validating its new placements.
                if source == mode_source and 'text_shift_transfer_sha256' in audit:
                    # The mode map predates the generic transfer ledger.
                    shift = json.loads((ROOT / 'tools/data/watcom-text-shift-transfer.json').read_bytes())
                    history[source] = [dict(shift['shared_mode_map'], object='vidmode.obj')]
                    mode_input = item
                if not history.get(source):
                    raise ValueError('Missing final split history')
                revisions = retained.pop(source)
                revisions.sort(key=lambda rev: len(rev['retained']), reverse=True)
                finish_retained_input(obj, item, history.pop(source)[-1],
                                      revisions, inline_updates.pop(source, ()))
                finished[source] = revisions
        inputs = check_merged_unit(transfer, history, inventory, inline_updates, successors)
        for source, revision in transfer.get('retained_sources', {}).items():
            part = transfer['inputs'].get(revision['object'])
            if part and part['source'] == source:
                revision = dict(revision, moved_publics=part['publics'])
            retained.setdefault(source, []).append(revision)
        if inputs & (merged | consolidated.keys() | retained.keys()):
            raise ValueError('Conflicting merged source history')
        merged.update(inputs)
    # A standalone replacement can split an object again after a merge.
    # Each split must strictly shrink the set of retained entries. Restore
    # that order across ledgers before checking the full hash chain.
    for history in retained.values():
        history.sort(key=lambda revision: len(revision['retained']), reverse=True)
    placements = {(row['object'], row['symbol'], row['raw_offset'], row['bytes'])
                  for row in inventory['spans']}
    for source, transfer in replacements:
        # Only the end of the checked chain must match the live inputs.
        if any(not text_sha_matches((ROOT / path).read_bytes(), pin)
               for path, pin in header_heads.get(source, {}).items()):
            raise ValueError('Invalid standalone transfer evidence')
        if (ROOT / source).is_file():
            check_standalone_revision(transfer, (ROOT / source).read_bytes(), source_transfers.get(source))
        else:
            # The evidence file and each retired range were checked above.
            # Publics with later revisions still require their full chain below.
            check_retired_transfer(source, transfer, owners)
    if consolidated.keys() - source_heads.keys():
        raise ValueError('Missing history for consolidated C public')
    retained_publics = {}
    for source in source_heads:
        prior = source_transfers[source][-1]
        revisions = retained.pop(source, [])
        if revisions:
            update = revisions[0]
            # Older transfer records identify an entry by symbol only.
            # Bind it to its unique current object before accepting the revision.
            if 'object' not in prior:
                matches = {row['object'] for row in inventory['spans']
                           if row['symbol'] == prior['symbol']}
                if matches != {update['object']}:
                    raise ValueError('Retained public object differs')
                prior = dict(prior, object=update['object'])
        digest = retained_source_chain(prior, revisions, inline_updates.pop(source, ()), placements)
        if revisions:
            retained_publics[source] = (revisions, digest)
        if source in consolidated:
            check_consolidated_public(source_transfers[source], consolidated[source])
        elif source not in merged and not text_sha_matches((ROOT / source).read_bytes(), digest):
            raise ValueError('Additional transfer source digest differs')
        for header, pin in header_heads[source].items():
            if not text_sha_matches((ROOT / header).read_bytes(), pin):
                raise ValueError(f'Additional transfer header digest differs for {header}')
    if 'dac_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-dac-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['dac_transfer_sha256']):
            raise ValueError('DAC transfer evidence digest differs')
        transfer = json.loads(evidence)
        start, end = transfer['transferred']
        if (not 0 <= start < end <= transfer['bytes']
                or transfer['previous_inline'] - (end - start) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']):
            raise ValueError('Invalid DAC transfer evidence')
    if 'text_attribute_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-text-attribute-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['text_attribute_transfer_sha256']):
            raise ValueError('Text attribute evidence digest differs')
        transfer = json.loads(evidence)
        previous = json.loads((ROOT / 'tools/data/watcom-dac-transfer.json').read_bytes())
        start, end = transfer['transferred']
        if (not 0 <= start < end <= transfer['bytes']
                or transfer['previous_inline'] - (end - start) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']
                or transfer['before_source_sha256'] != previous['source_sha256']
                or ('text_service_transfer_sha256' not in audit
                    and not text_sha_matches((ROOT / 'src/runtime/set_video_mode.c').read_bytes(), transfer['source_sha256']))):
            raise ValueError('Invalid text attribute transfer evidence')
    if 'text_service_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-text-service-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['text_service_transfer_sha256']):
            raise ValueError('Text service evidence digest differs')
        transfer = json.loads(evidence)
        previous = json.loads((ROOT / 'tools/data/watcom-text-attribute-transfer.json').read_bytes())
        start, end = transfer['transferred']
        if (not 0 <= start < end <= transfer['bytes']
                or transfer['previous_inline'] - (end - start) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']
                or transfer['before_source_sha256'] != previous['source_sha256']
                or ('text_or_transfer_sha256' not in audit
                    and not text_sha_matches((ROOT / 'src/runtime/set_video_mode.c').read_bytes(), transfer['source_sha256']))):
            raise ValueError('Invalid text service transfer evidence')
    if 'text_or_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-text-or-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['text_or_transfer_sha256']):
            raise ValueError('Text attribute OR evidence digest differs')
        transfer = json.loads(evidence)
        previous = json.loads((ROOT / 'tools/data/watcom-text-service-transfer.json').read_bytes())
        start, end = transfer['transferred']
        if (not 0 <= start < end <= transfer['bytes']
                or transfer['previous_inline'] - (end - start) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']
                or transfer['before_source_sha256'] != previous['source_sha256']
                or ('text_start_transfer_sha256' not in audit
                    and not text_sha_matches((ROOT / 'src/runtime/set_video_mode.c').read_bytes(), transfer['source_sha256']))):
            raise ValueError('Invalid text attribute OR transfer evidence')
    if 'text_start_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-text-start-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['text_start_transfer_sha256']):
            raise ValueError('Text initialization evidence digest differs')
        transfer = json.loads(evidence)
        previous = json.loads((ROOT / 'tools/data/watcom-text-or-transfer.json').read_bytes())
        start, end = transfer['transferred']
        old_ranges = previous['inline_offsets']
        expected = []
        for lo, hi in old_ranges:
            if hi <= start or lo >= end:
                expected.append([lo, hi])
            else:
                if lo < start:
                    expected.append([lo, start])
                if end < hi:
                    expected.append([end, hi])
        if (transfer['symbol'] != previous['symbol'] or transfer['bytes'] != previous['bytes']
                or not any(lo <= start < end <= hi for lo, hi in old_ranges)
                or transfer['previous_inline'] != previous['inline_bytes']
                or transfer['inline_bytes'] != transfer['previous_inline'] - (end - start)
                or transfer['inline_offsets'] != expected
                or transfer['before_source_sha256'] != previous['source_sha256']
                or ('text_shift_transfer_sha256' not in audit
                    and not text_sha_matches((ROOT / 'src/runtime/set_video_mode.c').read_bytes(), transfer['source_sha256']))):
            raise ValueError('Invalid text initialization transfer evidence')
    if 'text_shift_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-text-shift-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['text_shift_transfer_sha256']):
            raise ValueError('Text shift evidence digest differs')
        transfer = json.loads(evidence)
        previous = json.loads((ROOT / 'tools/data/watcom-text-start-transfer.json').read_bytes())
        shared = transfer['shared_mode_map']
        mode_header = 'src/runtime/gfxmode.h'
        if mode_input is not None:
            # finish_retained_input already proved the exact mode source and
            # object chain. The table now belongs to the same translation unit.
            if ((ROOT / mode_header).exists() or
                    mode_input['retired_headers'] != {mode_header: shared['header_sha256']}):
                raise ValueError('Invalid retired video mode header')
        else:
            mode_pin = retained_source_chain(dict(shared, object='vidmode.obj'),
                                             retained.pop(mode_source, []),
                                             inline_updates.pop(mode_source, ()), placements)
            if (not text_sha_matches((ROOT / mode_source).read_bytes(), mode_pin)
                    or not text_sha_matches((ROOT / mode_header).read_bytes(), shared['header_sha256'])):
                raise ValueError('Invalid video mode source or header')
        start, end = transfer['transferred']
        expected = []
        for lo, hi in previous['inline_offsets']:
            if hi <= start or lo >= end:
                expected.append([lo, hi])
            else:
                if lo < start:
                    expected.append([lo, start])
                if end < hi:
                    expected.append([end, hi])
        if (transfer['symbol'] != previous['symbol'] or transfer['bytes'] != previous['bytes']
                or not any(lo <= start < end <= hi for lo, hi in previous['inline_offsets'])
                or transfer['previous_inline'] != previous['inline_bytes']
                or transfer['inline_bytes'] != transfer['previous_inline'] - (end - start)
                or transfer['inline_offsets'] != expected
                or transfer['before_source_sha256'] != previous['source_sha256']
                or shared['before_source_sha256'] != transfer['source_sha256']):
            raise ValueError('Invalid text shift transfer evidence')
    if retained or inline_updates or successors:
        raise ValueError('Missing history for retained sources')
    if 'render_native_evidence_sha256' in audit:
        evidence = (ROOT / 'tools/data/render-native-attribution.json').read_bytes()
        if not text_sha_matches(evidence, audit['render_native_evidence_sha256']):
            raise ValueError('Rendering evidence digest differs')
        transfer = json.loads(evidence)
        if transfer['target_sha256'] != TARGET_SHA256:
            raise ValueError('Rendering evidence target differs')
        for symbol, public in transfer['publics'].items():
            if public['source'] in finished:
                revisions = finished[public['source']]
                if not any(public['source_sha256'] == rev['before_source_sha256'] for rev in revisions):
                    raise ValueError('Missing rendering baseline in final split')
                if symbol not in revisions[-1]['retained']:
                    check_moved_render_public(symbol, public, revisions, replacements, spans)
                continue
            if not (ROOT / public['source']).is_file():
                rows = [row for row in transfer['spans'] if row['public'] == symbol]
                check_retired_render_source(public, rows, replacements, spans)
                continue
            # Source files are stored with LF endings in Git.
            source = (ROOT / public['source']).read_bytes().replace(b'\r\n', b'\n')
            revisions, current_pin = retained_publics.get(public['source'], ((), None))
            if any(public['source_sha256'] == rev['before_source_sha256'] for rev in revisions):
                if not text_sha_matches(source, current_pin):
                    raise ValueError('Retained rendering public differs')
                if symbol not in revisions[-1]['retained']:
                    check_moved_render_public(symbol, public, revisions, replacements, spans)
                continue
            if sha256(source).hexdigest() != public['source_sha256']:
                changes = source_transfers.get(public['source'], [])
                if not changes or changes[0]['before_source_sha256'] != public['source_sha256']:
                    raise ValueError('Rendering source evidence differs')
                ranges = [tuple(pair) for pair in public['inline_ranges']]
                for change in changes:
                    if change['symbol'] != symbol:
                        raise ValueError('Rendering transfer symbol differs')
                    for lo, hi in change.get('transferred_ranges', [change.get('transferred')]):
                        if not any(a <= lo < hi <= b for a, b in ranges):
                            raise ValueError('Rendering transfer exceeds original inline ranges')
                        ranges = [(x, y) for a, b in ranges
                                  for x, y in ((a, min(b, lo)), (max(a, hi), b)) if x < y]
        for row in transfer['spans']:
            lo, hi = row['start'], row['end']
            if (hi - lo != row['bytes'] or any(a < hi and lo < b
                    for a, b in transfer['publics'][row['public']]['inline_ranges'])):
                raise ValueError('Rendering transfer overlaps inline assembly')
    if 'presentation_extent_evidence_sha256' in audit:
        evidence = (ROOT / 'tools/data/presentation-extent-attribution.json').read_bytes()
        if not text_sha_matches(evidence, audit['presentation_extent_evidence_sha256']):
            raise ValueError('Presentation extent evidence digest differs')
        transfer = json.loads(evidence)
        source = (ROOT / transfer['source']).read_bytes()
        if (transfer['target_sha256'] != TARGET_SHA256 or transfer['inline_bytes'] != 0
                or not text_sha_matches(source, transfer['source_sha256'])
                or sum(row['bytes'] for row in transfer['spans']) != 9):
            raise ValueError('Presentation extent evidence differs')
    if 'reviewed_transfer_sha256' in audit:
        evidence = (ROOT / 'tools/data/watcom-format-transfer.json').read_bytes()
        if not text_sha_matches(evidence, audit['reviewed_transfer_sha256']):
            raise ValueError('Reviewed attribution transfer digest differs')
        transfer = json.loads(evidence)
        start, end = transfer['transferred']
        if (not 0 <= start < end <= transfer['bytes']
                or transfer['previous_inline'] - (end - start) != transfer['inline_bytes']
                or sum(b - a for a, b in transfer['inline_offsets']) != transfer['inline_bytes']):
            raise ValueError('Invalid reviewed attribution transfer')
    fields = ('compiler_instructions', 'compiler_tables_and_alignment', 'inline_assembly',
              'standalone_assembly', 'unattributed')
    if (audit['target_sha256'] != TARGET_SHA256 or audit['code_bytes'] != 414639
            or sum(audit[field] for field in fields) != audit['code_bytes']
            or type(audit['watcom100a_inline_delta']) is not int
            or not -audit['inline_assembly'] <= audit['watcom100a_inline_delta'] <= audit['compiler_instructions']
            or any(audit[field] < 0 for field in fields)):
        raise ValueError('Invalid compiler attribution audit')
    return audit


# Failed or unresolved marker measurements remain unattributed.
AUDIT = read_attribution_audit()
INLINE_BYTES = AUDIT['inline_assembly']
UNATTRIBUTED_BYTES = AUDIT['unattributed']
COMPILER_TABLE_BYTES = AUDIT['compiler_tables_and_alignment']


def restored_c_bytes(total, counts, unknown):
    """Count instructions emitted from C after separating every other CODE provider."""
    result = total - counts['precompiled'] - counts['combined'] - COMPILER_TABLE_BYTES - unknown
    if result < 0 or unknown < 0:
        raise ValueError('Invalid CODE attribution')
    return result


def attribution_text(c_bytes, asm_bytes, inline=INLINE_BYTES, unknown=UNATTRIBUTED_BYTES,
                     libraries=None):
    total = c_bytes + asm_bytes
    if total != 414639:
        raise ValueError('Invalid CODE attribution')
    if libraries is None:
        libraries, _ = default_library_counts(ROOT / 'tools/data')
    counts = assembly_bytes(asm_bytes, inline, sum(n for _, n in libraries))
    compiler = restored_c_bytes(total, counts, unknown)
    rows = (
        ('Compiler-generated instructions', compiler),
        ('Compiler tables and alignment', COMPILER_TABLE_BYTES),
        ('Inline assembly in C objects', inline),
        ('Standalone assembly, tables and alignment', counts['standalone']),
        ('Precompiled libraries', counts['precompiled']),
        ('Unattributed code', unknown),
    )
    result = [ATTR_START,
        '| CODE attribution (bundled Watcom 10.5) | Bytes | Percent |',
        '| --- | ---: | ---: |',
        *(f'| {name} | {n:,} | {100*n/total:.3f}% |' for name, n in rows),
        f'| **Total CODE** | **{total:,}** | **100.000%** |',
        '',
        f'**Remaining assembly is {counts["combined"]:,} bytes ({100*counts["combined"]/total:.3f}% of CODE).**',
        'This combines standalone and inline assembly from source. Precompiled libraries count separately.',
        '',
        *(['Unresolved marker measurements may include assembly. The known assembly total',
           'excludes those bytes. If all unattributed bytes are assembly, the upper bound is',
           f'{100*(counts["combined"] + unknown)/total:.3f}% of CODE.'] if unknown else
          ['The audit accounts for every CODE byte, including tables and alignment.']),
        'The audit is recorded in `tools/data/watcom-attribution-audit.json`.']
    if libraries:
        result.extend(('', 'The default build uses the following precompiled CODE. Only selected',
                       'ranges count here. Other matches still built from source retain their attribution.',
                       '', '| Dependency | Bytes | Percent of CODE |', '| --- | ---: | ---: |'))
        result.extend(f'| {name} | {size:,} | {100*size/total:.3f}% |' for name, size in libraries)
    return '\n'.join((*result, ATTR_END))


def initialized_bytes(data):
    """Separate the two source providers for stored DATA from CODE attribution."""
    c_data = asm_data = 0
    for span in data['spans']:
        if ('object' in span) == ('binary' in span):
            raise ValueError('Expected one source for each initialized DATA span')
        if type(span['bytes']) is not int or span['bytes'] <= 0:
            raise ValueError('Invalid initialized DATA span size')
        if 'object' in span:
            c_data += span['bytes']
        else:
            asm_data += span['bytes']
    if c_data + asm_data != data['initialized_data_bytes']:
        raise ValueError('Initialized DATA coverage total differs')
    return c_data, asm_data


def historical_assembly(standalone, inline):
    """The mixed build uses assembled source and swaps complete compiler units."""
    return assembly_bytes(standalone, inline + AUDIT['watcom100a_inline_delta'], 0)


def runtime95_assembly(standalone, inline):
    """WCC386 emits the strcat branches, the short strstr path and both buffer stores."""
    return assembly_bytes(standalone - 8, inline - 22 - 3 - 3, 0)


def readme_attribution_text(asm_bytes, libraries, font_bytes, matched, initialized):
    c_data, asm_data = initialized
    total = AUDIT['code_bytes']
    reused = sum(n for _, n in libraries)
    counts = assembly_bytes(asm_bytes, INLINE_BYTES, reused)
    compiler = restored_c_bytes(total, counts, UNATTRIBUTED_BYTES)
    standalone, known = counts['standalone'], counts['combined']
    historical = historical_assembly(asm_bytes, INLINE_BYTES)
    runtime = runtime95_assembly(asm_bytes, INLINE_BYTES)
    runtime_c = restored_c_bytes(total, runtime, UNATTRIBUTED_BYTES)
    delta = historical["inline"] - INLINE_BYTES
    direction = 'more' if delta >= 0 else 'fewer'
    functions = sum(len(module.regions) for module in WATCOM100A_MODULES)
    if not reused <= matched <= total:
        raise ValueError('Invalid complete library match size')
    members = ', '.join(f'{label} ({size:,})' for label, size in libraries if size)
    return '\n'.join((ATTR_START,
        '',
        progress_table(dict(AUDIT, compiler_instructions=compiler, standalone_assembly=asm_bytes,
                            inline_assembly=INLINE_BYTES, compiler_tables_and_alignment=COMPILER_TABLE_BYTES,
                            unattributed=UNATTRIBUTED_BYTES), libraries),
        '',
        '<details>',
        '<summary>Compiler profiles, assembly and precompiled libraries</summary>',
        '',
        '**Default (10.5)** uses the Watcom compiler included in this repository.',
        f'Of {total:,} CODE bytes, {standalone:,} standalone assembly bytes',
        f'({100*standalone/total:.3f}%, including tables and alignment) and {INLINE_BYTES:,} inline bytes',
        f'({100*INLINE_BYTES/total:.3f}%) make up the remaining assembly.',
        f'Together they account for **{100*known/total:.3f}%** ({known:,} bytes).',
        '',
        f'**ASM to keep** covers {AUDIT["preserved_assembly"]:,} bytes of [historical assembly](docs/RECONSTRUCTION.md#when-to-keep-assembly)',
        'and [required inline helpers](docs/RECONSTRUCTION.md#network-and-video-boundaries), including their tables and alignment.',
        f'**ASM to reconstruct** covers the remaining {known - AUDIT["preserved_assembly"]:,} bytes.',
        f'The 9.5b runtime builds {known - runtime["combined"]:,} of those bytes from C.',
        'The rest are [zero fill between CODE contributions](docs/HISTORICAL-LINKING.md#zero-fill-between-code-contributions).',
        'WMAKE / WLINK measures the share compiled and linked in subsystem trials.',
        'It overlaps the source rows.',
        '',
        f'**Restored C** counts {compiler:,} instruction bytes ({100*compiler/total:.3f}%).',
        'It excludes precompiled libraries, inline and standalone assembly, tables and alignment.',
        f'Compiler tables and alignment account for {COMPILER_TABLE_BYTES:,} more bytes.',
        (f'Unattributed code accounts for {UNATTRIBUTED_BYTES:,} bytes ({100*UNATTRIBUTED_BYTES/total:.3f}%).'
         if UNATTRIBUTED_BYTES else 'All CODE bytes are now accounted for.'),
        '',
        f'Precompiled libraries supply **{reused:,} CODE bytes** ({100*reused/total:.3f}%).',
        *([f'The selected members come from {members}.'] if reused else []),
        f'The [complete library members](docs/BINARY-DEPENDENCIES.md#complete-library-matches) match {matched:,} CODE bytes.',
        (f'Our source supplies the other {matched-reused:,} bytes of those members.' if reused else
         'All three profiles build every matched byte from source.'),
        'The [optional comparison](docs/EXACT-BUILD.md#watcom-105-without-precompiled-code) selects library CODE only in place of standalone assembly.',
        '',
        f'**Initialized DATA** is tracked separately. [C objects and assembly](docs/RECONSTRUCTION.md)',
        f'supply {c_data:,} and {asm_data:,} bytes respectively. GRAPH.LIB supplies',
        f'{font_bytes:,} bytes of font data outside CODE. The DOS/4G stub is also a separate binary input.',
        '',
        '**[Mixed (10.5 + 10.0a)](docs/EXACT-BUILD.md#optional-watcom-100a-modules)**',
        f'recompiles {functions} functions in {len(WATCOM100A_MODULES)} complete units with Watcom 10.0a.',
        'The other C units still use 10.5. Both builds match the same demo byte for byte.',
        '',
        f'It uses **{historical["combined"]:,} assembly bytes ({100*historical["combined"]/total:.3f}%)**,',
        f'including {historical["standalone"]:,} standalone ({100*historical["standalone"]/total:.3f}%)',
        f'and {historical["inline"]:,} inline ({100*historical["inline"]/total:.3f}%).',
        'Precompiled libraries supply 0 CODE bytes (0%).',
        *([f'Assembly replaces {reused:,} library bytes from the default build.'] if reused else []),
        f'The 10.0a units use {abs(delta):,} {direction} inline assembly bytes.',
        '',
        '**[Runtime (10.5 + 9.5b)](docs/EXACT-BUILD.md#optional-watcom-95b-runtime)**',
        'uses 9.5b for `strcat`, `strstr`, `write` and window scrolling. Other C units use 10.5.',
        f'It produces {runtime_c:,} C instruction bytes ({100*runtime_c/total:.3f}%) and',
        f'**{runtime["combined"]:,} assembly bytes ({100*runtime["combined"]/total:.3f}%)**,',
        f'including {runtime["standalone"]:,} standalone ({100*runtime["standalone"]/total:.3f}%)',
        f'and {runtime["inline"]:,} inline ({100*runtime["inline"]/total:.3f}%).',
        f'Only {runtime["combined"] - AUDIT["preserved_assembly"]:,} bytes of linker padding remain open in this profile.',
        'Precompiled libraries supply 0 CODE bytes (0%).',
        '',
        '</details>',
        '',
        trial_details(total),
        ATTR_END))


def update_attribution(text, generated):
    if text.count(ATTR_START) != 1 or text.count(ATTR_END) != 1:
        raise ValueError('Expected one attribution block')
    start, end = text.index(ATTR_START), text.index(ATTR_END)
    if end < start:
        raise ValueError('Invalid attribution block')
    return text[:start] + generated + text[end + len(ATTR_END):]


def coverage_text(directory=ROOT / 'tools/data', *, libraries=None):
    def read(name):
        report = json.loads((directory / (name + '.json')).read_text(encoding='utf-8'))
        if report['target_sha256'] != TARGET_SHA256:
            raise ValueError('Coverage target differs: '+name)
        return report

    c, asm = read('matching-routines'), read('matching-assembly')
    total = c['unique_code_bytes'] + asm['unique_code_bytes']
    if total != 414639:
        raise ValueError('CODE coverage total differs')
    data, fonts = read('matching-initialized'), read('matching-graphics-font-dependency')
    c_data, asm_data = initialized_bytes(data)
    if libraries is None:
        libraries, _ = default_library_counts(directory)
    counts = assembly_bytes(asm['unique_code_bytes'], INLINE_BYTES, sum(n for _, n in libraries))
    compiler = restored_c_bytes(total, counts, UNATTRIBUTED_BYTES)
    return '\n'.join((
        START,
        f'- **Restored C** accounts for {compiler:,} instruction bytes ({100*compiler/total:.3f}% of CODE).',
        '  It excludes precompiled libraries, assembly, tables and alignment.',
        f'- The [Watcom object inventory](../tools/data/matching-routines.json) covers {c["routines"]:,} routines',
        f'  and tables totaling {c["unique_code_bytes"]:,} bytes ({100*c["unique_code_bytes"]/total:.2f}% of CODE).',
        f'  These mixed C/inline-assembly objects include {INLINE_BYTES:,} inline bytes',
        f'  and {COMPILER_TABLE_BYTES:,} bytes of compiler tables and alignment.',
        '- [Assembly CODE inventory](../tools/data/matching-assembly.json) lists the assembled source.',
        f'  The default build uses {counts["standalone"]:,} bytes ({100*counts["standalone"]/total:.3f}% of CODE)',
        '  from standalone assembly, including its tables and alignment.',
        f'- [Precompiled libraries](BINARY-DEPENDENCIES.md#complete-library-matches) supply',
        f'  {counts["precompiled"]:,} bytes ({100*counts["precompiled"]/total:.3f}% of CODE) in the default build.',
        '- [Source DATA inventory](../tools/data/matching-initialized.json) covers',
        f'  {data["initialized_data_bytes"]:,} stored bytes. C objects supply {c_data:,} bytes',
        f'  and assembled blocks supply {asm_data:,} bytes.',
        '- [Watcom font dependency](../tools/data/matching-graphics-font-dependency.json) supplies',
        f'  {fonts["dependency_data_bytes"]:,} stored bytes from the pinned `GRAPH.LIB`.',
        END))


def update_document(text, generated):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError('Expected one generated coverage block')
    start, end = text.index(START), text.index(END)
    if end < start:
        raise ValueError('Invalid coverage block')
    return text[:start] + generated + text[end + len(END):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    inventory = ROOT / 'tools/data'
    c = json.loads((inventory / 'matching-routines.json').read_text(encoding='utf-8'))
    asm = json.loads((inventory / 'matching-assembly.json').read_text(encoding='utf-8'))
    libraries, matched = default_library_counts(inventory)
    attribution = attribution_text(c['unique_code_bytes'], asm['unique_code_bytes'], libraries=libraries)
    fonts = json.loads((inventory / 'matching-graphics-font-dependency.json').read_bytes())
    initialized = initialized_bytes(json.loads((inventory / 'matching-initialized.json').read_bytes()))
    readme = readme_attribution_text(asm['unique_code_bytes'], libraries, fonts['dependency_data_bytes'],
                                     matched, initialized)
    for path in (ROOT / 'docs/RECONSTRUCTION.md', ROOT / 'README.md',
                 ROOT / 'docs/C-RESTORATION-PROGRESS.md'):
        text = path.read_text(encoding='utf-8')
        if path.name == 'RECONSTRUCTION.md':
            result = update_document(text, coverage_text(libraries=libraries))
        else:
            result = update_attribution(text, readme if path.name == 'README.md' else attribution)
        if args.write:
            path.write_text(result, encoding='utf-8', newline='\n')
        elif result != text:
            parser.exit(1, f'{path.name} is stale; run python tools/restoration_coverage.py --write\n')
    print('PASS: coverage overview matches inventories')


if __name__ == '__main__':
    main()
