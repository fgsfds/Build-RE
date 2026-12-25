"""Render the measured Deer-RE coverage chart and tables from an accepted image."""
import argparse
from html import escape
import json
from pathlib import Path, PureWindowsPath

from code_attribution import report
import engine110
from link_enginera import MODULES, module_coverage
from rdh import OBJECTS, ROOT, TARGET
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
        restored = (module.size if module.name in data.get("compiled_modules", {})
                    else sum(module_coverage(module, CODE)))
        rows.append((module.name, restored, module.size))
    if sum(r for _, r, _ in rows) != data['registered_pinned_object_bytes']:
        raise ValueError('Pinned replacement totals disagree')
    return rows


def conventional_counts(trial=None):
    """Recount the measured trial against the pinned CODE ranges and original LE page order."""
    directory = ROOT / "tools/data"
    if trial is None:
        trial = json.loads((directory / "wlink-trial.json").read_bytes())
    order = json.loads((directory / "relocation-order.json").read_bytes())
    pages = [o.base + 4096 * p for o in OBJECTS for p in range(o.pages)]
    sites = {base + off for base, offsets in zip(pages, order, strict=True) for off in offsets}
    owners = (OBJECTS[0], OBJECTS[3])
    sites = {p for p in sites if any(o.base <= p < o.base + o.size for o in owners)}
    if trial["target"] != TARGET or len(sites) != trial["available_sites"]:
        raise ValueError("WLINK trial reference or site count changed")
    expected = {"RASTER" if m.assembly_source else m.name: (m.base, m.size) for m in MODULES}
    audio = json.loads((directory / "library-layout.json").read_bytes())["audio"]
    for row in audio["sections"]:
        expected[PureWindowsPath(row["member"]).stem.upper()] = (int(row["address"], 16), row["size"])
    made = linked = covered = units = last = 0
    rows = sorted(trial["modules"].items(), key=lambda item: int(item[1]["start"], 16))
    for name, row in rows:
        start, size = int(row["start"], 16), row["bytes"]
        end = start + size
        if (expected.get(name) != (start, size) or start < last or size <= 0 or
                not any(o.base <= start < end <= o.base + o.size for o in owners)):
            raise ValueError(f"Invalid or overlapping WLINK range for {name}")
        fields = [p for p in sites if start - 3 <= p < end]
        if len(fields) != row["sites"] or any(p < start or p + 4 > end for p in fields):
            raise ValueError(f"WLINK trial site mismatch in {name}")
        if row["wmake"] is not (name != "RASTER"):
            raise ValueError(f"Incorrect WMAKE source for {name}")
        if row["wmake"]:
            made += size
            units += 1
        linked += size
        covered += len(fields)
        last = end
    return made, units, linked, len(rows), covered, len(sites)


def chart(data, trial):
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
        '  <title id="title">Deer-RE source restoration, WMAKE and WLINK coverage</title>',
        f'  <desc id="desc">Of {total:,} code-bearing bytes, {escape(summary)}. '
        'The lower bars show WMAKE and WLINK coverage and distinct LE sites.</desc>',
        '  <rect width="960" height="552" rx="16" fill="#101b2b"/>',
        '  <g font-family="Segoe UI, Arial, sans-serif">',
    ]

    def label(x, y, value, size=17, color=white, weight=400, end=False):
        anchor = ' text-anchor="end"' if end else ''
        svg.append(f'    <text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}"{anchor}>{escape(value)}</text>')

    def bar(x, y, width, height, color):
        svg.append(f'    <rect x="{x:.3f}" y="{y}" width="{width:.3f}" height="{height}" fill="{color}"/>')

    label(36, 45, 'Source restoration' + (' · Watcom 11.0' if data.get('compiled_modules') else ''),
          26, weight=700)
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
    made, compiled, linked, placed, covered, sites = trial
    if not (0 <= made <= linked <= total and 0 <= compiled <= placed and 0 <= covered <= sites and sites):
        raise ValueError("Inconsistent conventional build coverage")
    label(36, 348, 'Conventional build trials', 24, weight=700)
    label(924, 347, 'Share of Deer CODE', 17, muted, end=True)
    for y, name, caption, n, denominator, color in (
        (390, 'WMAKE', f'{compiled} units', made, total, blue),
        (432, 'WLINK', f'{placed} units', linked, total, mint),
        (474, 'LE sites', 'covered', covered, sites, '#b5b1ff'),
    ):
        label(36, y, name, 18, color, 700)
        label(150, y, caption, 17, muted)
        bar(239, y - 12, 412, 10, line)
        bar(239, y - 12, 412 * n / denominator, 10, color)
        value = f'{n:,} / {denominator:,}' if name == 'LE sites' else f'{n:,} B'
        label(805, y, value, 16, end=True)
        label(924, y, f'{n / denominator:.3%}', 18, color, 700, end=True)
    label(36, 524, 'WLINK includes the NASM rasterizer. The full executable still uses the Python linker.', 16, muted)
    return '\n'.join(svg + ['  </g>', '</svg>', ''])


def table(data):
    values = counts(data)
    total = sum(values)
    lines = ['| Category | Bytes | Share |', '| --- | ---: | ---: |']
    for (label, _, _), n in zip(LABELS, values):
        lines.append(f'| {label} | {n:,} | {n / total:.3%} |')
    lines.append(f'| **Total** | **{total:,}** | **100%** |')
    return '\n'.join(lines)


def overview(data, rows, bundled, trial):
    made, compiled, linked, _, covered, sites = trial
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
        if module.name in data["compiled_modules"]:
            native = data["compiled_modules"][module.name]["compiler"]
        if not 0 <= native <= local:
            raise ValueError('Native C is outside the local replacement scope')
        details.append(f'| {module.name}.OBJ | {roles[module.name]} | {local:,} / {size:,} '
                       f'({local / size:.3%}) | {native:,} ({native / size:.3%}) |')
    breakdown = '\n'.join(details)
    return f"""The [Watcom 11.0 source build](docs/BUILD110.md) compiles all of
[ENGINE.C](src/build/engine.c) and [CACHE1D.C](src/build/cache1d.c).
The [rasterizer](src/enginera/raster.asm) builds from assembly with C
replacements. All three original Build objects serve as verification inputs.

![Deer-RE source restoration, WMAKE and WLINK coverage](docs/restoration-progress.svg)

<details>
<summary>How the WMAKE and WLINK trials were counted</summary>

WMAKE built **{made:,} bytes ({made / total:.3%})** in {compiled} source units.
WLINK placed **{linked:,} bytes ({linked / total:.3%})** in an isolated DOS/4G image.
The extra {linked - made:,} bytes are the rasterizer, assembled separately by NASM.

The linker map and the emitted code and relocations were checked for the
engine, cache, rasterizer and 24 Apogee audio modules. Together their ranges
contain **{covered:,} of {sites:,} unique LE sites ({covered / sites:.3%})** in
Deer's two code-bearing objects. Cross-page records count once per site.
The test caller, runtime and other precompiled dependencies receive no credit.

The trial measures native linking independently of the complete executable,
which still uses the Python linker. The audio modules are part of the local
trial only. CI checks the [measured ranges](tools/data/wlink-trial.json)
against Deer's module sizes and original relocation order.

</details>

<details>
<summary>CODE attribution and precompiled libraries</summary>

**C generated at least {compiler:,} instruction bytes ({compiler / total:.3%}).**
Verified inline assembly accounts for {inline:,} bytes ({inline / total:.3%}).
Assembly sources cover up to {assembly:,} bytes ({assembly / total:.3%}).

{table(data)}

The conservative upper bound on all remaining assembly is **{(total - compiler) / total:.3%}**.
This includes {guards:,} bytes of guarded replacements and {library:,}
bytes from precompiled libraries whose source language is unclassified.
Some spans contain embedded data or alignment. The total excludes {excluded:,}
declared data bytes and separate alignment ranges.

Within the {registered:,} local bytes alone, the assembly upper bound is
{(registered - compiler) / registered:.3%}. The separate WLINK trial does not change these counts.
See the [measurement rules](docs/EXACT-BUILD.md#assembly-attribution).

</details>

<details>
<summary>How to read the Build object percentages</summary>

Each row uses the size of that object's original CODE section. Local
sources include hand-written assembly, guarded instructions and inline assembly. The last
column counts only bytes verified as compiler-generated C.

| Module | Purpose | Local bytes / original bytes | Verified C |
| --- | --- | ---: | ---: |
{breakdown}

The [Rides Again link script](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFIL2.LNK#L52-L55)
links the existing Build objects. Deer assembles the entire
[rasterizer](src/enginera/raster.asm) and checks it against A.OBJ.
The existing C replacements take priority, leaving
{data["module_assembly_bytes_upper_bound"]:,} bytes of rasterizer assembly and padding.
The full engine and cache objects supply their own initialized data.
The original Redneck Rampage
[links BUILD.LIB](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFILE.LNK#L13).

</details>

<details>
<summary>Bundled compiler and CI coverage</summary>

The [bundled build](docs/EXACT-BUILD.md) needs only this checkout.
With Watcom 10.5 it uses partial C replacements for ENGINE and CACHE1D.
Its assembly upper bound is **{bundled["whole_assembly_percent_upper_bound"]:.3f}%**.
Both builds reproduce the same executable.

{table(bundled)}

</details>"""


def block(text, body):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError('Missing, duplicated or reversed attribution markers')
    return text[:text.index(START)] + START + '\n' + body + '\n' + text[text.index(END):]


def update(bundled, write=False):
    # Both builds produce the same image. The measured source ledger pins
    # which compiler supplied each original Build interval for this chart.
    counts(bundled)
    data = engine110.coverage(bundled, engine110.read_ledger())
    rows = modules(data)
    trial = conventional_counts()
    readme = ROOT / 'README.md'
    status = ROOT / 'docs/C-RESTORATION-PROGRESS.md'
    targets = {readme: block(readme.read_text(encoding='utf-8'), overview(data, rows, bundled, trial)),
               status: block(status.read_text(encoding='utf-8'),
                             "### Complete Build sources with Watcom 11.0\n\n" + table(data)
                             + "\n\n### Bundled compiler and CI\n\n" + table(bundled)),
               ROOT / 'docs/restoration-progress.svg': chart(data, trial)}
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
