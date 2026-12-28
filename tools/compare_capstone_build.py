"""Compare Capstone's DOS Build sources and object releases with a game's LE images.

This optional, standalone research tool accepts a project-specific list of
reference images. It neither links the donor objects nor changes coverage.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


REVISIONS = {
    'willtate/tekwar': '6fc2e2b6832dba70a2688254aa7608336182915f',
    'willtate/whaven': 'a2f1c658733d8f0e650bd7f2feed52a06cb5afa5',
}

# The files under SRC/ in both releases have identical raw bytes for this set.
SHARED = {
    'BUILD.H': 'ae358fd83f36134458b77ed288684de95346f6d443e333e73b374a10820420e6',
    'ENGINE.OBJ': '7b1036e47d164906d836e2b480f3db70bb0a8e07f0a398a660534d7ea0e2662d',
    'CACHE1D.OBJ': 'd18db6ae9e22bcde792c9edd319085517202f2ef91307214b0a1a5d5373aa7e1',
    'A.OBJ': '26d796c314a59d592bd5c12693bc5b368714a77b38a18ccdaee6ceb45edbda87',
}
TEKWAR = {
    'TEKGAME.C': 'c7320d4de9478b0b0dcb9bdc80d58f0278dd67936c30dfbf92b4c2694748e8b9',
    'TEKASM.ASM': 'e27ae239530ff9532d7dd49ae42d811d4e15ee8610edd3606a2c9448e479ba57',
    'TEKGAME.OBJ': 'e2308418be345d757792c66344f0235ab6d75b1d2c2ef9d9aa5671df5d4397c6',
    'MULTI.OBJ': 'cd743139f362a0a00616188a3dd8f5904321c8a1b167303d712b1078c532cafa',
}
WHAVEN = {
    'GAME.C': '08c1be4c1d21a72c157fb8c568c9ea59ddcd2e96dfe94684adf7e821b7ff3714',
    'WHASM.ASM': '164bdccbd460a77fae9f3f8b6050635ee77ba4e2c854534b9f9554deb0e29814',
    'WHASM.OBJ': '1b68021048897298d2236ba20b2cb597b276802eabcc6548572076c4566b9587',
    'MULTI.OBJ': '96638a2facf9428bfdf2a93dbca1d8db0ada040d709ade93d9ad5c37dfa8def3',
}


def checked(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected source or image bytes in ' + str(path))
    return data


def pragmas(text):
    matches = re.findall(r'^(#pragma aux (\w+) =\\\n(?:[^\n]+\\\n)+)', text, re.M)
    if len(matches) != 14 or len({name for _, name in matches}) != 14:
        raise ValueError('Missing or duplicate Build pragma')
    return {name: body for body, name in matches}


def sources(tekwar, whaven):
    """Check both copies before comparing the common objects once."""
    result = {}
    for root, label, extra in ((tekwar, 'tekwar', TEKWAR), (whaven, 'whaven', WHAVEN)):
        for name, digest in {**SHARED, **extra}.items():
            path = root / 'SRC' / name
            checked(path, digest)
            if name.endswith('.OBJ'):
                key = 'shared' if name in SHARED else label
                result.setdefault(key + '/' + name, path)
    a, b = (pragmas((root / 'SRC' / name).read_text(encoding='cp437'))
            for root, name in ((tekwar, 'TEKGAME.C'), (whaven, 'GAME.C')))
    if a != b:
        raise ValueError('Historical helper definitions differ')
    return result


def externals(origin, placement):
    for field in placement['bindings']:
        symbol = field['target'].get('external')
        if symbol:
            # The timer lock is private to ENGINE.OBJ.
            key = (origin if field['target'].get('local') else None, symbol)
            yield key, (field['object'], field['inferred_base'])


def select(inputs):
    """Use unambiguous callers as controls for repeated code.

    Fate has two reset routines. PowerSlave's change-sector and
    change-status routines differ only in their relocation targets.
    Require all their fields to agree with independently placed code.
    """
    anchors, selected, ambiguous = {}, [], []
    for origin, matches in inputs.items():
        for row in matches:
            segment = row['segment']
            name = segment['public_scope']['first']
            places = row['placements']
            if not places:
                raise ValueError('Missing placement for ' + name)
            if len(places) != 1:
                ambiguous.append((origin, segment, places))
                continue
            place, = places
            for symbol, target in externals(origin, place):
                if anchors.setdefault(symbol, target) != target:
                    raise ValueError(f'Contradictory {symbol} reference in {name}')
            selected.append((origin, segment, place))
    for origin, segment, places in ambiguous:
        valid = []
        for place in places:
            fields = list(externals(origin, place))
            if (len(fields) == len(place['bindings']) and len({k for k, _ in fields}) >= 2 and
                    all(anchors.get(name) == target for name, target in fields)):
                valid.append(place)
        if len(valid) != 1:
            raise ValueError('Unresolved public ' + segment['public_scope']['first'])
        selected.append((origin, segment, valid[0]))
    return selected


def review(selected):
    """Keep all named sources but count coincident MULTI placements once."""
    spans, records, donors = {}, [], {}
    for origin, segment, place in selected:
        scope = segment['public_scope']
        name, start, size = scope['first'], place['address'], segment['size']
        fields = place['bindings']
        if (segment['class'] != 'CODE' or name != scope['last'] or not name or
                not 0 <= scope['start'] < scope['end'] <= scope['segment_size'] or
                scope['end'] - scope['start'] != size or start < 0 or place['offset'] < 0):
            raise ValueError('Invalid public interval for ' + name)
        end = 0
        for field in fields:
            if not end <= field['site'] <= size - 4:
                raise ValueError('Overlapping, unordered or out-of-range field in ' + name)
            end = field['site'] + 4
        identity = (name, size, scope['unbound_sha256'], fields)
        if start in spans:
            pair = {donors[start], origin}
            if (spans[start] != identity or pair != {'tekwar/MULTI.OBJ', 'whaven/MULTI.OBJ'}
                    or name not in ('comoff_', 'convalloc32_')):
                raise ValueError('Competing public at ' + hex(start))
            donors[start] = None  # Reject even a third identical placement.
        else:
            donors[start] = origin
            spans[start] = identity
        records.append(dict(source=origin, public=name, start=scope['start'], size=size,
                            address=hex(start), unbound=scope['unbound_sha256'], fields=fields))
    end = 0
    for start in sorted(spans):
        if start < end:
            raise ValueError('Overlapping ranges at ' + hex(start))
        end = start + spans[start][1]
    records.sort(key=lambda r: (r['source'], r['start']))
    if not records:
        raise ValueError('No public matches')
    # The digest covers source identities, object offsets, ordered fixups,
    # raw addends, inferred bases and the selected LE destinations.
    packed = json.dumps(records, sort_keys=True, separators=(',', ':')).encode()
    summary = dict(ranges=len(spans), code_bytes=sum(v[1] for v in spans.values()),
                   fields=sum(len(v[3]) for v in spans.values()), bindings_sha256=sha256(packed).hexdigest())
    return summary, records


def public_names(records):
    names = {}
    for row in records:
        names.setdefault(row['source'], []).append(row['public'])
    return names


def candidates(rekit, image, objects, *, per_public):
    options = ['--each-public', '--include-locals', '--min-literal-bytes', '8'] if per_public else []
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'candidates.json'
        subprocess.run([sys.executable, '-B', rekit, 'omf-candidates', image, *objects.values(),
                        '--all-code', *options,
                        '-o', path], stdout=subprocess.DEVNULL, check=True)
        data = json.loads(path.read_bytes())
    if data['image_sha256'] != sha256(image.read_bytes()).hexdigest() or data['status'] != 'candidate_only':
        raise ValueError('Unexpected comparison input or status')
    matches = {}
    for (key, path), entry in zip(objects.items(), data['inputs'], strict=True):
        if entry['sha256'] != sha256(path.read_bytes()).hexdigest():
            raise ValueError('Unexpected object order at ' + key)
        matches[key] = entry['matches']
    return matches


def compare(rekit, image, expected, objects, publics, report):
    checked(image, expected['sha256'])
    matches = candidates(rekit, image, objects, per_public=True)
    summary, records = review(select(matches))
    if public_names(records) != publics:
        raise ValueError('Unexpected public list for ' + str(image))
    if summary != expected['expected']:
        raise ValueError(f'Unexpected public or fixup comparison for {image}: {summary}')
    if report is not None:
        report.write_text(json.dumps(dict(image_sha256=expected['sha256'], status='candidate_only',
                                          summary=summary, matches=records), indent=2) + '\n', encoding='ascii')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('binaries', type=Path, help='Root of the game reference files')
    parser.add_argument('tekwar', type=Path)
    parser.add_argument('whaven', type=Path)
    parser.add_argument('--rekit', type=Path, required=True)
    parser.add_argument('--reports', type=Path, help='Write detailed candidate reports here')
    args = parser.parse_args()
    objects = sources(args.tekwar, args.whaven)
    manifest = json.loads(args.manifest.read_bytes())
    if manifest['revisions'] != REVISIONS or not manifest['images']:
        raise ValueError('Wrong source revisions or empty image list')
    if args.reports:
        args.reports.mkdir(parents=True, exist_ok=True)
    for name, entry in manifest['images'].items():
        if not re.fullmatch(r'[a-z0-9_-]+', name):
            raise ValueError('Invalid image label')
        image = args.binaries / entry['file']
        report = args.reports / (name + '.json') if args.reports else None
        totals = compare(args.rekit, image, entry, objects, manifest['publics'], report)
        print(f"{name}: {totals['ranges']} ranges, {totals['code_bytes']} bytes, "
              f"{totals['fields']} ordered fields (comparison only)")


if __name__ == '__main__':
    main()
