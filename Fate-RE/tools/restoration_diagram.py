"""Render README coverage from the CODE audit and verified WMAKE experiments."""
from code_attribution import assembly_bytes


# Additional demo CODE bytes and unique LE sites in each link trial.
# Recount with experiments/conventional/check_scope.py. The baseline link
# orders count once. Slopes and collision reuse the baseline slphgt
# object. Collision also links clipline from the shared returns trial.
# Of 70,984 renderer bytes, 4,330 (105 sites) also occur in earlier trials.
# The reciprocal now appears here first. The scope check reconstructs the
# union from the actual module ranges and independent demo LE records.
DEMO_CODE_SITES = 22549
LINKED = (
    ('Interpolation and engine primitives', 1226, 67),
    ('Map editor', 6596, 124),
    ('Palette and input', 1936, 107),
    ('Slope renderer', 4303 - 823, 254),
    ('PCM mixer', 10408, 640),
    ('Board actors, sequences and crushers', 32303 + 18114 + 3766 + 391 + 181, 4535 + 133 + 34 + 17),
    ('Movement and collision queries', 10309 + 9057 - 823, 235 + 122 - 33),
    ('Board paths and actor routing', 13259 + 1886, 839 + 176),
    ('Wall and slope geometry', 1192 + 170 + 425 + 3752, 56 + 186),
    ('Cache, networking and DPMI', 11881 + 10, 709),
    ('VESA, room and sprite renderer', 70984 - 4330, 3999 - 105),
    ('Rotated sprites and overhead map', 8116 + 639 + 5380, 293 + 30 + 289),
    ('TASM rasterizer', 5055, 367),
    ('Startup and gameplay', 4497, 274),
    ('Presentation, sound and settings', 12888, 576),
    ('Menus, configuration and game loop', 12069, 734),
    ('Board updates, hit dispatch and input', 8098 + 1078, 536 + 97),
    ('Slot transfers and board entry', 5432 + 5409 + 541, 254 + 253 + 31),
    ('HMI drivers, timers and sampled audio', 13020 + 1168 + 953 + 1595, 433 + 43 + 14 + 47),
    ('Multiplayer gameplay and input', 493 + 3958 + 9760, 836),
    ('Playback, spawn, teleport, ripples and RNG', 2910 + 58, 136 + 1),
    ('Level scripts, gameplay and patrols', 2 + 815 + 462 + 737 + 935 + 308 + 941 + 433 + 334 + 582 + 1245 + 647 + 697 +
     11274 + 326 + 73 + 203 + 7, 55 + 34 + 46 + 81 + 23 + 61 + 23 + 24 + 41 + 113 + 31 + 41 + 707 + 12 + 7 + 16),
    ('Stream and DOS file services', 7331, 54),
    # The stream trial already covers memset, toupper, both fill functions and _fmemmove.
    ('String and memory functions', 1554 + 55 - 24 - 14 - 163 - 98, 10),
    ('x87 emulator, startup and hooks', 12838 + 10 + 29 + 603 + 291, 400 + 36 + 7),
    ('DOS vectors and stream formatting', 52 + 43 + 150 + 18 + 34, 4),
    ('Arguments, environment and x87 detection', 422 + 212 + 132, 32),
    ('Stack checks and x87 setup', 72 + 39, 4),
    ('DOS extender entry, trap and selector', 727 + 16, 31),
    ('Near-heap growth and program break', 1439 + 385, 33 + 12),
    ('String writers and printf engine', 67 + 40 + 2554, 3),
    ('Process, startup, streams and DOS paths', 2880, 64),
    ('Startup callbacks, DOS searches and heap blocks', 719, 6),
    ('GRAPH drawing, text, state, palette and video',
     920 + 1779 + 1383 + 686 + 417 + 251 + 713 + 559 + 986 + 202 + 134 + 177 + 602 + 18 + 448 + 1611 + 654 + 389 + 193,
     17 + 73 + 39 + 35 + 9 + 16 + 17 + 25 + 44 + 17 + 9 + 12 + 32 + 2 + 1 + 92 + 4 + 18 + 5),
    ('GRAPH narrowing and arithmetic', 76 + 430, 0),
    ('CGA pixels and bitmap transfers', 882 + 386, 20 + 23),
    ('GRAPH stack, selectors and DOS palette services', 6 + 151 + 533, 1 + 16 + 5),
    ('Hercules, EGA, VGA and SVGA operations', 36 + 1353 + 262 + 1107, 7 + 12 + 60),
    ('GRAPH coordinates, cursor, configuration and video drivers',
     858 + 343 + 695 + 1327 + 403 + 635 + 333, 46 + 21 + 59 + 74 + 17 + 31 + 20),
    ('Runtime state and initialization', 38, 3),
    ('Signed division and software conversions', 56 + 60 + 72 + 43 + 17 + 86 + 14, 0),
    ('Player movement, interaction and weapon input', 1387 + 1186 + 441, 101 + 83 + 40),
    ('Horizontal movement, collision, turn and look', 78 + 3 + 64 + 449 + 15 + 121 + 165 + 200, 65 + 11),
    ('Sector activation and level puzzle', 3079 + 474 + 458, 141 + 31 + 28),
    ('Actor movement and targeting', 2241 + 2550 + 1515 + 1718, 132 + 156 + 83 + 89),
    ('Initial and destination board loaders', 3259 + 3204, 259 + 243),
    ('Sprite motion, sequences and projectiles', 1159 + 1017 + 1347 + 1817 + 1343 + 834 + 1263 + 24 + 160,
     97 + 50 + 40 + 56 + 80 + 13 + 64 + 6),
    ('Gameplay frame and menu entries', 3376 + 326 + 6 + 1191 + 140 + 2 + 80 + 28,
     217 + 13 + 35 + 6 + 20 + 7),
    ('Inventory, sprite movement and menu heights', 2092 + 1141 + 9, 83 + 32 + 1),
    ('Panning, player and runtime helpers', 10 + 310 + 16 + 67 + 44, 30 + 5),
    ('Audio driver and lock boundaries', 58 + 42 + 42 + 10, 0),
)
ARCHIVED = ()


def scope_bytes():
    linked = sum(n for _, n, _ in LINKED)
    return linked + sum(n for _, n in ARCHIVED), linked


def linked_sites():
    return sum(n for _, _, n in LINKED)


def progress_table(audit, libraries):
    """Report the default source and library shares alongside independent WLINK coverage."""
    total = audit['code_bytes']
    compiler = audit['compiler_instructions']
    tables = audit['compiler_tables_and_alignment']
    unknown = audit['unattributed']
    vendor = sum(n for _, n in libraries)
    assembly = assembly_bytes(audit['standalone_assembly'], audit['inline_assembly'], vendor)['combined']
    keep = audit['preserved_assembly']
    compiled, linked = scope_bytes()
    if (min(compiler, tables, unknown) < 0 or any(n < 0 for _, n in libraries)
            or type(keep) is not int or not 0 <= keep <= assembly
            or compiler + tables + assembly + vendor + unknown != total or not 0 < linked <= compiled <= total):
        raise ValueError('Inconsistent restoration diagram counts')

    def bar(n):
        # A 24-cell track has 192 steps. Small shares still get a partial cell.
        full, part = divmod(round(192 * n / total), 8)
        fill = '█' * full + (' ▏▎▍▌▋▊▉'[part] if part else '')
        return fill.ljust(24, '░')

    rows = ['| Measure | Share of CODE | Progress |', '| --- | ---: | --- |']
    for name, count in (('Restored C', compiler), ('ASM to reconstruct', assembly - keep),
                        ('ASM to keep', keep), ('WMAKE / WLINK', linked),
                        ('Precompiled libraries', vendor)):
        rows.append(f'| {name} | **{100 * count / total:.3f}%** | `{bar(count)}` |')
    return '\n'.join(rows)


def trial_details(total):
    compiled, linked = scope_bytes()
    rows = ['| Source group | Verified through | Distinct bytes added | LE sites added |',
            '| --- | --- | ---: | ---: |']
    rows.extend(f'| {name} | WLINK | {n:,} | {sites:,} |' for name, n, sites in LINKED)
    rows.extend(f'| {name} | WLIB | {n:,} | — |' for name, n in ARCHIVED)
    return '\n'.join([
        '<details>',
        '<summary>How the WMAKE and WLINK trials were counted</summary>',
        '',
        f'WMAKE built {compiled:,} distinct CODE bytes ({100 * compiled / total:.3f}%).',
        f'WLINK placed {linked:,} of those bytes ({100 * linked / total:.3f}% of demo CODE)',
        'in isolated DOS/4G executables with native LE relocations.',
        'The table counts each demo byte once, even when several trials use it.',
        '',
        f'The linked ranges contain **{linked_sites():,} of {DEMO_CODE_SITES:,} unique LE relocation',
        f'sites in demo CODE ({100 * linked_sites() / DEMO_CODE_SITES:.3f}%)**. This measures the',
        'subsystems tested with WLINK. The full executable still uses Python to',
        'place the objects and emit all 23,359 LE records. Cross-page records',
        'count once per site. The 801 sites outside CODE are excluded.',
        '',
        *rows,
        '',
        'Each demo byte counts once. The three interpolation link orders use the same',
        'objects. The slope, collision and geometry trials reuse the 823-byte',
        'height query module. The renderer links the VESA services, including',
        'the DOS cleanup callback and state reset. The overhead map calls the',
        'polygon clipper and filler. Rotated sprites use a separate four-corner',
        'clipper. The palette loader calls the rasterizer to set the translucency',
        'table. Together the linked objects call 39 of the 41 TASM entries.',
        'WCC386 compiles 70,984 bytes in one renderer object. Its first 54,569',
        'bytes follow the demo continuously from DPMI through the neighboring',
        'sector height query. WLINK resolves three switch tables and 24 references',
        'to the separate 696-byte video constants. The front-end trial reuses',
        'interpolation, input, palette and the weapon update. WLINK places all',
        '15,194 bytes together, including the video console and CD control. It',
        'resolves 13 configuration pointers in DATA. The menu trial links',
        'text selection, configuration and controls to startup, shutdown and the',
        'game loop. Both paths share eight subsystem flags. The preview and',
        'game loop use the same player state across separate public ranges.',
        'WLINK resolves 376 pointers outside CODE, including 311 in the keyboard',
        'tables. The private row renderer and its preceding public remain outside',
        'the verified ranges. The menu cache uses a temporary target for the marker return.',
        'The HMI trial links 11 driver, timer and sample modules to the mixer',
        'and both PCM dispatch tables. All 124 hardware calls reach their',
        'original providers. Both timer installation paths point to the same',
        'interrupt handler. The host supplies only the test entry point.',
        'The script trial keeps 21 empty board hooks distinct. Gameplay dispatch,',
        'projectiles, floating sprites, teleporters, board save and restore, loading',
        'and status use shared game state. The dispatcher calls the common actor',
        'routine at 11 sites. Both share tile rows, health and sprite indices.',
        'The dispatcher calls seven complete patrols. All seven call the same',
        'movement routine. Board restoration and sequence advancement share a sequence table.',
        'Sector panning and sprite events share the game error handler. The trial distinguishes',
        'the identical abs and labs bodies by their call targets. Temporary callbacks',
        'for boards 3 and 4 are excluded.',
        'The player trial links vertical movement and pose, interaction and weapon',
        'input. Its three bodies cover 3,014 consecutive demo bytes and 224 sites.',
        'A second link adds 1,095 bytes and 76 sites from the start of the routine.',
        'Together the links cover 4,109 of 4,166 bytes. The 57 remaining bytes',
        'include the original prologue and two runs with different stack layouts.',
        'The tally excludes private stack frames, test bridges and service traps.',
        'The sector trial connects the board puzzle to the door dispatcher,',
        'neighbor lookup, animation and interpolation. Two compiler contexts',
        'cover each full routine in complementary ranges. Only 4,011 distinct',
        'original bytes and 200 sites count. Five external services are intercepted.',
        'The actor trial links the dispatcher, patrols, movement and targeting.',
        'Seventeen compiler contexts supply 175 nonoverlapping instruction',
        'ranges across four routines. Repeated code, helpers and the isolated',
        'test entry add no coverage. The CPU tests model external services.',
        'The board loader trial adds 6,463 bytes and 502 sites across the',
        'initial map and destination paths. Both loaders link the real pan',
        'registration and interpolation routines. The tests supply map data.',
        'The sprite trial covers 8,964 bytes and 406 sites. The tests check',
        'the projectile switch, path choices, encounter triggers and moving',
        'sprites using complete compiler outputs and modeled engine calls.',
        'The display trial covers 5,149 bytes and 298 sites across five',
        'frame layouts and six menu layouts. The two separately compiled',
        'height additions are part of the inventory and movement trial.',
        'That trial links 46 code sections and adds 3,242 bytes and',
        '116 sites. Both linkers pass inventory and path checks.',
        'The panning trial adds 447 bytes and 35 sites. Each switch entry',
        'in the linked trials must reach the original relative destination.',
        'The totals include 342 bytes of verified compiler tables, constants',
        'and alignment from the sprite, display and panning trials.',
        'The audio link places three assembly helpers and ten distinct',
        'one-byte C entries. Only 30 zero padding bytes remain outside',
        'the verified ranges. The full executable still uses the exact linker.',
        'The startup link builds 86 of 87 runtime members from source. Adding',
        'WCC386 9.5b for `strcat` builds all 87 and lets WLINK disable default',
        'libraries. Both versions reproduce the 10.0a control. The file and',
        'string archives reuse 2,706 bytes counted by the smaller trials.',
        'This link still uses 33 temporary game callbacks. The 27 members in the state',
        'library supply 474 CODE bytes. The other trials already cover 436 of them.',
        'The entry, exit, DOS EXEC and file startup members add 551 CODE bytes',
        'and 39 absolute fields. Three exit hooks initially share a single return.',
        'The stream trial links 78 entries, the DOS error table, descriptor defaults',
        'and near-heap state. WLINK resolves allocation, release, the descriptor',
        'pointer and both references to the interrupt vector table. The total',
        'excludes the test harness, CLIB3R support code and linker padding.',
        'The string trial links 21 CODE modules without a runtime library. It',
        'shares 299 bytes with the stream trial, including both assembly fills.',
        'The arithmetic trial resolves six conversion aliases and the call from',
        'signed to unsigned conversion. Its seven relative calls need no LE sites.',
        'The menu trial also links the x87 emulator and its two startup callbacks',
        'from a source-built library. The exact build keeps its existing C for',
        'these ranges. This link adds no restored C credit.',
        'WASM also rebuilds the DOS extender startup from source. Both versions',
        'match their entire CLIB3R member, including the three code records',
        'that determine startup fixup order in WLINK 10.0.',
        'The front end links both near-heap members from a source-built archive.',
        'Both calls to the break handler resolve to the same entry. WLINK',
        'emits all 45 heap sites without using the exact builder.',
        'The 10.0a front end also links 36 source-built GRAPH members with',
        '489 CODE sites. Their 156 device callbacks reside in DATA and are',
        'excluded from the CODE totals. In the paired raster link, source',
        'also supplies six arithmetic members and both packed graphics',
        'drivers. WLINK emits all 43 driver sites and both callback pointers.',
        'Four more NASM drivers come from [rtvideo.lib](experiments/conventional/rtvideo.lst).',
        'These supply 2,758 bytes and 79 CODE sites. The default build supplies',
        '759 of those bytes as compiled C, 225 as inline assembly and four as',
        'table data. The conventional build uses assembly for the full drivers.',
        'Seven shared C modules supply 4,594 CODE bytes and 268 sites in',
        'the paired link. They cover [coordinates](src/runtime/coordinate_transforms.c),',
        '[cursor control](src/runtime/graphics_cursor.c), [configuration](src/runtime/get_video_configuration.c),',
        '[mode selection](src/runtime/set_video_mode.c) and the [Hercules](src/runtime/graphics_hercules.c),',
        '[EGA](src/runtime/graphics_ega.c) and [VGA](src/runtime/graphics_vga.c) drivers.',
        'All 55 GRAPH members containing CODE now build from source.',
        'An eighth C module supplies the [graphics globals](src/runtime/graphics_globals.c).',
        'The three fonts still come from GRAPH.LIB.',
        'The network trial includes',
        'the two engine heap wrappers and all 15 packet exits. The multiplayer',
        'trial links that same library to input, frame processing, packet reception,',
        'the overlay and player synchronization. It adds 15 internal calls. The counts',
        'exclude test callers, temporary return stubs and precompiled library',
        'code. See the [build experiments](experiments/conventional/README.md)',
        'for commands, verification results and the [relocation count](experiments/conventional/check_scope.py).',
        '',
        '</details>',
    ])
