"""Render the measured Deer-RE Markdown progress and coverage tables from an accepted image."""
import argparse
import json
from pathlib import Path

from code_attribution import report
import conventional
import emu387
import runtime_layout
import game_layout
import mact_layout
import memcheck_layout
import engine110
from link_enginera import MODULES, module_coverage
from rdh import ROOT
from verify_control import CODE


START, END = '<!-- code-attribution:start -->', '<!-- code-attribution:end -->'
LABELS = (
    ('Compiler-generated C', 'compiler_bytes_lower_bound'),
    ('Guarded replacements', 'patch_bytes_upper_bound'),
    ('Verified inline ASM', 'verified_inline_bytes'),
    ('Assembly source', 'assembly_source_bytes_upper_bound'),
    ('Unclassified mixed code', 'inline_containing_bytes_unattributed'),
    ('Precompiled code', 'pinned_object_code_bytes_unattributed'),
)


def counts(data):
    values = tuple(data[key] for _, key in LABELS)
    if (any(type(value) is not int or value < 0 for value in values)
            or sum(values) != data['whole_code_bearing_bytes']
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
    """Count distinct areas of the verified native link, separating host assembly."""
    measured = conventional.read_trial(trial)
    rows = measured["modules"].values()
    made = [row for row in rows if row["wmake"]]
    return (sum(row["bytes"] for row in made), len(made),
            sum(row["bytes"] for row in rows), len(rows),
            sum(row["sites"] for row in rows), measured["available_sites"])


# Only name inline providers whose reviewed helpers should remain as assembly.
# New C wrappers and unclassified assembly stay in the work queue by default.
GAME_INLINE_TO_KEEP = frozenset("""
aim_at_nearest_bait alter_angle animate_sprites cache_needed_tiles clear_fifo clear_frags
display_rooms do_interpolations do_move_things draw_background draw_hunt_map draw_overhead_map
enter_level execute_scripts find_other_player_distance find_player_distance footstep_sound
furthest_angle furthest_can_see_point game_exit game_input_timer generic_multi_function
get_inc_angle get_packets get_player_input hit_range_target initialize_hunt_sprites
is_upwind_of_player is_upwind_of_sprite leave_hunt_droppings leave_hunt_tracks load_scripts
main move_actor palette_fade pan_3d_sound play_sound playback player_level_setup
player_step_sound player_touched_sprite predict_movement process_player_input prosethlinesizes
prosetupvlineasm render_hunt_mirrors render_hunt_status resize_view script_execute sethlinesizes
setuphlineasm4 setupqrhlineasm4 setupslopevlin setupslopevlin2 setupvlineasm shutdown
view write_text_screen xyz_sound
""".split())
RUNTIME_INLINE_TO_KEEP = frozenset("""
_clse accss chdir chk8087 cmain386 d_getvec d_setvec enable enterdb getch grownear gtche gtctm hook387 intd386 isatt kbhit lseek
open qread qwrit read sbrk386 segread strcpy unlnk write
""".split())


def assembly_plan(data):
    """Split full-source assembly by intent. Binary providers have their own row."""
    _, guards, inline, assembly, mixed, _ = counts(data)
    build = data["compiled_modules"]
    audio = data["audio_modules"]
    mact = data["mact_modules"]
    # Only the part of A.ASM still selected after applying the C replacements.
    native = data["module_assembly_bytes_upper_bound"] + data.get("memcheck_assembly_bytes", 0)
    native += sum(row["assembly"] for row in audio.values())
    native += mact["JOYSTICK"]["assembly"]

    # The engine profile already removed the bundled engine and cache overlays.
    helpers = sum(row["inline"] for group in (build, audio, mact) for row in group.values())
    measured = helpers
    for row in data["runtime_sections"].values():
        native += row.get("assembly", 0)
        measured += row["inline"]
        if row["member"] in RUNTIME_INLINE_TO_KEEP:
            helpers += row["inline"]
    for row in data["c_spans"]:
        measured += row["verified_inline_bytes"]
        if row["span"] in GAME_INLINE_TO_KEEP:
            helpers += row["verified_inline_bytes"]
    if measured != inline or not 0 <= helpers <= inline or not 0 <= native <= assembly:
        raise ValueError("Assembly plan disagrees with measured providers")
    keep = native + helpers
    pending = guards + mixed + assembly + inline - keep
    return pending, keep


def progress_table(data, trial):
    """Use Fate-RE's 24-cell Markdown bars, with one common CODE denominator."""
    # Adapted from fgsfds/Fate-RE at 860a2a8a, tools/restoration_diagram.py.
    total = data["whole_code_bearing_bytes"]
    compiler, _, _, _, _, pinned = counts(data)
    pending, keep = assembly_plan(data)
    made, _, linked, _, _, _ = trial
    if not 0 < made <= linked <= total:
        raise ValueError("Inconsistent native build counts")

    def bar(n):
        full, part = divmod(round(192 * n / total), 8)
        fill = "█" * full + (" ▏▎▍▌▋▊▉"[part] if part else "")
        return fill.ljust(24, "░")

    lines = ["| Measure | Share of CODE | Progress |", "| --- | ---: | --- |"]
    for label, n in (("C", compiler), ("ASM to reconstruct", pending), ("ASM to keep", keep),
                     ("WMAKE / WLINK", linked), ("Precompiled code", pinned)):
        lines.append(f"| {label} | **{n / total:.3%}** | `{bar(n)}` |")
    return "\n".join(lines)


def table(data):
    values = counts(data)
    total = sum(values)
    lines = ['| Category | Bytes | Share |', '| --- | ---: | ---: |']
    for (label, _), n in zip(LABELS, values):
        lines.append(f'| {label} | {n:,} | {n / total:.3%} |')
    lines.append(f'| **Total** | **{total:,}** | **100%** |')
    return '\n'.join(lines)


def measurement_details(data, rows, trial):
    made, compiled, linked, _, covered, sites = trial
    _, guards, inline, assembly, mixed, pinned = counts(data)
    total = data['whole_code_bearing_bytes']
    build = sum(size - placed for _, placed, size in rows)
    libraries = json.loads((ROOT / 'tools/data/library-layout.json').read_text())
    library_names = {"audio": "AUDIO_WF.LIB", "mact": "MACT386.LIB", "watcom": "CLIB3R.LIB",
                     "math": "MATH387R.LIB", "emu": "EMU387.LIB"}
    remaining = {k: sum(row["size"] for row in entry["sections"]) for k, entry in libraries.items()}
    audio = data["audio_modules"]
    sources = sum(row["bytes"] for row in audio.values())
    remaining["audio"] -= sources + sum(row["data_bytes"] for row in audio.values())
    remaining["audio"] -= data["awe_table_bytes_excluded"]
    runtime = data["runtime_sections"].values()
    runtime_bytes = sum(row["bytes"] for row in runtime)
    runtime_members = len({row["member"] for row in runtime})
    for row in runtime:
        name = row["member"]
        library = ("emu" if name in emu387.MEMBERS else
                   "math" if name in runtime_layout.MATH_MEMBERS else "watcom")
        remaining[library] -= row["bytes"]
    embedded = sum(row["data_bytes"] for row in runtime)
    runtime_bytes -= embedded
    mact = data["mact_modules"]
    mact_bytes = sum(row["bytes"] for row in mact.values())
    remaining["mact"] -= mact_bytes + sum(mact_layout.CODE_DATA.values())
    library = sum(remaining.values())
    if build + library != pinned or min(remaining.values()) < 0:
        raise ValueError('Precompiled CODE does not match the library and module manifests')
    dependencies = "\n".join(f"| {library_names[k]} | {remaining[k]:,} | {remaining[k] / total:.3%} |"
                              for k in sorted(remaining, key=remaining.get, reverse=True) if remaining[k])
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
    pending, keep = assembly_plan(data)
    return f"""### Assembly and precompiled code

The [README](../README.md#restoration) uses all {total:,} code-bearing bytes of the full
source build. The C, two assembly and precompiled shares count each byte once.
The [assembly plan](EXACT-BUILD.md#assembly-attribution) includes {inline:,} verified
inline bytes, {assembly:,} bytes in assembly files and {guards:,} guarded bytes.
Unclassified mixed code accounts for {mixed:,} additional bytes.

| Plan | Bytes | Share of CODE |
| --- | ---: | ---: |
| ASM to reconstruct | {pending:,} | {pending / total:.3%} |
| ASM to keep | {keep:,} | {keep / total:.3%} |
| **Total including inline** | **{pending + keep:,}** | **{(pending + keep) / total:.3%}** |

Precompiled code comes from the original library members still in use.
The full build replaces {sources:,} bytes from AUDIO_WF.LIB, {mact_bytes:,} from
MACT386.LIB and {runtime_bytes:,} from {runtime_members} [Watcom runtime](../src/runtime/README.md)
members. Source-built objects count toward their source categories even
when the original archive supplies the comparison data.

| Remaining library code | Bytes | Share of CODE |
| --- | ---: | ---: |
{dependencies}
| **Total** | **{library:,}** | **{library / total:.3%}** |

### Native build

The WMAKE / WLINK bar measures the [verified native link](CONVENTIONAL.md).
It overlaps the source categories. WMAKE built {made:,} bytes ({made / total:.3%}) in
{compiled} units. WLINK placed {linked:,} bytes ({linked / total:.3%}) including
{linked - made:,} bytes assembled separately with NASM. The linked ranges
cover {covered:,} of {sites:,} distinct relocation sites in code ({covered / sites:.3%}).
The same site crossing a page boundary counts once. The second copies
of `fmemcpy` and `strcpy`, {sum(game_layout.PREFIX_DATA.values()):,} bytes of game tables and delimiters,
the {len(memcheck_layout.GUARD_PATTERN)}-byte MemCheck guard pattern, {embedded:,} bytes of embedded runtime data
and the trial caller are excluded. The complete executable still uses the Python linker.

### Build engine objects

These rows use each object's original code size. Local sources include the
[engine and cache](BUILD110.md) and [rasterizer](EXACT-BUILD.md#build-rasterizer).
Only the compiler-generated bytes contribute to C.

| Module | Purpose | Local bytes / original bytes | Verified C |
| --- | --- | ---: | ---: |
{breakdown}"""


def block(text, body):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError('Missing, duplicated or reversed attribution markers')
    return text[:text.index(START)] + START + '\n' + body + '\n' + text[text.index(END):]


def update(bundled, write=False):
    # All profiles recreate one image. Use measured, source-pinned intervals.
    counts(bundled)
    engine = engine110.coverage(bundled, engine110.read_ledger())
    audio = conventional.coverage(engine, conventional.read_measurements())
    data = conventional.coverage(audio, mact_layout.read_measurements(), mact=True)
    rows = modules(data)
    trial = conventional_counts()
    readme = ROOT / 'README.md'
    status = ROOT / 'docs/C-RESTORATION-PROGRESS.md'
    profiles = (("Complete Build and Apogee with restored MACT", data),
                ("Complete Build and Apogee sources", audio),
                ("Watcom 11.0 Build only", engine),
                ("Bundled compiler and CI", bundled))
    summary = "\n\n".join(f"### {title}\n\n{table(profile)}" for title, profile in profiles)
    targets = {
        readme: block(readme.read_text(encoding="utf-8"), "\n" + progress_table(data, trial) + "\n"),
        status: block(status.read_text(encoding="utf-8"), measurement_details(data, rows, trial) + "\n\n" + summary),
    }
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
