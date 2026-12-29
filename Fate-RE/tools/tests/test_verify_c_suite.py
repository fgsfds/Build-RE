import unittest
from test_match_objects import record
from verify_c_leaf import LEAF_CODE_SLICES, LEAVES
from verify_c_suite import (COMPILER_GROUP_PUBLIC_LAYOUTS, GROUPS, NETWORK_PACKET_GROUP,
                            OBJECT_NAMES, verify_group_layout)


def fixture(second=4, size=8):
    blob = record(0x96, b'\x05_TEXT\x04CODE')
    blob += record(0x99, b'\x69'+size.to_bytes(4, 'little')+b'\x01\x02\x00')
    blob += record(0xa1, b'\x01'+bytes(4)+bytes(size))
    blob += record(0x91, b'\x00\x01\x01a'+bytes(5)+b'\x01b'+second.to_bytes(4, 'little')+b'\x00')
    return blob


class CompilerGroups(unittest.TestCase):
    def test_whole_game_modules_require_contiguous_placement(self):
        from unittest.mock import patch
        from verify_c_suite import verify_compiler_groups
        from verify_hmi_state import HMI_GROUPS
        counts = {'cfgunit': 20, 'sprlists': 9, 'sprmake': 5, 'keyunit': 6,
                  'timercb': 11, 'hmictrl': 4, 'drvinit': 12, 'audstart': 5, 'audctrl': 16,
                  'hmilock': 4, 'hmiimage': 4, 'hmiwork': 6, 'hmicaps': 3, 'hmindet': 10, 'hmierr': 3}
        self.assertEqual(set(counts) - {'cfgunit', 'sprlists', 'sprmake', 'keyunit'}, set(HMI_GROUPS))
        for unit, count in counts.items():
            size, symbols = GROUPS[unit]
            self.assertEqual(len(symbols), count)
            position = origin = LEAVES[symbols[0]][0]
            for symbol in symbols:
                self.assertEqual(OBJECT_NAMES[symbol], unit)
                self.assertNotIn(symbol, LEAF_CODE_SLICES)
                self.assertEqual(LEAVES[symbol][0], position)
                position += LEAVES[symbol][1]
            self.assertEqual(position, origin + size)
            last, length = LEAVES[symbols[-1]]
            with patch.dict(LEAVES, {symbols[-1]: (last + 1, length)}):
                with self.assertRaisesRegex(ValueError, unit + ' must stay contiguous'):
                    verify_compiler_groups(b'', None, {unit})

    def test_combined_video_keeps_all_split_controls(self):
        import video_unit as unit
        from verify_c_leaf import CONTROL_LEAVES
        self.assertEqual(GROUPS[unit.UNIT], (20614, unit.PUBLICS))
        self.assertEqual(len(unit.layout(LEAVES)), 19)
        self.assertEqual(sum(CONTROL_LEAVES[k][1] for k in unit.SPLIT.values()), 20609)
        self.assertEqual(LEAVES['wallfront_'], (0x6a913, 532))
        self.assertNotIn('wallfront_geometry_', LEAVES)
        self.assertEqual(LEAVES['initialize_vesa_mode_'], (0x6930c, 1072))
        for symbol in unit.PUBLICS:
            self.assertEqual(OBJECT_NAMES[symbol], unit.UNIT)
            self.assertNotIn(symbol, LEAF_CODE_SLICES)
            isolated = unit.SPLIT[symbol]
            self.assertNotEqual(OBJECT_NAMES[isolated], unit.UNIT)
            self.assertEqual(CONTROL_LEAVES[isolated][0], LEAVES[symbol][0])
        with self.assertRaisesRegex(ValueError, 'lengths'):
            unit.layout(dict(LEAVES, wallfront_=(0x6a913, 5)))

    def test_slope_pair_uses_the_editor_return_without_placing_the_line_twice(self):
        import video_unit as unit
        from verify_c_leaf import CONTROL_LEAVES
        self.assertEqual(GROUPS[unit.SLOPE_UNIT], (1424, unit.SLOPE_PUBLICS))
        self.assertEqual(unit.layout(LEAVES, unit.SLOPE_PUBLICS, unit.SLOPE_SIZE),
                         ((1, 0, 'drawline256_'), (1, 1123, 'getzsofslope_')))
        for name, owner, control, alternate in (
                ('drawline256_', 'editor16', 'slope_line_control_', 'slppair'),
                ('getzsofslope_', 'slppair', 'split_getzsofslope_', 'slphgt')):
            self.assertEqual(OBJECT_NAMES[name], owner)
            self.assertEqual(OBJECT_NAMES[control], alternate)
            self.assertEqual(CONTROL_LEAVES[control], LEAVES[name])

        symbols = ((1, 0, 'drawline256_'), (1, 6, 'getzsofslope_'))
        code = bytes.fromhex('5d5f5ec20400 83c414 e9f2ffffff')
        self.assertEqual(unit.decode_returns(code, symbols, unit.SLOPE_UNIT),
                         {'getzsofslope_': {3: ('drawline256_', 0)}})
        for site in (0, 3, 4, 5, 9, 10):
            broken = bytearray(code)
            broken[site] ^= 1
            with self.assertRaises(ValueError):
                unit.decode_returns(bytes(broken), symbols, unit.SLOPE_UNIT)

    def test_column_callers_keep_the_split_controls_and_wall_pair(self):
        import video_unit as unit
        from verify_c_leaf import CONTROL_LEAVES
        self.assertEqual(GROUPS[unit.COLUMN_UNIT], (8669, unit.COLUMN_PUBLICS))
        layout = unit.layout(LEAVES, unit.COLUMN_PUBLICS, unit.COLUMN_SIZE)
        self.assertEqual([start for _, start, _ in layout], [0, 3082, 6219, 6738, 7200, 7601, 7979])
        for name in unit.COLUMN_PUBLICS[:2]:
            self.assertEqual(OBJECT_NAMES[name], 'wallcols')
        for name, obj in (('draw_screen_text_', 'scrntxt'), ('makepalookup_', 'palookmk'),
                          ('load_build_map_', 'loadmap'), ('save_build_map_', 'savemap'),
                          ('draw_ega_text_', 'egatext')):
            self.assertEqual(OBJECT_NAMES[name], unit.COLUMN_UNIT)
            isolated = unit.COLUMN_SPLIT[name]
            self.assertEqual(OBJECT_NAMES[isolated], obj)
            self.assertEqual(CONTROL_LEAVES[isolated], LEAVES[name])
        symbols = ((1, 0, 'wallscan_'), (1, 6, 'maskwallscan_'),
                   (1, 8, 'draw_screen_text_'), (1, 13, 'makepalookup_'),
                   (1, 18, 'load_build_map_'), (1, 23, 'save_build_map_'),
                   (1, 28, 'draw_ega_text_'))
        code = bytes.fromhex('5d5f5ec20800 ebf8 e9f3ffffff e9eeffffff e9e9ffffff e9e4ffffff e9dfffffff')
        self.assertEqual(unit.decode_returns(code, symbols, unit.COLUMN_UNIT),
                         {name: {0: ('wallscan_', 0)} for name in unit.COLUMN_SPLIT})
        for site in (0, 4, 9, 14, 19, 24, 29):
            broken = bytearray(code)
            broken[site] ^= 1
            with self.assertRaises(ValueError):
                unit.decode_returns(bytes(broken), symbols, unit.COLUMN_UNIT)

    def test_movement_keeps_two_distinct_stack_cleanups(self):
        import video_unit as unit
        from verify_c_leaf import CONTROL_LEAVES
        self.assertEqual(GROUPS[unit.MOVE_UNIT], (10309, unit.MOVE_PUBLICS))
        layout = unit.layout(LEAVES, unit.MOVE_PUBLICS, unit.MOVE_SIZE)
        self.assertEqual([start for _, start, _ in layout], [0, 336, 818, 1691, 5632, 6631, 9597])
        for name, isolated in unit.MOVE_SPLIT.items():
            self.assertEqual(OBJECT_NAMES[name], unit.MOVE_UNIT)
            self.assertNotEqual(OBJECT_NAMES[isolated], unit.MOVE_UNIT)
            self.assertEqual(CONTROL_LEAVES[isolated], LEAVES[name])

        symbols = ((1, 0, 'copytilepiece_'), (1, 6, 'clipmove_'), (1, 12, 'caller_'))
        data = bytearray.fromhex('5d5f5ec21000 5d5f5ec21800')
        for target in (0, 0, 6, 6, 6):
            data.append(0xe9)
            data.extend((target-len(data)-4).to_bytes(4, 'little', signed=True))
        jumps = unit.decode_returns(bytes(data), symbols, unit.MOVE_UNIT)['caller_']
        self.assertEqual(jumps[0], ('copytilepiece_', 0))
        self.assertEqual(jumps[10], ('clipmove_', 0))
        for offset, delta in ((4, 8), (10, -8), (13, 6), (23, -6), (23, 1)):
            changed = data.copy()
            changed[offset] += delta
            with self.assertRaises(ValueError):
                unit.decode_returns(bytes(changed), symbols, unit.MOVE_UNIT)

    def test_video_shared_branches_decode_only_complete_restore_entries(self):
        from video_unit import UNIT, decode_returns
        # Three entry points, with the last two sharing a suffix.
        symbols = ((1, 0, 'ceilspritescan_'), (1, 6, 'transmaskvline_'), (1, 13, 'caller_'))
        data = bytearray.fromhex('5d5f5e595bc3 5d5f5e5a595bc3')
        for i, target in enumerate([0]*5 + [6]*10 + [7]*3):
            data.extend(b'\x0f\x84' if i == 0 else b'\xe9')
            data.extend((target-len(data)-4).to_bytes(4, 'little', signed=True))
        group = decode_returns(bytes(data), symbols, UNIT)['caller_']
        self.assertEqual(group[0], ('ceilspritescan_', 0, 0x84))
        self.assertEqual(group[6], ('ceilspritescan_', 0))
        self.assertEqual(group[26], ('transmaskvline_', 0))
        self.assertEqual(group[76], ('transmaskvline_', 1))
        for idx, value in ((0, 0x90), (6, 0x90), (15, data[15]+1), (15, data[15]+6)):
            broken = bytearray(data)
            broken[idx] = value
            with self.assertRaises(ValueError):
                decode_returns(bytes(broken), symbols, UNIT)
        with self.assertRaises(ValueError):
            decode_returns(bytes(data[:-5]), symbols, UNIT)

    def test_video_groups_preserve_the_complete_adjacent_procedures(self):
        for unit, origin, size in (('vesabios', 0x6901d, 751), ('vesapage', 0x6973c, 228)):
            extent, symbols = GROUPS[unit]
            self.assertEqual(extent, size)
            cursor = origin
            for symbol in symbols:
                if unit == 'vesapage':
                    self.assertEqual(OBJECT_NAMES['split_' + symbol], unit)
                    self.assertEqual(OBJECT_NAMES[symbol], 'videoun')
                else:
                    self.assertEqual(OBJECT_NAMES[symbol], unit)
                self.assertEqual(LEAVES[symbol][0], cursor)
                self.assertNotIn(symbol, LEAF_CODE_SLICES)
                cursor += LEAVES[symbol][1]
            self.assertEqual(cursor, origin + size)

    def test_packet_group_uses_whole_adjacent_publics_and_compiler_returns(self):
        start = LEAVES['netinitconnection_'][0]
        position = 0
        self.assertEqual(len(NETWORK_PACKET_GROUP), 11)
        self.assertEqual(LEAVES['getpacket_'], (0x67f85, 1429))
        for symbol, offset in NETWORK_PACKET_GROUP:
            with self.subTest(symbol=symbol):
                self.assertEqual(OBJECT_NAMES[symbol], 'netinitc')
                self.assertEqual(position, offset)
                self.assertEqual(LEAVES[symbol][0], start + offset)
                self.assertNotIn(symbol, LEAF_CODE_SLICES)
            position += LEAVES[symbol][1]
        self.assertEqual(position, 4727)

    def test_packet_target_frames_require_the_complete_compiler_member(self):
        from verify_c_leaf import bind_leaf_details

        # A group with only the right public layout and size must not
        # acquire permission to use the packet object's target frames.
        names = b''.join(bytes([len(name)]) + name.encode('ascii') +
                         offset.to_bytes(4, 'little') + b'\x00'
                         for name, offset in NETWORK_PACKET_GROUP)
        blob = record(0x96, b'\x05_TEXT\x04CODE')
        blob += record(0x99, b'\x69' + (4727).to_bytes(4, 'little') + b'\x01\x02\x00')
        blob += record(0xa1, b'\x01' + bytes(4 + 4727))
        blob += record(0x91, b'\x00\x01' + names)
        for name, _ in NETWORK_PACKET_GROUP:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'small-model packet object'):
                bind_leaf_details(blob, name, {})

    def test_clipped_and_unclipped_spans_form_one_member(self):
        self.assertEqual(GROUPS['gspan'], (251, ('_L1Fill_', '_L1ClipFill_')))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['gspan'],
                         (('_L1Fill_', 0), ('_L1ClipFill_', 182)))
        self.assertNotIn('draw_clipped_graphics_span_', GROUPS['gcursor'][1])

    def test_character_output_and_row_mover_have_separate_owners(self):
        self.assertEqual(GROUPS['txtchr'], (559, ('_PutChar_',)))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['txtchr'], (('_PutChar_', 0),))
        names = ('_ScrollWindow_', 'GrShift_', 'TxtShift_')
        self.assertEqual(GROUPS['txtscrl'], (986, names))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['txtscrl'], tuple(zip(names, (0, 455, 760))))
        for unit in ('txframe', 'growmov', 'txtscnt'):
            self.assertNotIn(unit, GROUPS)
        self.assertNotIn('txtout', GROUPS)
        self.assertNotIn('txtrows', GROUPS)

    def test_line_and_block_clipping_are_one_member_with_two_private_helpers(self):
        names = ('_L1OutCode_', 'line_inter_', '_L0LineClip_', 'block_inter_', '_L0BlockClip_')
        self.assertEqual(GROUPS['gclrect'], (713, names))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['gclrect'], tuple(zip(names, (0, 68, 172, 521, 583))))
        self.assertEqual(GROUPS['gcursor'][0], 343)
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['gcursor'][-1], ('GraphCursor_', 188))

    def test_line_buffer_replaces_all_opcode_slices(self):
        self.assertNotIn('lnemit', GROUPS)
        self.assertEqual(GROUPS['gkernel'], (448, ('_L0DrawLine_',)))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['gkernel'], (('_L0DrawLine_', 0),))
        self.assertEqual(OBJECT_NAMES['_L0DrawLine_'], 'gkernel')

    def test_text_state_and_both_clear_paths_are_complete_graph_objects(self):
        self.assertNotIn('gettxtw', GROUPS)
        self.assertNotIn('monodet', GROUPS)
        for retired in ('hercprog', 'vgapix', 'plan320', 'plndraw', 'gfxasp'):
            self.assertNotIn(retired, GROUPS)
        for i in range(3):
            self.assertEqual(OBJECT_NAMES[f'planar_controller_port_{i}_'], 'grega')
        self.assertEqual(GROUPS['setmode'], (193, ('_ValidMode_', '_SetMode_')))
        self.assertEqual(OBJECT_NAMES['_ValidMode_'], 'setmode')
        self.assertEqual(OBJECT_NAMES['_SetMode_'], 'setmode')
        self.assertNotIn('txtvmode', GROUPS)
        self.assertNotIn('cgatwo', GROUPS)
        self.assertEqual(GROUPS['grcga'], (389, ('_CGAInit_', '_Setup6_', '_Setup4_', '_TextInit_')))
        for unit, origin, size, names in (
                ('vidmode', 0x9428a, 1327, ('_setvideomode_', 'SelectMode_', 'SetTextInfo_',
                                            '_InitVariables_', '_PaletteInit_')),
                ('grhgc', 0x957e9, 403, ('GraphicsMode_', '_HercInit_', '_HercSetup_')),
                ('grega', 0x9597c, 635, ('_EGAInit_', '_EGASet_', '_EGASetEO_', '_EGAReset_',
                                         '_EGAResetEO_', '_EGASetup40_', '_EGASetup80_', '_EGASetupMono_')),
                ('grvga', 0x95bf7, 333, ('_VGAInit_', '_Setup17_', '_Setup19_')),
                ('sysmtype', 0x9699e, 654, ('_SysMonType_', 'DCCEmulate_', 'CheckMONO_',
                                          'CheckCGA_', 'ChkCursorReg_')),
                ('txtpos', 0x941c0, 202, ('_gettextposition_', '_settextposition_')),
                ('txtcolor', 0x9482c, 134, ('_gettextcolor_', '_settextcolor_')),
                ('txtwind', 0x948b2, 177, ('_gettextwindow_', '_settextwindow_')),
                ('txtclear', 0x94963, 602, ('_L2clearscreen_', '_clearscreen_', '_GrClear_', '_TxtClear_')),
                ('txtcurs', 0x94bbd, 18, ('_displaycursor_',))):
            with self.subTest(unit=unit):
                self.assertEqual(GROUPS[unit], (size, names))
                layout = []
                offset = 0
                for name in names:
                    self.assertEqual(OBJECT_NAMES[name], unit)
                    self.assertNotIn(name, LEAF_CODE_SLICES)
                    self.assertEqual(LEAVES[name][0], origin + offset)
                    layout.append((name, offset))
                    offset += LEAVES[name][1]
                self.assertEqual(offset, size)
                if unit in ('grhgc', 'grega', 'grvga'):
                    from graphics_device_data import DRIVERS
                    labels = DRIVERS[unit][2]
                    self.assertEqual(layout, [(n, off) for n, off in labels.items() if n != '_NoOp_'])
                elif unit == 'vidmode':
                    self.assertEqual([off for _, off in layout], [0, 234, 543, 639, 1073])
                else:
                    self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS[unit], tuple(layout))

    def test_process_groups_use_complete_procedures_in_original_order(self):
        for unit, length, expected in (
            ('spve', 886, (('__Slash_C_', 0), ('file_exists_', 38), ('x_dospawn_', 69), ('spawnve_', 120))),
            ('cenvarg', 412, (('stpcpy_', 0), ('__cenvarg_', 15), ('__ccmdline_', 327))),
            ('split2', 205, (('pcopy_', 0), ('_splitpath2_', 68))),
            ('makepath', 221, (('pickup_', 0), ('_makepath_', 18))),
            ('save8087', 1, (('_do_nothing_', 0),)),
        ):
            names = tuple(name for name, _ in expected)
            self.assertEqual(GROUPS[unit], (length, names))
            base = LEAVES[names[0]][0]
            self.assertEqual(tuple((name, LEAVES[name][0] - base) for name in names), expected)
            self.assertEqual(sum(LEAVES[name][1] for name in names), length)
            self.assertEqual({OBJECT_NAMES[name] for name in names}, {unit})
        self.assertEqual(GROUPS['dospath'][0], 60)

    def test_printf_is_one_unit_with_nine_local_entries(self):
        names = ('__prtf_', 'getprintspecs_', 'evalflags_', 'far_strlen_', 'far_other_strlen_',
                 'fmt4hex_', 'FixedPoint_Format_', 'float_format_', 'formstring_', 'zupstr_')
        self.assertEqual(GROUPS['prtf'], (2554, names))
        self.assertEqual({OBJECT_NAMES[name] for name in names}, {'prtf'})
        offsets = (0, 641, 948, 1039, 1075, 1110, 1207, 1426, 1433, 2530)
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['prtf'], tuple(zip(names, offsets)))
        self.assertFalse({'fmtspc', 'fmtflags', 'farstrln', 'numfmt', 'rtfmtfp', 'fmtconv', 'rtstr'} & GROUPS.keys())

    def test_line_member_includes_both_wrappers_and_private_dispatcher(self):
        self.assertEqual(GROUPS['gclipwr'], (417, ('_L1SLine_', '_L1Line_', '_L0Line_')))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['gclipwr'],
                         (('_L1SLine_', 0), ('_L1Line_', 65), ('_L0Line_', 236)))
        self.assertNotIn('gfxlpre', GROUPS)

    def test_slope_setup_c_public_has_exact_compiler_extent(self):
        self.assertEqual(GROUPS['slpcfg'], (140, ('setupslopevlin_', 'setupslopevlin2_')))
        self.assertEqual(COMPILER_GROUP_PUBLIC_LAYOUTS['slpcfg'],
                         (('setupslopevlin_', 0), ('setupslopevlin2_', 69)))

    def test_exact_layout(self):
        verify_group_layout(fixture(), 8, [('a', 0), ('b', 4)])

    def test_exact_shared_body_layout(self):
        verify_group_layout(fixture(second=0, size=1), 1, [('a', 0), ('b', 0)])
        with self.assertRaisesRegex(ValueError, 'public'):
            verify_group_layout(fixture(second=1, size=1), 1, [('a', 0), ('b', 0)])

    def test_reject_moved_public(self):
        with self.assertRaisesRegex(ValueError, 'public'):
            verify_group_layout(fixture(second=5), 8, [('a', 0), ('b', 4)])

    def test_reject_extra_tail(self):
        with self.assertRaisesRegex(ValueError, 'size'):
            verify_group_layout(fixture(size=9), 8, [('a', 0), ('b', 4)])

    def test_reject_extra_public(self):
        with self.assertRaisesRegex(ValueError, 'public'):
            verify_group_layout(fixture(), 8, [('a', 0)])

    def test_reject_embedded_data(self):
        blob = fixture()+record(0x99, b'\x69\x01\x00\x00\x00\x01\x01\x00')
        with self.assertRaisesRegex(ValueError, 'non-code'):
            verify_group_layout(blob, 8, [('a', 0), ('b', 4)])
