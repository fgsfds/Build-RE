"""Render both releases from the verified production coverage audit."""
import json

from c_restoration import registrations
from omf_sections import read_object

TARGETS = ('retail-1.0', 'update')
START = '<!-- code-attribution:start -->'
END = '<!-- code-attribution:end -->'


def bar(count, total):
    if not 0 <= count <= total or total <= 0:
        raise ValueError('Invalid progress fraction')
    ticks = round(192 * count / total)
    if 0 < count < total:
        ticks = min(191, max(1, ticks))
    whole, eighths = divmod(ticks, 8)
    fill = '█' * whole + (' ▏▎▍▌▋▊▉'[eighths] if eighths else '')
    return '**{:.3%}** `{}`'.format(count / total, fill.ljust(24, '░'))


def measures(counts, breakdown):
    total = counts['code_and_opaque_bytes']
    standalone = counts['assembly']
    inline = counts.get('authored_inline_assembly', 0)
    mixed = counts.get('inline_or_mixed_upper_bound', 0)
    assembly = standalone + inline + mixed
    opaque = counts['opaque_code']
    retained = (breakdown['hardware']['assembly'], breakdown.get('raster', {}).get('assembly', 0),
                *breakdown.get('audio_assembly', {}).values(),
                *breakdown.get('runtime_assembly', {}).values())
    helpers = breakdown.get('retained_inline', {})
    keep = sum(retained) + sum(helpers.values())
    linked = breakdown.get('native_link', 0)
    if (min(counts['c'], standalone, inline, mixed, opaque, *retained, *helpers.values()) < 0
            or sum(retained) > standalone or sum(helpers.values()) > inline
            or counts['c'] + assembly != counts['source_owned_instruction_bytes']
            or not 0 <= linked <= counts['source_owned_instruction_bytes']
            or counts['c'] + assembly + opaque != total
            or sum(breakdown['precompiled'].values()) != opaque):
        raise ValueError('Inconsistent CODE attribution')
    return {
        'Restored C': counts['c'],
        'ASM to reconstruct': assembly - keep,
        'ASM to keep': keep,
        'WMAKE / WLINK': linked,
        'Precompiled libraries': opaque,
    }


def table(rows):
    return '\n'.join(['| Measure | Retail 1.0 | Update |', '| --- | ---: | ---: |',
                      *(f'| {name} | {retail} | {update} |' for name, retail, update in rows)])


def readme_table(report):
    if set(report['targets']) != set(TARGETS):
        raise ValueError('Expected both EPB releases')
    columns = []
    for target in TARGETS:
        counts = report['targets'][target]
        values = measures(counts, report['breakdown'][target])
        columns.append({k: bar(v, counts['code_and_opaque_bytes']) for k, v in values.items()})
    return table((name, columns[0][name], columns[1][name]) for name in columns[0])


def activity(build, units, target):
    active = [(unit, unit['targets'][target]) for unit in units if target in unit['targets']]
    definitions = 0
    for unit, placement in active:
        obj = (build / (unit['name'] + '.obj')).read_bytes()
        _, symbols = read_object(obj, include_locals=True)
        definitions += sum(section == placement['section'] for section, _, _ in symbols)
    return {
        'Active placements': len(active),
        'Replaced historical sections': sum('omf' in p for _, p in active),
        'Placements with audited inline ASM': sum('inline_assembly' in p for _, p in active),
        'Compiled CODE definitions': definitions,
    }


def detail_tables(report, build):
    units = registrations()
    columns = []
    libraries = []
    for target in TARGETS:
        c = report['targets'][target]
        detail = report['breakdown'][target]
        values = measures(c, detail)
        total = c['code_and_opaque_bytes']
        assembly = values['ASM to reconstruct'] + values['ASM to keep']
        libraries.append(detail['precompiled'])

        def share(n):
            return f'{n:,} ({n / total:.3%})'

        columns.append({
            'Measured CODE bytes': f'{total:,}',
            'Restored C instructions': share(c['c']),
            'Standalone ASM': share(c['assembly']),
            'Audited inline ASM': share(c.get('authored_inline_assembly', 0)),
            'Unaudited mixed sections charged to ASM': share(c.get('inline_or_mixed_upper_bound', 0)),
            'Total ASM': share(assembly),
            'ASM to reconstruct': share(values['ASM to reconstruct']),
            'ASM to keep': share(values['ASM to keep']),
            'Of which Watcom runtime ASM': share(sum(detail.get('runtime_assembly', {}).values())),
            'Of which standalone AudioLib ASM': share(sum(detail.get('audio_assembly', {}).values())),
            'Of which retained inline ASM': share(sum(detail.get('retained_inline', {}).values())),
            'Precompiled CODE': share(c['opaque_code']),
            'WMAKE / WLINK instructions (overlapping)': share(values['WMAKE / WLINK']),
            'ASM as a share of source-owned instructions': f"{assembly / c['source_owned_instruction_bytes']:.3%}",
            'Excluded table and padding bytes in audited sections': f"{c['data_or_padding']:,}",
            **activity(build, units, target),
        })
    names = sorted(set(libraries[0]) | set(libraries[1]))
    sources = ['| Precompiled input | Retail CODE bytes | Update CODE bytes |', '| --- | ---: | ---: |']
    for name in names:
        sources.append(f'| `{name}` | {libraries[0].get(name, 0):,} | {libraries[1].get(name, 0):,} |')
    return (f'{len(units)} registered C units across both releases.\n\n'
            + table((name, columns[0][name], columns[1][name]) for name in columns[0])
            + '\n\n' + '\n'.join(sources))


def replace_table(text, body):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError('Expected one ordered pair of code-attribution markers')
    return text.partition(START)[0] + START + '\n\n' + body + '\n\n' + END + text.partition(END)[2]


def replace_targets(text, targets):
    # Preserve the compact historical samples and pause data byte for byte.
    def block(data):
        return json.dumps(data, indent=2).replace('\n', '\n  ')

    previous = block(json.loads(text)['current_targets'])
    if text.count(previous) != 1:
        raise ValueError('Expected one formatted current_targets snapshot')
    return text.replace(previous, block(targets), 1)


def sync_progress(root, build, report, *, write):
    docs = root / 'docs'
    updates = {}
    for path, render, data in (
        (root / 'README.md', replace_table, readme_table(report)),
        (docs / 'C-RESTORATION-PROGRESS.md', replace_table, detail_tables(report, build)),
        (docs / 'C-RESTORATION-HISTORY.json', replace_targets, report['targets']),
    ):
        old = path.read_text(encoding='utf-8')
        new = render(old, data)
        if old != new:
            updates[path] = new
    if updates and not write:
        names = ', '.join(path.name for path in updates)
        raise ValueError(f'Stale coverage in {names}. Run tools/restoration_coverage.py --write.')
    for path, text in updates.items():
        path.write_text(text, encoding='utf-8', newline='\n')
        print(f'Updated {path.name}')
    if not updates:
        print('PASS: README and current coverage snapshots agree with both builds.')
