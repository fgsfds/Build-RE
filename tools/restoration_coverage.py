"""Render the measured Deer-RE coverage chart and tables from an accepted image."""
import argparse
from html import escape
import json
from pathlib import Path

from code_attribution import report
from link_enginera import MODULES
from rdh import ROOT
from verify_control import CODE


START, END = '<!-- code-attribution:start -->', '<!-- code-attribution:end -->'
LABELS = (
    ('Compiler-generated C', 'compiler_bytes_lower_bound', '#67e5c2'),
    ('Guarded replacements', 'patch_bytes_upper_bound', '#b5b1ff'),
    ('Verified inline ASM', 'verified_inline_bytes', '#ffc37c'),
    ('Assembly source', 'assembly_source_bytes_upper_bound', '#ef9f79'),
    ('Unclassified mixed code', 'inline_containing_bytes_unattributed', '#b1c1d3'),
    ('Precompiled code', 'pinned_object_code_bytes_unattributed', '#75bdff'),
)


def counts(data):
    values = tuple(data[key] for _, key, _ in LABELS)
    if (min(values) < 0 or sum(values) != data['whole_code_bearing_bytes']
            or sum(values[:-1]) != data['standalone_code_bearing_bytes']
            or not sum(values[:-1])):
        raise ValueError('Inconsistent attribution totals')
    return values


def modules(data):
    """Count only the selected replacements within the original object extents."""
    rows = []
    for module in MODULES:
        restored = sum(size for _, address, size, _ in CODE
                       if module.base <= address < address + size <= module.base + module.size)
        if not 0 <= restored <= module.size:
            raise ValueError('Invalid replacement range in ' + module.name)
        rows.append((module.name, restored, module.size))
    if sum(r for _, r, _ in rows) != data['registered_pinned_object_bytes']:
        raise ValueError('Pinned replacement totals disagree')
    return rows


def chart(data, rows):
    """Use the same palette and dimensions as the Fate-RE progress chart."""
    values = counts(data)
    total = sum(values)
    white, muted, line = '#f4f8fc', '#b1c1d3', '#304056'
    mint, blue = LABELS[0][2], LABELS[-1][2]

    def percent(n):
        return f'{n / total:.3%}'

    summary = ' • '.join(f'{name} {count:,} bytes' for (name, _, _), count in zip(LABELS, values))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 552" width="960" height="552"',
        '     role="img" aria-labelledby="title desc">',
        '  <title id="title">Deer-RE source restoration and Build object replacements</title>',
        f'  <desc id="desc">Of {total:,} code-bearing bytes, {escape(summary)}. '
        'Build rows show the share supplied by registered replacements in each object.</desc>',
        '  <rect width="960" height="552" rx="16" fill="#101b2b"/>',
        '  <g font-family="Segoe UI, Arial, sans-serif">',
    ]

    def label(x, y, value, size=17, color=white, weight=400, end=False):
        anchor = ' text-anchor="end"' if end else ''
        svg.append(f'    <text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}"{anchor}>{escape(value)}</text>')

    def bar(x, y, width, height, color):
        svg.append(f'    <rect x="{x:.3f}" y="{y}" width="{width:.3f}" height="{height}" fill="{color}"/>')

    label(36, 45, 'Source restoration', 26, weight=700)
    label(924, 44, f'{total:,} code-bearing bytes', 18, muted, end=True)
    x = 36
    for column, index in enumerate((0, 1, 5, 2, 3, 4)):
        name, _, color = LABELS[index]
        count = values[index]
        left = 36 + 296 * (column % 3)
        if column < 3:
            label(left, 103, percent(count), 36, color, 700)
            label(left, 131, name, 18, weight=600)
            label(left, 155, f'{count:,} bytes', 16, muted)
        else:
            bar(left, 232, 10, 10, color)
            label(left + 18, 242, name, 17, muted)
            label(left, 275, f'{count:,} B', 22, color, 600)
            label(left + 122, 275, percent(count), 18)
        width = 888 * count / total
        bar(x, 178, width, 14, color)
        x += width
    label(36, 212, 'C is a lower bound. Precompiled code has no C credit.', 15, muted)
    bar(36, 304, 888, 1, line)
    label(36, 348, 'Build object replacements', 24, weight=700)
    label(924, 347, 'Local bytes / original CODE section', 17, muted, end=True)
    for i, (name, restored, size) in enumerate(rows):
        y = 391 + i * 42
        color = mint if restored == size else blue
        label(36, y, name + '.OBJ', 18, color, 700)
        bar(212, y - 12, 420, 10, line)
        bar(212, y - 12, 420 * restored / size, 10, color)
        label(805, y, f'{restored:,} / {size:,} B', 16, end=True)
        label(924, y, f'{restored / size:.3%}', 18, color, 700, end=True)
    label(36, 524, 'Replacements can include inline assembly, guarded instructions, tables and alignment.', 16, muted)
    return '\n'.join(svg + ['  </g>', '</svg>', ''])


def table(data):
    values = counts(data)
    total = sum(values)
    lines = ['| Category | Bytes | Share |', '| --- | ---: | ---: |']
    for (label, _, _), n in zip(LABELS, values):
        lines.append(f'| {label} | {n:,} | {n / total:.3%} |')
    lines.append(f'| **Total** | **{total:,}** | **100%** |')
    return '\n'.join(lines)


def overview(data, rows):
    compiler, guards, inline, assembly, mixed, pinned = counts(data)
    total = data['whole_code_bearing_bytes']
    registered = total - pinned
    excluded = data['declared_c_data_bytes_excluded']
    build = sum(size - placed for _, placed, size in rows)
    libraries = json.loads((ROOT / 'tools/data/library-layout.json').read_text())
    library = sum(s['size'] for entry in libraries.values() for s in entry['sections'])
    if build + library != pinned:
        raise ValueError('Precompiled CODE does not match the library and module manifests')
    by_name = {row['span']: row for row in data['c_spans']}
    details = []
    roles = {'CACHE1D': 'Asset cache, group files and compression',
             'ENGINE': 'Rendering, geometry, collision and video',
             'A': 'Hand-written x86 drawing routines'}
    for module, (_, local, size) in zip(MODULES, rows, strict=True):
        native = sum(by_name[name]['compiler_bytes_lower_bound']
                     for name, address, _, _ in CODE
                     if name in by_name and module.base <= address < module.base + size)
        if not 0 <= native <= local:
            raise ValueError('Native C is outside the local replacement scope')
        details.append(f'| {module.name}.OBJ | {roles[module.name]} | {local:,} / {size:,} '
                       f'({local / size:.3%}) | {native:,} ({native / size:.3%}) |')
    breakdown = '\n'.join(details)
    return f"""![Deer-RE source restoration and Build object coverage](docs/restoration-progress.svg)

<details>
<summary>CODE attribution and precompiled libraries</summary>

**C generated at least {compiler:,} instruction bytes ({compiler / total:.3%}).**
Verified inline assembly accounts for {inline:,} bytes ({inline / total:.3%}).
Standalone assembly sources cover up to {assembly:,} bytes ({assembly / total:.3%}).

{table(data)}

The conservative upper bound on all remaining assembly is **{(total - compiler) / total:.3%}**.
It includes {guards:,} bytes of guarded replacements, {mixed:,} unclassified
mixed bytes and {pinned:,} bytes of precompiled code. Of the latter,
{build:,} come from Build objects and {library:,} from libraries.
Some spans contain embedded data or alignment. The total excludes {excluded:,}
declared data bytes and separate alignment ranges.

Within the {registered:,} registered bytes alone, the assembly upper bound is
{(registered - compiler) / registered:.3%}. The chart's lower panel counts each Build
object's replaced bytes once, including replacements that still contain
assembly. See the [measurement rules](docs/EXACT-BUILD.md#assembly-attribution).

</details>

<details>
<summary>How to read the Build object percentages</summary>

Each row uses the size of that object's original CODE section. Local
replacements include guarded instructions and inline assembly. The last
column counts only bytes verified as compiler-generated C.

| Module | Purpose | Local bytes / original bytes | Verified C |
| --- | --- | ---: | ---: |
{breakdown}

The [Rides Again link script](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFIL2.LNK#L52-L55)
links the existing Build objects. Deer checks the same three objects and
substitutes verified local spans. CACHE1D still supplies initialized data
even when all its CODE has been replaced. The original Redneck Rampage
[links BUILD.LIB](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFILE.LNK#L13).

</details>"""


def block(text, body):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError('Missing, duplicated or reversed attribution markers')
    return text[:text.index(START)] + START + '\n' + body + '\n' + text[text.index(END):]


def update(data, write=False):
    rows = modules(data)
    readme = ROOT / 'README.md'
    status = ROOT / 'docs/C-RESTORATION-PROGRESS.md'
    targets = {readme: block(readme.read_text(encoding='utf-8'), overview(data, rows)),
               status: block(status.read_text(encoding='utf-8'), table(data)),
               ROOT / 'docs/restoration-progress.svg': chart(data, rows)}
    for path, expected in targets.items():
        if not path.exists() or path.read_text(encoding='utf-8') != expected:
            if not write:
                raise ValueError(f'Stale restoration coverage in {path.name}')
            path.write_text(expected, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    update(report(args.executable), write=args.write)
    print('PASS: README and status agree with the measured CODE attribution')
