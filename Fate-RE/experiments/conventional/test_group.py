"""Small loader-order and branch regressions independent of the DOS toolchain."""
from hashlib import sha256
from struct import pack
import unittest

from check_group import actor_rows, check_board_edges, check_slot_bindings
from check_group_calls import code_map, direct_branch, pair_entries, verify_calls
from check_runtime_state import declarations
from check_netlink import check_heap
from check_group_engine import clip_bounds, shared_exits, shared_palette, shared_return
from check_group_audio import RANGES, check_vectors, locked_ranges
from check_group_order import PRIVATE, code_pointers, data_references, data_run, page_order
from check_group_input import check_intro
from check_group_layout import check_fill, pair_targets


class GroupTests(unittest.TestCase):
    def test_dos_and_dpmi_use_one_vector(self):
        fields = [dict(site=i, target=dict(external='timer_irq_'), object=1,
                       offset=0x54cfd, relative=False) for i in (97, 141)]
        check_vectors(dict(bindings=fields), 0x64cfd)
        for change in (dict(site=142), dict(object=2), dict(offset=0x54cfc), dict(relative=True),
                       dict(target=dict(external='other_'))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_vectors(dict(bindings=[fields[0], dict(fields[1], **change)]), 0x64cfd)

    def test_lock_ends_are_distinct_returns(self):
        image = bytearray(0x60000)
        fields = []
        for first, last, begin, end in RANGES:
            for key, pc, count in ((first, begin, 4), (last, end, 2)):
                site = pc - 0x10000
                image[site] = 0xc3
                fields.extend(dict(target=dict(external=key), offset=site, object=1, addend=0, relative=False)
                              for _ in range(count))
        locked_ranges(dict(bindings=fields), image, 0)
        for bad in (fields[:-1], [*fields[:-1], fields[0]], [dict(fields[0], addend=1), *fields[1:]]):
            with self.assertRaises(ValueError):
                locked_ranges(dict(bindings=bad), image, 0)
        image[fields[0]['offset']] = 0x90
        with self.assertRaises(ValueError):
            locked_ranges(dict(bindings=fields), image, 0)

    def test_private_code_requires_all_pointers_and_the_same_slide(self):
        layout = dict(start=0x2e5fc, linked_start=0x1c65c, end=0x753af)
        first = {(name, i): (1, addr - 0x10000) for name, (addr, _, count) in PRIVATE.items()
                 for i in range(count)}
        second = {k: (1, off - 0x11fa0) for k, (_, off) in first.items()}
        self.assertEqual(code_pointers(first, second, layout), 57)
        key = ('save8087', 0)
        for target in ((1, second[key][1] + 1), (2, second[key][1])):
            with self.assertRaises(ValueError):
                code_pointers(first, {**second, key: target}, layout)
        with self.assertRaises(ValueError):
            code_pointers({k: v for k, v in first.items() if k != key}, second, layout)

    def test_initialized_run_includes_the_bytes_between_and_after_pointers(self):
        old = b'--A1111BC2222D'
        new = b'A3333BC4444D'
        a, b = {3: 5, 9: 7}, {1: 5, 7: 7}

        def check(data, pointers):
            return data_run(old, data, a, pointers, 2, 14, 2)

        self.assertEqual(check(new, b), 2)
        for data in (new[1:], b'Z' + new[1:], new.replace(b'C', b'X'), new[:-1] + b'Q'):
            with self.assertRaises(ValueError):
                check(data, b)
        for pointers in ({1: 5}, {1: 5, 6: 7}, {1: 7, 7: 5}):
            with self.assertRaises(ValueError):
                check(new, pointers)

    def test_references_must_stay_inside_the_same_data_run(self):
        def count(src, dst):
            first = dict(segment=dict(size=8), placements=[dict(bindings=[dict(object=2, offset=src)])])
            other = dict(placements=[dict(bindings=[dict(site=15, object=2, offset=0),
                                                    dict(site=16, object=2, offset=dst)])])
            return data_references([('slice', first, other, 16, None)], 100, 150, 60)

        self.assertEqual(count(100, 40), 1)
        self.assertEqual(count(149, 89), 1)
        self.assertEqual(count(150, 90), 0)
        for before, after in ((100, 41), (149, 90), (99, 40)):
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                count(before, after)

    def test_intro_control_stops_before_switch_alignment(self):
        original = bytes(0x28a16) + bytes(139) + b'\xc3'
        first = dict(segment=dict(size=140), placements=[dict(address=0x38a16, bindings=[dict(site=5)])])
        second = dict(placements=[dict(address=0x10000)], publics=[dict(name='show_intro_', segment=1, offset=1654)])
        linked = bytearray(1654) + original[-140:] + b'\x8b\xc0'
        linked[1654 + 5] = 1
        check_intro(first, second, 1654, original, linked)
        for site in (0, 4, 9, 139):
            changed = bytearray(linked)
            changed[1654 + site] ^= 1
            with self.subTest(site=site), self.assertRaises(ValueError):
                check_intro(first, second, 1654, original, changed)
        with self.assertRaises(ValueError):
            check_intro(first, second, 1653, original, linked)

    def test_natural_linker_fill(self):
        image = b'\xc3\0\0\0\x90'
        self.assertEqual(check_fill(image, 0x10001, 0x10004, 4), 3)
        for data, stop, align in ((image, 4, 2), (image, 8, 4), (image[:-2], 4, 4),
                                  (b'\xc3\0\x90\0\x90', 4, 4)):
            with self.subTest(data=data, stop=stop, align=align), self.assertRaises(ValueError):
                check_fill(data, 0x10001, 0x10000 + stop, align)

    def test_runtime_pairing_preserves_class_identity_and_distance(self):
        pairs, inverse = {}, {}
        before, after = (1, 0x4ff08), (1, 0x3df68)
        pair_targets(pairs, inverse, before, after, 0x11fa0)
        pair_targets(pairs, inverse, before, after, 0x11fa0)
        pair_targets(pairs, inverse, (2, 202), (2, 820), 0x11fa0)
        for x, y in (((2, 202), (2, 821)), ((2, 203), (2, 820)),
                     ((1, 202), (2, 201)), ((1, 0x4ff09), (1, 0x3df6a))):
            with self.subTest(old=x, new=y), self.assertRaises(ValueError):
                pair_targets(pairs.copy(), inverse.copy(), x, y, 0x11fa0)

    def test_reverse_fields_only_within_a_record(self):
        order = {12: (0, 4, 0), 16: (0, 4, 1), 4: (0, 9, 2),
                 8: (1, 1, 0), 0: (1, 1, 1)}
        page = dict.fromkeys(sorted(order), 4)
        self.assertEqual(page_order(page, order), [16, 12, 4, 0, 8])

    def test_next_target_width_determines_flush(self):
        # 67 short and four long targets use 505 bytes. Exactly one
        # short target would still fit. A long one must start a block.
        order = {i: (i, 0, 0) for i in range(73)}
        page = dict.fromkeys(range(67), 2)
        page.update(dict.fromkeys(range(67, 73), 4))
        self.assertEqual(page_order(page, order), [71, 72, *range(71)])
        page[71] = 2
        self.assertEqual(page_order(page, order), [72, *range(72)])

    def test_reverse_multiple_blocks(self):
        order = {i: (i, 0, 0) for i in range(119)}
        self.assertEqual(page_order(dict.fromkeys(order, 4), order),
                         [*range(112, 119), *range(56, 112), *range(56)])

    def test_reject_wrong_width(self):
        with self.assertRaisesRegex(ValueError, 'target width'):
            page_order({0: 1}, {0: (0, 0, 0)})

    def test_mouse_call_requires_the_driver_public(self):
        call = dict(target={'external': 'reset_mouse_driver_'}, relative=True, object=1, offset=8)
        old = b'\xe8' + pack('<i', 3)
        new = b'\x90\xe8' + pack('<i', 4)
        symbols = {'initialize_mouse_': (0x10008, 0x1000a)}
        sites = [(call, dict(call, offset=10), 0x10001, 0x10002)]
        self.assertEqual(verify_calls(sites, symbols, old, new, set()),
                         ({'direct_calls': 1, 'aliased_calls': 1}, {'reset_mouse_driver_'}, {}))
        # A self-consistent branch to a stand-in must still fail.
        wrong = [(call, dict(call, offset=9), 0x10001, 0x10002)]
        with self.assertRaisesRegex(ValueError, 'Wrong call'):
            verify_calls(wrong, symbols, old, b'\x90\xe8' + pack('<i', 3), set())
        with self.assertRaisesRegex(ValueError, 'Repeated call'):
            verify_calls(sites * 2, symbols, old, new, set())

    def test_segread_exception_is_object_specific(self):
        end = b'\x8a\x02\0\0\x74'
        self.assertEqual(declarations(end, 'segread', True), [(0x8a, b'\0')])
        with self.assertRaisesRegex(ValueError, 'Unexpected segread'):
            declarations(end, 'segread', False)

    def test_ready_and_payload_calls_share_the_packet_sender(self):
        symbols = {'sendpacket_': (0x10012, 0x10017)}
        code = b'\xe8' + pack('<i', 13) + b'\xe8' + pack('<i', 8)
        other = b'\xe8' + pack('<i', 18) + b'\xe8' + pack('<i', 13)
        names = ('send_ready_packet_', 'send_packet_')
        calls = []
        for name, site in zip(names, (0x10001, 0x10006)):
            row = dict(target={'external': name}, relative=True, object=1, offset=18)
            calls.append((row, dict(row, offset=23), site, site))
        self.assertEqual(verify_calls(calls, symbols, code, other, set()),
                         ({'direct_calls': 2, 'aliased_calls': 2}, set(names), {}))
        calls[0][1]['offset'] = 22
        with self.assertRaisesRegex(ValueError, 'Wrong call'):
            verify_calls(calls, symbols, code, b'\xe8' + pack('<i', 17) + other[5:], set())

    def test_cache_calls_disambiguate_both_heap_wrappers(self):
        evidence = [dict(input=1, member=3, public=name, public_offset=offset)
                    for name, offset in [('engine_malloc_', 0), ('engine_free_', 5)] for _ in range(2)]
        proof = dict(rejected=[1, 2, 3, 4], evidence=evidence)
        heap = dict(path='engheap.obj', matches=[dict(peer_code=proof)])
        result = dict(peer_code=dict(narrowed=1), inputs=[heap])
        check_heap(result, True, linked_rejections=4, cache_member=3)
        with self.assertRaisesRegex(ValueError, 'cache call pairs'):
            check_heap(result, True, linked_rejections=4)
        evidence.pop()
        with self.assertRaisesRegex(ValueError, 'cache call pairs'):
            check_heap(result, False, linked_rejections=4, cache_member=3)

    def test_sprite_motion_must_call_the_collision_entry(self):
        call = dict(target={'external': 'set_sprite_motion_'}, relative=True, object=1, offset=16)
        sites = [(call, dict(call, offset=32), 0x10001, 0x10001)]
        old = b'\xe8' + pack('<i', 11)
        new = b'\xe8' + pack('<i', 27)
        symbols = {'move_sprite_': (0x10010, 0x10020)}
        self.assertEqual(verify_calls(sites, symbols, old, new, set()),
                         ({'direct_calls': 1, 'aliased_calls': 1}, {'set_sprite_motion_'}, {}))
        with self.assertRaisesRegex(ValueError, 'Wrong call'):
            verify_calls(sites, {'move_sprite_': (0x10010, 0x10021)}, old, new, set())
        with self.assertRaisesRegex(ValueError, 'direct call'):
            verify_calls(sites, symbols, old, old, set())

    def test_point_rotation_uses_the_complete_collision_return(self):
        tail = bytes.fromhex('83c40c5d5f5ec20c00')
        clip, rotate = 0x10000, 0x10000 + 225
        jump = clip + 216 - (rotate + 146)
        code = bytes(216) + tail + bytes(141) + b'\xe9' + pack('<i', jump)
        shared_return(code, clip, rotate)
        with self.assertRaisesRegex(ValueError, 'collision return'):
            shared_return(code[:223] + b'\x08' + code[224:], clip, rotate)
        for delta in (-1, 3, 6):
            with self.subTest(delta=delta), self.assertRaisesRegex(ValueError, 'direct call or jump'):
                shared_return(code[:-4] + pack('<i', jump + delta), clip, rotate)

    def test_startup_timer_alias_reaches_frame_reset(self):
        old = b'\xe8' + pack('<i', 11)
        new = b'\xe8' + pack('<i', 27)
        field = dict(target={'external': 'main_reset_timer_'}, relative=True, object=1, offset=16)
        sites = [(field, dict(field, offset=32), 0x10001, 0x10001)]
        targets = {'reset_frame_timing_': (0x10010, 0x10020)}
        self.assertEqual(verify_calls(sites, targets, old, new, set()),
                         ({'direct_calls': 1, 'aliased_calls': 1}, {'main_reset_timer_'}, {}))
        with self.assertRaisesRegex(ValueError, 'Wrong call'):
            verify_calls(sites, {'reset_frame_timing_': (0x10010, 0x10021)}, old, new, set())

    def test_both_slot_directions_require_their_own_targets(self):
        original = {'fwrite_': (1, 80), 'fread_': (1, 40), '_save_mode': (2, 120), '_load_mode': (2, 88)}
        linked = {name: (obj, value + 256) for name, (obj, value) in original.items()}
        providers = {name: (original[name], linked[name]) for name in original}
        symbols = {}
        check_slot_bindings(providers, original, linked, symbols)
        self.assertEqual(symbols, {'fread_': (0x10028, 0x10128), 'fwrite_': (0x10050, 0x10150)})
        for name, other in (('fread_', 'fwrite_'), ('_save_mode', '_load_mode')):
            with self.assertRaisesRegex(ValueError, 'Wrong slot provider'):
                check_slot_bindings(providers, original, {**linked, name: linked[other]}, {})
            with self.assertRaisesRegex(ValueError, 'Wrong slot provider'):
                check_slot_bindings(providers, {**original, name: original[other]}, linked, {})
        with self.assertRaisesRegex(ValueError, 'Shadowed CRT'):
            check_slot_bindings(providers, original, linked, symbols)

    def test_board_returns_and_keyboard_vector(self):
        code = bytearray(80)
        jumps = []
        for n in range(9):
            off = 1 + 5 * n
            code[off - 1:off + 4] = b'\xe9' + pack('<i', 64 - off - 4)
            jumps.append((0x10000 + off, 0x10000 + off))
        code[64:70] = bytes.fromhex('5f5e5a595bc3')
        code[45:50] = b'\xbb' + pack('<I', 72)
        irq = dict(target={'external': 'keyboard_interrupt_'}, relative=False, object=1, offset=72, addend=0)
        fields = [(irq, irq, 0x1002e, 0x1002e)]

        def check(rows, linked, sites=fields):
            check_board_edges(sites, (0x10048, 0x10048), rows, (0x10040, 0x10040), code, linked)

        check(jumps, code)
        for offset in (*range(50), *range(64, 70)):
            wrong = bytearray(code)
            wrong[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                check(jumps, wrong)
        with self.assertRaisesRegex(ValueError, 'Repeated'):
            check([jumps[1], *jumps[1:]], code)
        with self.assertRaisesRegex(ValueError, 'Missing board'):
            check(jumps[:-1], code)
        with self.assertRaisesRegex(ValueError, 'Missing board'):
            check(jumps, code, [])

    def test_renderer_uses_the_front_end_palette(self):
        group = {'_palette': (2, 0x100), '_brightness_palette': (2, 0x100)}
        shared_palette(group)
        with self.assertRaisesRegex(ValueError, 'palette'):
            shared_palette(dict(group, _palette=(2, 0x400)))
        with self.assertRaisesRegex(ValueError, 'palette'):
            shared_palette(dict.fromkeys(group, (1, 0x100)))

    def test_clip_bounds_are_distinct_scaled_view_edges(self):
        pairs = zip(('wx1', 'wx2', 'wy1', 'wy2'), ('left', 'right', 'top', 'bottom'))
        data = {}
        for i, (coord, edge) in enumerate(pairs):
            data['_' + coord] = data['_view_' + edge + '_scaled'] = (2, 4*i)
        clip_bounds(data)
        for name in data:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'clip bounds'):
                clip_bounds(dict(data, **{name: (1, data[name][1])}))
        with self.assertRaisesRegex(ValueError, 'clip bounds'):
            clip_bounds(dict.fromkeys(data, (2, 0)))
        with self.assertRaisesRegex(ValueError, 'clip bounds'):
            clip_bounds(dict(data, _wx1=data['_wy1'], _wy1=data['_wx1']))

    def test_shared_returns_require_the_exact_owner_and_cleanup(self):
        code, entries = bytearray(0x5000), {}
        # Offsets are local to this synthetic image.
        def define(name, offset):
            entries[name + '_'] = (0x10000 + offset, 0x10000 + offset)

        for n, a in (('rotatepoint', 0), ('clipinsideboxline', 0x200), ('inside', 0x400),
                     ('drawline256', 0x600), ('copytilepiece', 0xb00), ('clipmove', 0xe00),
                     ('ceilscan', 0x1200), ('getceilzofslope', 0x1900), ('getflorzofslope', 0x1b00),
                     ('getzsofslope', 0x1d00), ('cansee', 0x1f00), ('pushmove', 0x2100),
                     ('getcliplines', 0x2500), ('getzrange', 0x3500), ('preparemirror', 0x4100),
                     ('keepaway', 0x4400)):
            define(n, a)
        mutations = []
        for target, raw, sources in (
            (0x200 + 216, '83c40c5d5f5ec20c00', (142,)),
            (0x400 + 181, '83c40c5d5f5e59c3', (0x1900+43, 0x1900+257, 0x1b00+43, 0x1b00+257)),
            (0x600 + 1117, '5d5f5ec20400', (0x1d00+297,)),
            (0xb00 + 330, '5d5f5ec21000', (0x1f00+478, 0x2100+995)),
            (0xe00 + 867, '5d5f5ec21800', (0x2500+3937, 0x3500+2962, 0x4100+708)),
            (0x1200 + 1615, '83c4145d5f5e59c3', (0x4400+142,)),
        ):
            tail = bytes.fromhex(raw)
            code[target:target+len(tail)] = tail
            mutations.extend(range(target, target+len(tail)))
            for operand in sources:
                op = b'\x0f\x8f' if operand == 0x4400+142 else b'\xe9'
                code[operand-len(op):operand+4] = op + pack('<i', target - operand - 4)
                mutations.extend(range(operand-len(op), operand+4))
        shared_exits(code, entries, 1)
        for index in mutations:
            changed = code.copy()
            changed[index] ^= 1
            with self.subTest(index=index), self.assertRaises(ValueError):
                shared_exits(changed, entries, 1)

    def test_renderer_call_follows_the_video_alias(self):
        field = dict(target={'external': 'restore_engine_video_mode_'}, relative=True, object=1, offset=8)
        pairs = [(field, dict(field, offset=16), 0x10001, 0x10001)]
        old, new = b'\xe8' + pack('<i', 3), b'\xe8' + pack('<i', 11)
        targets = {'setgamemode_': (0x10008, 0x10010)}
        self.assertEqual(verify_calls(pairs, targets, old, new, set()),
                         ({'direct_calls': 1, 'aliased_calls': 1}, {'restore_engine_video_mode_'}, {}))
        with self.assertRaises(ValueError):
            verify_calls(pairs, targets, old, old, set())

    def test_actor_initializers_and_restoration_share_tile_storage(self):
        positions = {'_actor_tiles': (2, 20), '_startup_actor_tile_rows': (2, 20),
                     '_actor_health': (2, 20 + 501 * 18)}
        actor_rows(positions)
        for name, (_, address) in positions.items():
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'Separated actor'):
                actor_rows({**positions, name: (2, address + 2)})

    def test_actor_errors_and_tail_exits(self):
        def branch(name, off):
            return dict(target={'external': name}, relative=True, object=1, offset=off, addend=0)
        symbols = {'report_game_error_': (0x10012, 0x1001a)}
        old = b'\xe8' + pack('<i', 13) + b'\xe9' + pack('<i', 8)
        new = b'\xe8' + pack('<i', 21) + b'\xe9' + pack('<i', 16)
        names = ('report_sprite_event_error_', 'report_timer_error_')
        sites = [(branch(n, 18), branch(n, 26), pos, pos) for n, pos in zip(names, (0x10001, 0x10006))]
        counts, aliases, tails = verify_calls(sites, symbols, old, new, set())
        self.assertEqual(counts, dict(direct_calls=1, direct_jumps=1, error_calls=1, aliased_calls=1))
        self.assertEqual(aliases, set(names))
        self.assertEqual(tails, {'report_timer_error_': 1})
        with self.assertRaisesRegex(ValueError, 'direct call or jump'):
            verify_calls(sites, symbols, old, new[:5] + b'\xe8' + new[6:], set())
        with self.assertRaisesRegex(ValueError, 'Unpaired'):
            verify_calls(sites, {}, old, new, set())
        sites[1][1]['addend'] = 1
        with self.assertRaisesRegex(ValueError, 'Wrong call'):
            verify_calls(sites, symbols, old, new, set())

    def test_transfer_excludes_link_only_targets(self):
        text = 'Module: menuhost.obj(menuhost.c)\n0001:0000000c  loadtile_\n'
        demo = b'\xe8' + pack('<i', 2) + b'\x90\x90\xc3'
        linked = b'\xe8' + pack('<i', 7)
        span = dict(loaded_address='0x10007', bytes=1, sha256=sha256(b'\xc3').hexdigest())
        entries = {'loadtile_': [span]}
        symbols, hosts = pair_entries({'loadtile_'}, {}, code_map(text), entries, demo)
        call = dict(target={'external': 'loadtile_'}, relative=True, object=1, offset=7)
        site = (call, dict(call, offset=12), 0x10001, 0x10001)
        counts, _, _ = verify_calls([site], symbols, demo, linked, hosts)
        self.assertEqual(counts, {'host_calls': 1})
        with self.assertRaisesRegex(ValueError, 'ambiguous map'):
            pair_entries({'loadtile_'}, {}, code_map(text * 2), entries, demo)
        with self.assertRaisesRegex(ValueError, 'Changed demo'):
            pair_entries({'loadtile_'}, {}, code_map(text), entries, demo[:-1] + b'\x90')
        with self.assertRaisesRegex(ValueError, 'Shadowed public'):
            pair_entries({'loadtile_'}, symbols, code_map(text), entries, demo)

    def test_shared_sound_return_is_not_a_restored_function(self):
        code = bytes.fromhex('b8ffffffffc20800')
        defined = {'disabled_positioned_sound_': (0x10000, 0x10030)}
        mapped = {'wsayfollow_': [(0x10050, 'brdhost.obj')]}
        def resolve(data):
            return pair_entries({'wsayfollow_'}, defined, mapped, {}, data)
        self.assertEqual(resolve(code), ({'wsayfollow_': (0x10005, 0x10050)}, {'wsayfollow_'}))
        with self.assertRaisesRegex(ValueError, 'shared sound'):
            resolve(code[:6] + b'\x04\0')

    def test_direct_call(self):
        direct_branch(b'\xe8' + pack('<i', -5), 0x10001, 0x10000, 0xe8)
        direct_branch(b'\xe8' + pack('<i', 3), 0x10001, 0x10008, 0xe8)
        for code in (b'\xe9' + pack('<i', -5), b'\xe8' + pack('<i', -4), b'\xe8\xfb\xff\xff'):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, 'direct call'):
                direct_branch(code, 0x10001, 0x10000, 0xe8)


if __name__ == '__main__':
    unittest.main()
