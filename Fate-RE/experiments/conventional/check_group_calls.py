"""Pair each relative transfer with its demo entry and named WLINK provider."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from

from verify import DEMO, require


# The response files join names used in different translation units.
CALL_ALIASES = {
    '_open': 'open_',
    'absolute_long_': 'labs_',
    'activatehitag_': 'dispatch_hit_event_',
    'allocate_permanent_tile_': 'allocatepermanenttile_',
    'audio_set_pan_': 'set_sample_field_44_',
    'audio_set_volume_': 'set_sample_field_2c_',
    'classify_sector_hit_': 'is_crush_sector_',
    'clear_screen_': '_clearscreen_',
    'disable_interrupts_': '_disable_',
    'dispatch_command_': 'dispatch_main_menu_',
    'do_animations_': 'doanimations_',
    'draw_menu_entries_': 'menu_shared_return_',
    'draw_number_text_': 'draw_small_tile_text_',
    'draw_rotated_sprite_': 'dorotatesprite_',
    'draw_tile_': 'rotatesprite_',
    'enable_interrupts_': '_enable_',
    'format_listed_sprite_error_': 'sprintf_',
    'format_sprite_event_error_': 'sprintf_',
    'format_string_': 'sprintf_',
    'get_text_color_': '_gettextcolor_',
    'handle_board_sector_event_': 'trigger_crusher_on_entry_',
    'kfree_': 'engine_free_',
    'kmalloc_': 'engine_malloc_',
    'main_reset_timer_': 'reset_frame_timing_',
    'melee_distance_': 'ksqrt_',
    'melee_random_': 'rand_',
    'melee_sound_': 'play_sound_',
    'melee_start_sequence_': 'start_sequence_',
    'open_tile_art_': 'kopen4load_',
    'output_video_string_': '_outtext_',
    'play_positioned_sound_': 'wsayfollow_',
    'print_runtime_message_': 'printf_',
    'query_extender_': 'query_windows_version_',
    'random_value_': 'rand_',
    'read_driver_image_': '_dos_read_',
    'read_tile_art_': 'kread_',
    'release_exchange_block_': 'release_dos_selector_',
    'report_audio_config_error_': 'report_game_error_',
    'report_listed_sprite_error_': 'report_game_error_',
    'report_sprite_event_error_': 'report_game_error_',
    'report_timer_error_': 'report_game_error_',
    'reset_mouse_driver_': 'initialize_mouse_',
    'restore_engine_video_mode_': 'setgamemode_',
    'seek_tile_art_': 'klseek_',
    'send_packet_': 'sendpacket_',
    'send_ready_packet_': 'sendpacket_',
    'set_background_color_': '_setbkcolor_',
    'set_cursor_enabled_': '_displaycursor_',
    'set_sprite_motion_': 'move_sprite_',
    'set_text_color_': '_settextcolor_',
    'set_text_position_': '_settextposition_',
    'set_text_window_': '_settextwindow_',
    'set_video_mode_': '_setvideomode_',
    'setactivepage_': 'select_vesa_draw_page_',
    'setverts_': 'set_vga_vertical_timing_',
    'shutdown_close_art_': 'kclose_',
    'shutdown_video_backend_': 'reset_vesa_state_',
    'simulate_network_interrupt_': 'simulateint_',
    'testneighborsectors_': 'sectors_share_portal_',
    'uninitengine_': 'shutdown_video_engine_',
    'update_board_environment_': 'tagcode_',
    'video_vformat_': 'vsprintf_',
    'warpsprite_': 'teleport_sprite_',
}

# The standalone demo inventories name some entry fragments separately.
# Reuse the exact entry and its hash, including for code outside this trial.
DEMO_NAMES = {
    '__STOSB': 'fill_byte_pattern_bytes_retained_0',
    '_dos_read_': 'read_driver_image',
    'activate_sector_': 'sector_activation_entry_',
    'activate_sprite_at_player_': 'actor_shot_000_',
    'allocate_driver_memory_': 'allocate_driver_memory',
    'allocate_exchange_block_': 'allocate_dos_paragraphs',
    'allocate_permanent_tile_': 'allocatepermanenttile_',
    'chain_original_timer_': 'chain_original_timer',
    'copy_driver_record_': 'copy_driver_record',
    'copy_far_driver_interface_': 'copy_far_driver_interface',
    'driver_command_11_': 'driver_command_11',
    'fire_player_projectile_': 'player_shot_000_',
    'free_dpmi_buffer_': 'stop_real_mode_audio_service_retained_0',
    'get_driver_alias_': 'get_driver_alias',
    'install_timer_vector_': 'install_timer_vector_timer_vector_number_8a3fe_retained_0',
    'lock_memory_region_': 'lock_memory_region_dpmi_words_retained_0',
    'main_install_resource_': 'initial_load_000_',
    'main_reset_timer_': 'reset_frame_timing_',
    'malloc_': 'near_allocate_',
    'map_dpmi_buffer_': 'map_audio_physical_region',
    'melee_hitscan_': 'hit_trace_000_',
    'menu_shared_return_': 'menu_entries_saved_regs_',
    'nextpage_': 'page_display_000_',
    'query_dpmi_buffer_': 'start_real_mode_audio_service_retained_0',
    'read_driver_command_table_': 'read_driver_command_table',
    'release_dos_buffer_': 'release_dos_buffer',
    'release_driver_memory_': 'release_driver_memory',
    'render_playback_frame_': 'frame_pass_0000_',
    'restore_engine_video_mode_': 'setgamemode_display_reset_',
    'restore_timer_vector_': 'restore_timer_vector_timer_vector_number_8a4fa_retained_0',
    'start_sequence_': 'sequence_start_before_move',
    'strcat_': 'strcat_prologue_',
    'uninitengine_': 'shutdown_video_engine_',
    'unlock_memory_region_': 'unlock_memory_region_dpmi_words_retained_0',
    'update_mouse_held_sprite_': 'held_sprite_prepare',
    'update_player_motion_': 'player_entry_0_',
}
TEST_HOSTS = {'gchost.obj', 'fronthst.obj', 'menuhost.obj', 'nethost.obj',
              'synchost.obj', 'slothost.obj', 'brdhost.obj'}


def inventory():
    entries = defaultdict(list)
    for name in ('matching-routines.json', 'matching-assembly.json'):
        path = Path(__file__).resolve().parents[2] / 'tools' / 'data' / name
        table = json.loads(path.read_bytes())
        require(table['target_sha256'] == DEMO, f'Wrong demo inventory in {name}')
        for span in table['spans']:
            entries[span['symbol']].append(span)
    return entries


def original(name, entries, demo_code):
    spans = entries.get(DEMO_NAMES.get(name, name), ())
    require(len(spans) == 1, f'Missing or ambiguous demo entry for {name}')
    span, = spans
    address = int(span['loaded_address'], 16)
    start, size = address - 0x10000, span['bytes']
    require(0 <= start <= len(demo_code) - size and size > 0 and
            sha256(demo_code[start:start + size]).hexdigest() == span['sha256'],
            f'Changed demo entry for {name}')
    return address


def code_map(text):
    result = defaultdict(list)
    module = None
    for line in text.splitlines():
        if line.startswith('Module: '):
            module = line[8:].split('(')[0]
        match = re.fullmatch(r'0001:([0-9a-fA-F]{8})[*+ ]+(\S+)\s*', line)
        if match:
            require(module, 'CODE entry outside a WLINK module')
            result[match[2]].append((0x10000 + int(match[1], 16), module))
    return result


def pair_entries(names, publics, mapped, entries, demo_code):
    """Prefer paired OMF publics. Inventory spans cover the remaining destinations."""
    symbols, hosts = {}, set()
    for name in names:
        require(len(mapped.get(name, ())) == 1, f'Missing or ambiguous map entry for {name}')
        (destination, module), = mapped[name]
        if module in TEST_HOSTS:
            hosts.add(name)
        if name in publics:
            origin, expected = publics[name]
            require(name not in hosts and expected == destination, f'Shadowed public {name}')
        elif name == 'wsayfollow_':
            # The demo enters at RET 8, after the preceding MOV EAX,-1.
            # The combined test still uses a host, so give it no credit.
            start = publics['disabled_positioned_sound_'][0]
            origin = start + 5
            offset = start - 0x10000
            require(name in hosts and demo_code[offset:offset + 8] ==
                    bytes.fromhex('b8ffffffffc20800'), 'Wrong shared sound return')
        else:
            origin = original(name, entries, demo_code)
        symbols[name] = (origin, destination)
    return symbols, hosts


def direct_branch(code, operand, target, opcode):
    index = operand - 0x10000
    require(0 < index <= len(code) - 4 and code[index - 1] == opcode and
            operand + 4 + unpack_from('<i', code, index)[0] == target,
            f'Unexpected direct call or jump at {operand - 1:#x}')


def verify_calls(sites, symbols, demo_code, linked_code, hosts):
    """Handle every relative call and tail jump except the separately checked slope exits."""
    old_sites, moved, aliases = set(), set(), set()
    count, tails = Counter(), Counter()
    for x, y, old, new in sites:
        external = x['target'].get('external')
        name = CALL_ALIASES.get(external, external)
        require(name in symbols and y['target'].get('external') == external, f'Unpaired call to {name}')
        first, second = symbols[name]
        require(x['object'] == y['object'] == 1 and x['relative'] and y['relative'] and
                x.get('addend', 0) == y.get('addend', 0) == 0 and
                (0x10000 + x['offset'], 0x10000 + y['offset']) == (first, second),
                f'Wrong call to {name}')
        require(old not in old_sites and new not in moved, 'Repeated call site')
        old_sites.add(old)
        moved.add(new)
        require(0x10000 < old <= 0x10000 + len(demo_code) - 4, 'Missing demo branch')
        opcode = demo_code[old - 0x10001]
        require(opcode in (0xe8, 0xe9), f'Expected a call or jump to {name}')
        direct_branch(demo_code, old, first, opcode)
        direct_branch(linked_code, new, second, opcode)
        if external != name:
            aliases.add(external)
        if opcode == 0xe9:
            tails[external] += 1
            count['host_jumps' if name in hosts else 'direct_jumps'] += 1
        elif name in hosts:
            count['host_calls'] += 1
        else:
            count['direct_calls'] += 1
            if external != name:
                count['aliased_calls'] += 1
            if name == 'report_game_error_':
                count['error_calls'] += 1
    return count, aliases, tails


def check_transfers(sites, publics, demo_code, linked_code, mapped, returns):
    branches = [row for row in sites if row[0]['relative'] and row[0]['target'].get('external') not in returns]
    names = {x['target']['external'] for x, *_ in branches}
    require(CALL_ALIASES.keys() <= names and CALL_ALIASES.keys().isdisjoint(publics),
            'Missing or shadowed call alias')
    targets = {CALL_ALIASES.get(name, name) for name in names}
    symbols, hosts = pair_entries(targets, publics, mapped, inventory(), demo_code)
    require(len(hosts) == 16 and len(targets - hosts) == 471, 'Changed combined target set')
    count, aliases, tails = verify_calls(branches, symbols, demo_code, linked_code, hosts)
    require(aliases == CALL_ALIASES.keys() and tails == Counter(
        malloc_=1, free_=1, close_=1, report_timer_error_=1, report_game_error_=1, loadtile_=1),
        'Changed aliases or tail jumps')
    require(count == Counter(direct_calls=2119, host_calls=33, direct_jumps=6, host_jumps=0,
                             aliased_calls=165, error_calls=59), 'Incorrect combined transfer counts')
    return count
