"""Native Deer units and their external providers in the DOS/4G link."""
import json

import link_enginera as link
import mact_layout
import verify_control as control
from rdh import OBJECTS, ROOT


# DOS basename -> translation unit. The producer needs no game addresses.
UNITS = {
    "ACTOR": "actorfella",
    "CLRSPR": "clear_sprites",
    "FINDMARK": "find_actor_marker",
    "FORCEANG": "force_player_angle",
    "HITWALL": "hit_player_wall",
    "INVENT": "inventory",
    "FOOTSTEP": "is_footstep_sprite",
    "HUNTPROP": "is_hunt_prop",
    "NOANIMAL": "is_non_animal_sprite",
    "RUSTLE": "is_rustle_sprite",
    "TREE": "is_tree",
    "MARKTILE": "mark_tile",
    "CACHESPR": "cache_sprite_tiles",
    "CACHELVL": "cache_level_tiles",
    "SKIPDUMP": "play_run_skip_dump",
    "INITIAL": "read_initial_key",
    "VIEW": "scan_player_view",
    "CAMERA": "view",
    "RESIZE": "resize_view",
    "BUTTONS": "setup_game_buttons",
    "ACTLOOK": "action_lookup",
    "ACTNAME": "action_name",
    "ANALOG": "analog_lookup",
    "CFGDEFS": "config_defaults",
    "FRONT": "show_front_screens",
    "DPMITEMP": "dpmi_temp_buffer",
    "MCADJUST": "mc_adjust_allocation",
    "MCMARKST": "mc_mark_stack_failure",
    "MCMKFILE": "mc_make_tree_filename",
    "MCLCTN": "mc_format_location",
    "MCCTX": "mc_context",
    "MCRECORD": "mc_record_text",
    "MCDESCR": "mc_describe_allocation",
    "MCLGIND": "mc_log_indent",
    "MCLGOPEN": "mc_log_open",
    "MCLGCLOS": "mc_log_close",
    "MCREADOP": "mc_read_options_block",
    "MCLOADOP": "mc_load_options_file",
    "MCPARSE": "mc_parse_options",
    "MCERRNAM": "mc_error_name",
    "MCPRTLN": "mc_print_line",
    "GAMEINIT": "set_game_defaults",
    "CHMENU": "change_menu",
    "GETMENU": "get_current_menu",
    "ESCREL": "escape_key_released",
    "RESETMNU": "reset_menu_state",
    "BINSCREN": "binscreen",
    "SETFOG": "set_fog",
    "SHOTAMMO": "get_shotgun_ammo",
    "RIFLAMMO": "get_rifle_ammo",
    "PISTAMMO": "get_pistol_ammo",
    "BOWAMMO": "get_bow_ammo",
    "MENUSET": "bar",
    "TEXTIN": "read_text_entry",
    "TICTOG": "toggle_tics",
    "GETANIM": "get_animation_goal",
    "SETANIM": "set_animation",
    "DIST2D": "sprite_distance_2d",
    "DIST3D": "sprite_distance_3d",
    "SECTORZ": "update_sector_z",
    "VALIDSEC": "valid_hunt_sector",
    "SCREEN": "write_text_screen",
    "DECIMAL": "draw_decimal_text",
    "MENUBG": "draw_menu_background",
    "DRAWBACK": "draw_background",
    "RANGE": "draw_range_score",
    "RETICLE": "draw_scope_reticle",
    "SMALLTXT": "draw_small_uppercase_text",
    "SMALLFLG": "draw_small_uppercase_text_with_flags",
    "DIGITS": "draw_text_fixed_digits",
    "TEXTPAIR": "draw_text_pair",
    "QUOTES": "draw_quotes",
    "SETQUOTE": "set_player_quote",
    "GLYPH": "draw_text_through_selected_glyph",
    "MENUTEXT": "menu_text",
    "MYOSPAL": "myospal",
    "MYOSPALS": "myospalsb",
    "COUNTER": "next_counter",
    "TMSTART": "start_game_timer",
    "TMSTOP": "stop_game_timer",
    "RD2PAL": "rd2myospal",
    "RD3PAL": "rd3myospal",
    "RDPAL": "rdmyospal",
    "AGEDEER": "age_deer_tracks",
    "AGEBOAR": "age_boar_tracks",
    "HUNTWIND": "get_hunt_wind_angle",
    "HUNCLOCK": "update_hunt_clock",
    "TIMER0": "acquire_hunt_timer0",
    "TIMER1": "acquire_hunt_timer1",
    "TIMER2": "acquire_hunt_timer2",
    "TIMER3": "acquire_hunt_timer3",
    "TOGMAP": "toggle_hunt_map",
    "RESETMAP": "reset_hunt_map",
    "RANTIME": "set_range_time",
    "RANCLOCK": "draw_range_clock",
    "ADDSCORE": "add_range_score",
    "RESETSTA": "reset_hunt_status",
    "FLAGSTAT": "flag_hunt_status",
    "REDRAW": "redraw_hunt_status",
    "GETDECOY": "get_decoy_count",
    "CLRDECOY": "reset_hunt_decoys",
    "DECOYS": "draw_decoy_count",
    "CEILSPAC": "ceiling_space",
    "FLORSPAC": "floor_space",
    "GETTIME": "get_time",
    "SCORE": "set_hunt_score",
    "SCOPE": "initialize_hunt_scope",
    "FRAGCLR": "clear_frags",
    "WEAPINIT": "reset_weapons",
    "INVENTRY": "reset_inventory",
    "PRESTATS": "reset_pre_stats",
    "SPRQUEUE": "insert_sprite_queue",
    "PALFADE": "palette_fade",
    "NOISE": "made_noise",
    "WAKEUP": "wake_up",
    "MYOS": "myos",
    "BADGUY": "badguy",
    "BADPIC": "badguypic",
    "HITDST": "hit_sprite_distance",
    "FARANGLE": "furthest_angle",
    "FARPOINT": "furthest_can_see_point",
    "INCANG": "get_inc_angle",
    "ALTERANG": "alter_angle",
    "ICRC": "init_crc",
    "GCRC": "get_crc",
    "SCPSPR": "initialize_scope_sprites",
    "WATERINI": "initialize_water_sprites",
    "KILLINFO": "draw_kill_info",
    "HUNTMAP": "draw_hunt_map",
    "MIRRINIT": "initialize_hunt_mirrors",
    "FEEDINIT": "initialize_hunt_feedback",
    "OVERMAP": "draw_overhead_map",
    "RANDOM": "select_random",
    "STORSLOT": "store_slot",
    "TGTSPEED": "random_target_speed",
    "TARGINIT": "initialize_range_targets",
    "RANDSPOT": "random_spot",
    "RANDPCT": "random_percent_byte",
    "TRPHYOK": "is_trophy_eligible",
    "REQHUNT": "set_hunt_request",
    "GETPAUSE": "get_hunt_pause",
    "TOGPAUSE": "toggle_hunt_pause",
    "RNDSCORE": "random_score_fraction",
    "MOVESPR": "move_sprite_engine",
    "MOVEVEL": "move_sprite_velocity",
    "GLOBALZ": "get_global_z",
    "FALL": "make_it_fall",
    "DUMMY": "move_dummy_players",
    "SNDSTART": "sound_startup",
    "SNDSTOP": "sound_shutdown",
    "MUSSTART": "music_startup",
    "MUSSTOP": "music_shutdown",
    "SNDALLOC": "audio_get_memory",
    "SNDFREE": "audio_free_memory",
    "SOUNDCB": "sound_callback",
    "SNDLOCK": "clear_sound_locks",
    "FINDPLYR": "find_player_distance",
    "PLYRDIST": "find_other_player_distance",
    "PLYRSECT": "check_player_sector",
    "SETINTER": "set_interpolation",
    "DELINTER": "stop_interpolation",
    "UPDINTER": "update_interpolations",
    "DOINTER": "do_interpolations",
    "RSTINTER": "restore_interpolations",
    "SETSEC": "set_sector_interpolation",
    "CLRSEC": "clear_sector_interpolation",
    "WALLMOVE": "move_sector_walls",
    "HUNTKEYS": "handle_hunt_keys",
    "FIFORST": "clear_fifo",
    "PREDICT": "predict_movement",
    "CORRECT": "correct_predicted_movement",
    "TIMEREST": "reset_time_vars",
    "NETTIME": "set_packet_timeout",
    "SPECIAL": "is_special",
    "ALTTOKEN": "is_alt_token",
    "GETLABEL": "get_label",
    "KEYWORD": "keyword",
    # Original empty and constant-return game entries, in executable order.
    "WALLSW": "wall_switch_check",
    "UNSHKEY": "nonshared_keys",
    "GAME7EMP": "game7_empty_entry",
    "STARTEMP": "startup_empty_entry",
    "STARTEND": "startup_empty_tail",
    "CYCLERS": "move_cyclers",
    "PREWEAP": "empty_before_weapons",
    "MOVEWEAP": "move_weapons",
    "PLAYEMP": "empty_player_entry",
    "BIKEIN": "get_motorcycle_input",
    "BOATIN": "get_boat_input",
    "INCZERO": "player_increment_zero",
    "INVZERO": "player_inventory_zero",
    "INCEMPTY": "player_increment_empty",
    "HASKEY": "player_has_key",
    "CACHEGD": "cache_good_sprites",
    "CDSTOP": "shutdown_cdrom",
    "CDSTART": "startup_cdrom",
    "CDSTUB1": "cdrom_stub_2fde0",
    "CDSTUB2": "cdrom_stub_2fde8",
    "CDINT": "cd_real_interrupt",
    "CDALLOC": "cd_allocate_dos",
    "CDFREE": "cd_free_dos",
    "CDDETECT": "detect_cdrom",
    "CDDRIVE": "is_cd_drive",
    "CDENUM": "enumerate_cd_drives",
    "CDFIND": "find_cd_file",
    "CDCHECK": "check_game_cd",
    "NETINIT": "init_multiplayers",
    "LOGOFF": "send_logoff",
    "SENDPKT": "send_packet",
    "DOPKTS": "do_send_packets",
    "MULTIFN": "generic_multi_function",
    "NETDONE": "uninit_multiplayers",
    "LOGON": "send_logon",
    "OUTSIZE": "get_output_circle_size",
    "SOCKET": "set_socket",
    "FLUSHPKT": "flush_packets",
    "MCGUARD": "mc_uses_guards",
    "MCFREEOP": "mc_is_free_operation",
    "MCEXNOP": "mc_exception_noop",
    "MCBTNOP": "mc_bootstrap_noop",
    "MCRPNOP": "mc_report_noop",
    "MCMARK": "mark_handle_store",
    "MCDISK": "mc_tree_disk_rocket",
    "MCTERR": "mc_tree_error_text",
    "MCTCOUNT": "mc_tree_count",
    "MCTSTAT": "mc_tree_status",
    "MCCALL": "handle_noop",
    "MCCURFIL": "mc_current_file",
    "MCCURLIN": "mc_current_line",
    "MCIFILE": "mc_get_initial_file",
    "MCILINE": "mc_get_initial_line",
    "MCGETOP": "mc_get_operation",
    "MCGETST": "mc_get_status",
    "MCACTREC": "mc_get_active_record",
    "MCLASTS": "mc_get_last_source",
    "MCLASTOP": "mc_get_last_operation",
    "MCACOUNT": "mc_allocation_count",
    "MCADDED": "mc_added_bytes",
    "MCREMOV": "mc_removed_bytes",
    "MCALLOCN": "mc_allocation_calls",
    "MCFREEN": "mc_free_calls",
    "MCERRORS": "mc_error_bits",
    "MCLEAK": "mc_leak_bytes",
    "MCMSGON": "mc_message_active",
    "MCFLUSH": "mc_flush_stream",
    "MCINITNO": "mc_default_initialization",
    "MCFINNO": "mc_default_final_callback",
    "MCHEAP": "mc_validate_heap",
    "MCCMP": "default_handle_compare",
    "MCNEST": "mc_is_nested",
    "MCACTIVE": "mc_is_active",
    "MCLOGON": "mc_is_logging",
    "MCAUTOFL": "mc_log_autoflush",
    "MCPATH": "mc_basename",
    "MCWAIT": "mc_wait_tick",
    "MCROCKET": "mc_rocket_mode",
    "MCRPTREC": "mc_reportable_record",
    "MCCHECK": "mc_is_checking",
    "MCLOGEN": "mc_logging_enabled",
    "MCSMALL": "mc_near_pointer_small",
    "MCWORDS": "insert_handle_words",
    "MCNEAR": "mc_reset_near_null",
    "MCFAR": "mc_reset_far_null",
    "MCNULLS": "mc_reset_nulls",
    "MCENDOP": "mc_end_operation",
    "MCINSTK": "mc_in_stack",
    "MCCLRSTK": "mc_clear_stack_failure",
    "MCSETVEC": "mc_set_vector",
    "MCSETHP": "mc_set_heap_handler",
    "MCSETFN": "mc_set_final_callback",
    "MCORIGIN": "mc_origin_prefix",
    "MCOPNAME": "mc_operation_name",
    "MCINITAL": "mc_initialize_allocation",
}

# Data and BSS providers are required but earn no code credit.
STATE_UNITS = {
    "HLOGTXT": "hunt_log_text",
    "HSNDTXT": "hunt_sound_text",
    "TROPTXT": "trophy_text",
    "HACTTXT": "hunt_action_text",
    "HWLDTXT": "hunt_world_text",
    "HSTSTXT": "hunt_status_text",
    "HUNTVARS": "hunt_bss",
    "MCHPMSG": "mc_heap_text",
    "MCLGMSG": "mc_log_text",
    "MCDPMSG": "mc_exception_text",
    "MCOPMSG": "mc_options_text",
    "MCVRMSG": "mc_version_text",
    "MCLOGDEF": "mc_log_default",
    "MCENV": "mc_environment",
    "MCLGVAR": "mc_log_bss",
    "MCCTXBUF": "mc_context_bss",
    "MCPAT": "mc_guard_pattern",
    "KEYDEFS": "default_bindings",
    "LVLTEXT": "level_entry_text",
    "LVLSTATE": "level_state",
    "DPMIDEF": "dpmi_state",
    "MCUNDEF": "mc_unknown_error",
    "MCLNFMT": "mc_line_text",
    "LVLVARS": "level_bss",
    "MCERRTAB": "mc_error_names",
    "MNUDEFS": "menu_defaults",
    "MNUSTATE": "menu_state",
    "FOGDEFS": "fog_defaults",
    "WEAPDEFS": "weapon_defaults",
    "TEXTFILE": "text_screen",
    "MCTFMT": "mc_tree_formats",
    "MCTDEF": "mc_tree_defaults",
    "MCTMSG": "mc_tree_messages",
    "MCCBACK": "mc_callbacks",
    "MCSTATE": "mc_state",
    "MCMSGS": "mc_message_state",
    "MCSTORE": "mc_handle_state",
    "MCNULLV": "mc_null_bss",
    "MCHEAPV": "mc_heap_state",
    "MCSTKBSS": "mc_stack_bss",
    "MCOPHOOK": "mc_operation_hooks",
    "MCFNHOOK": "mc_final_hook",
    "MCRPTSTR": "mc_report_strings",
    "MCTRCSTR": "mc_trace_strings",
    "MCOPBUF": "mc_operation_bss",
    "MCRPTBSS": "mc_report_bss",
    "CDTEXT": "cd_text", "CDDEF": "cd_defaults",
    "HUNTDATA": "hunt_state", "SCORDATA": "score_state", "SCOPDATA": "scope_state",
    "CFGSTATE": "game_configuration_defaults", "CONWORDS": "script_keywords",
    "ACTNAMES": "action_names", "CFGTEXT": "config_text",
    "INPUTDEF": "input_defaults", "PKTDEF": "packet_defaults",
    "PKTTEXT": "packet_text", "PKTVARS": "packet_bss",
    "GAMEVARS": "game_bss", "GAMEDEF": "game_defaults", "HUNTDEF": "hunt_defaults",
}
SOURCES = {**UNITS, **STATE_UNITS}

# WMAKE compiles each source once. The exact linker checks each entry separately.
SHARED = {group[0][0]: group for group in control.SHARED_C_GROUPS if group[0][0] in UNITS.values()}
MEMBERS = {stem: tuple(row[0] for row in SHARED[stem]) if stem in SHARED else (stem,)
           for stem in UNITS.values()}
CODE_STEMS = tuple(member for group in MEMBERS.values() for member in group)

# MemCheck is an independent client of CLIB. Match each Watcom public in
# the named member, including fopen which does not start at offset zero.
MC_RUNTIME = {
    "_mc_format_text": ("sprintf", "sprintf_"),
    "_mc_io_open": ("open", "open_"),
    "_mc_runtime_label": ("printf", "printf_"),
    "mc_close_stream_": ("fclose", "fclose_"),
    "mc_compare_far_": ("fmemcmp", "_fmemcmp_"),
    "mc_compare_strings_": ("stricmp", "stricmp_"),
    "mc_copy_far_text_": ("fstrcpy", "_fstrcpy_"),
    "mc_file_access_": ("accss", "access_"),
    "mc_find_character_": ("strchr", "strchr_"),
    "mc_get_environment_": ("getenv", "getenv_"),
    "mc_io_close_": ("close", "close_"),
    "mc_io_read_": ("read", "read_"),
    "mc_open_stream_": ("fopen", "fopen_"),
    "mc_put_string_": ("fputs", "fputs_"),
    "mc_raw_allocate_": ("nmalloc", "_nmalloc_"),
    "mc_string_length_": ("strlen", "strlen_"),
    "mc_write_bytes_": ("memcpy", "memcpy_"),
}

ALIASES = {
    **{key: symbol for key, (_, symbol) in MC_RUNTIME.items()},
    "mc_current_operation_": "mc_get_last_operation_",
    "_packed_player": "_numplayers",  # signed myconnectindex in the high word
    "_mc_stack_state": "_mc_stack_flags",  # Low byte of the bootstrap's flags word.
    "config_clock_": "clock_",
    "get_angle_": "getangle_",
    "_character_class": "__IsTable",
    "compare_text_": "strcmp_",
    "game_random_": "select_random_",
    "hunt_random_": "select_random_",
    "change_sprite_status_": "changespritestat_",
    "_map_sectors": "_show2dsector",
    "_map_walls": "_show2dwall",
    "_screenpeek": "_view_player",
    "draw_line_": "drawline256_",
    "_sprites": "_sprite",
    "_needed_tiles": "_gotpic",
    "_last_scan": "_KB_LastScan",
    "_key_status": "_KB_KeyDown",
    "get_key_": "KB_Getch_",
    "key_waiting_": "KB_KeyWaiting_",
    "define_control_flag_": "CONTROL_DefineFlag_",
    "get_zs_of_slope_": "getzsofslope_",
    "clip_move_": "clipmove_",
    "get_z_range_": "getzrange_",
    "push_move_": "pushmove_",
    "update_sector_": "updatesector_",
    "get_floor_z_": "getflorzofslope_",
    "get_ceiling_z_": "getceilzofslope_",
    "_rdnk_friction": "_rdnkfriction",
    "can_see_": "cansee_",
    "_sectors": "_sector",
    "_walls": "_wall",
    "long_to_string_": "ltoa_",
    "_screen_height": "_ydim",
    "_screen_width": "_xdim",
    "rotate_sprite_": "rotatesprite_",
    "upper_character_": "toupper_",
    "to_upper_": "toupper_",
    "_tile_width": "_tilesizx",
    "_tile_height": "_tilesizy",
    "make_palette_lookup_": "makepalookup_",
    "_tile_data": "_waloff",
    "_tile_offsets": "_waloff",
    "_headsprite_sector": "_headspritesect",
    "_nextsprite_sector": "_nextspritesect",
    "allocate_tile_": "allocatepermanenttile_",
    "_view_x1": "_windowx1",
    "_view_y1": "_windowy1",
    "_view_x2": "_windowx2",
    "_view_y2": "_windowy2",
    "_window_x1": "_windowx1",
    "_window_y1": "_windowy1",
    "_window_x2": "_windowx2",
    "_window_y2": "_windowy2",
}
AUDIO_HOOKS = {"SNDALLOC": "USRHOOKS_GetMem_", "SNDFREE": "USRHOOKS_FreeMem_"}
PROVIDERS = {
    r"crt\sprintf.obj": ("sprintf_",),
    r"crt\fclose.obj": ("fclose_",),
    r"crt\fmemcmp.obj": ("_fmemcmp_",),
    r"crt\fstrcpy.obj": ("_fstrcpy_",),
    r"crt\accss.obj": ("access_",),
    r"crt\strchr.obj": ("strchr_",),
    r"crt\getenv.obj": ("getenv_",),
    r"crt\read.obj": ("read_",),
    r"crt\fopen.obj": ("fopen_",),
    r"crt\fputs.obj": ("fputs_",),
    r"crt\nmalloc.obj": ("_nmalloc_",),
    r"crt\memcpy.obj": ("memcpy_",),
    r"game\mcadjust.obj": (
        "MC_ADJUST_ALLOCATION", "MC_UNADJUST_ALLOCATION", "MC_RAISE", "MC_WRITE_GUARD", "MC_TEST_GUARD",
    ),
    r"game\mclctn.obj": ("MC_FORMAT_LOCATION",),
    r"game\mcopname.obj": ("MC_OPERATION_NAME",),
    r"game\mcrecord.obj": ("MC_RECORD_TEXT",),
    r"game\mcctxbuf.obj": ("_mc_context_buffer",),
    r"game\mcenv.obj": ("_mc_environment",),
    r"game\mcpat.obj": ("_mc_guard_pattern",),
    r"game\mclogdef.obj": ("_mc_log_filename",),
    r"game\mclgvar.obj": ("_mc_log_stream",),
    r"game\mcreadop.obj": ("_mc_read_options_block",),
    r"game\mchpmsg.obj": (
        "_mc_text_file_line", "_mc_text_startup", "_mc_text_context", "_mc_text_record",
    ),
    r"game\mclgmsg.obj": ("_mc_text_indent", "_mc_text_detail"),
    r"game\mcopmsg.obj": ("_mc_text_fast", "_mc_text_options_line", "_mc_text_invalid_options"),
    r"game\mctfmt.obj": (
        "_mc_default_directory", "_mc_tree_extension", "_mc_tree_probe_format", "_mc_tree_name_format",
    ),
    r"game\mcloadop.obj": ("mc_load_options_file_",),
    r"game\mcorigin.obj": ("mc_origin_prefix_",),
    r"game\mcwait.obj": ("mc_wait_tick_",),
    r"game\mclastop.obj": ("mc_get_last_operation_",),
    r"audio\fx_man.obj": (
        "FX_SetupSoundBlaster_", "FX_Init_", "FX_Shutdown_", "FX_SetVolume_",
        "FX_GetReverseStereo_", "FX_SetReverseStereo_", "FX_ErrorString_", "FX_SetCallBack_",
    ),
    r"audio\music.obj": (
        "MUSIC_Init_", "MUSIC_Shutdown_", "MUSIC_SetVolume_", "MUSIC_ErrorString_", "_MUSIC_ErrorCode",
    ),
    r"mact\util_lib.obj": ("Error_", "SafeMalloc_", "SafeFree_"),
    r"mact\task_man.obj": ("TS_ScheduleTask_", "TS_Dispatch_", "TS_Terminate_", "TS_Shutdown_"),
    r"game\counter.obj": ("next_counter_",),
    r"game\soundcb.obj": ("sound_callback_",),
    r"game\sndalloc.obj": ("USRHOOKS_GetMem_",),
    r"game\sndfree.obj": ("USRHOOKS_FreeMem_",),
    r"game\mcmark.obj": ("mark_handle_store_",),
    r"game\mcstate.obj": (
        "_mc_flags0", "_mc_flags1", "_mc_near_extent", "_mc_far_extent", "_mc_guard_width", "_mc_total_added", "_mc_total_removed",
        "_mc_allocation_sequence", "_mc_add_count", "_mc_remove_count", "_mc_leaked_bytes",
        "_mc_initial_file", "_mc_initial_line", "_mc_operation", "_mc_file", "_mc_line",
        "_mc_last_operation", "_mc_suppressed", "_mc_status", "_mc_error_bits_value",
        "_mc_active_record", "_mc_trace_flags", "_mc_extra_flags", "_mc_last_source",
        "_mc_enabled", "_mc_depth", "_mc_severity", "_mc_callback_depth",
    ),
    r"game\mcmsgs.obj": ("_mc_message_busy",),
    r"game\mcstore.obj": ("_active_handle",),
    r"game\mcstkbss.obj": ("_mc_stack_flags",),
    r"game\mcheapv.obj": ("_mc_heap_pending",),
    r"game\mcophook.obj": ("_mc_end_callback",),
    r"game\mcfnhook.obj": ("_mc_final_callback",),
    r"game\mcrptstr.obj": (
        "_mc_normal_prefix", "_mc_suppressed_prefix", "_mc_nested_prefix", "_mc_msg_options",
    ),
    r"game\mctrcstr.obj": ("_mc_operation_names",),
    r"game\mcopbuf.obj": ("_mc_operation_buffer",),
    r"game\mcpath.obj": ("MC_BASENAME",),
    r"game\mcguard.obj": ("MC_USES_GUARDS",),
    r"crt\fstrlen.obj": ("_fstrlen_",),
    r"crt\fmemcpy.obj": ("_fmemcpy_",),
    r"crt\fmemset.obj": ("_fmemset_",),
    r"game\mcexnop.obj": ("mc_exception_noop_",),
    r"game\mcfinno.obj": ("mc_default_final_callback_",),
    r"crt\crwd386.obj": ("__STACKLOW", "__STACKTOP"),
    r"crt\d_setvec.obj": ("_dos_setvect_",),
    r"game\mcnullv.obj": ("_mc_far_null_word", "_mc_near_null_word"),
    r"game\mcnear.obj": ("mc_reset_near_null_",),
    r"game\mcfar.obj": ("mc_reset_far_null_",),
    r"crt\flush.obj": ("__flush_",),
    r"crt\nheapwal.obj": ("_nheapwalk_",),
    r"crt\strlen.obj": ("strlen_",),
    r"crt\time.obj": ("time_",),
    r"game\mcerrtab.obj": ("_mc_error_names",),
    r"game\mcundef.obj": ("_mc_unknown_error",),
    r"game\mclnfmt.obj": ("_mc_line_format",),
    r"game\dpmidef.obj": ("_dpmi_buffer",),
    r"game\lvlvars.obj": ("_level_names",),
    r"game\lvlstate.obj": ("_lastlevel",),
    r"game\lvltext.obj": (
        "_user_map_text", "_last_level_text", "_last_level_name", "_entering_text", "_loading_text",
    ),
    r"game\palfade.obj": ("palette_fade_",),
    r"game\menutext.obj": ("menu_text_",),
    r"game\resize.obj": ("resize_view_",),
    r"game\mctmsg.obj": ("_mc_tree_error_strings",),
    r"game\mctdef.obj": ("_mc_tree_count_value", "_mc_tree_status_value", "_mc_filename_sequence"),
    r"game\mccall.obj": ("_handle_noop",),
    r"game\cdint.obj": ("cd_real_interrupt_",),
    r"game\cdalloc.obj": ("cd_allocate_dos_",),
    r"game\cdfree.obj": ("cd_free_dos_",),
    r"game\cddetect.obj": ("detect_cdrom_",),
    r"game\cddrive.obj": ("is_cd_drive_",),
    r"game\cdenum.obj": ("enumerate_cd_drives_",),
    r"game\cdfind.obj": ("find_cd_file_",),
    r"game\cddef.obj": ("_cd_available",),
    r"game\cdtext.obj": (
        "_cd_name", "_cd_prompt1", "_cd_prompt2", "_cd_prompt3", "_cd_prompt4", "_cd_prompt_end",
    ),
    r"crt\segread.obj": ("segread_",),
    r"crt\int386.obj": ("int386_",),
    r"crt\intx386.obj": ("int386x_",),
    r"crt\set386.obj": ("memset_",),
    r"crt\drive386.obj": ("_dos_getdrive_", "_dos_setdrive_"),
    r"crt\open.obj": ("open_",),
    r"crt\close.obj": ("close_",),
    r"crt\kbhit.obj": ("kbhit_",),
    r"crt\getch.obj": ("getch_",),
    r"crt\printf.obj": ("printf_",),
    r"crt\flushall.obj": ("flushall_",),
    r"game\sectorz.obj": ("update_sector_z_",),
    r"crt\istable.obj": ("__IsTable",),
    r"crt\cmp386.obj": ("strcmp_",),
    r"game\alttoken.obj": ("is_alt_token_",),
    r"game\conwords.obj": ("_con_keywords",),
    r"game\actnames.obj": ("_action_names",),
    r"game\cfgtext.obj": ("_cfg_turning", "_cfg_strafing", "_cfg_moving", "_cfg_looking"),
    r"crt\stricmp.obj": ("stricmp_",),
    r"crt\argcv386.obj": ("__argc", "__argv"),
    r"crt\atol.obj": ("atol_",),
    r"crt\strtok.obj": ("strtok_",),
    r"game\icrc.obj": ("init_crc_",),
    r"game\gcrc.obj": ("get_crc_",),
    r"game\sendpkt.obj": ("send_packet_",),
    r"game\dopkts.obj": ("do_send_packets_",),
    r"game\pktdef.obj": ("_timeoutcount", "_resendagaincount", "_bakpacketplc"),
    r"game\pkttext.obj": ("_network_option",),
    r"game\pktvars.obj": (
        "_bakpacketbuf", "_bakpacketlen", "_bakpacketptr", "_errorgotnum", "_errorresendnum",
        "_gcom", "_incnt", "_outcntend", "_outcntplc", "_regs",
    ),
    r"game\mnudefs.obj": ("_probey", "_lastprobey", "_last_threehundred"),
    r"game\mnustate.obj": ("_escape_latch", "_menu_actor"),
    r"game\fogdefs.obj": ("_fog_colors", "_fog_initialized"),
    r"game\textfile.obj": ("_text_screen_file",),
    r"game\weapdefs.obj": ("_shotgun_ammo", "_rifle_ammo", "_pistol_ammo", "_bow_ammo"),
    "cache1d.obj": ("kopen4load_", "kread_", "kclose_"),
    "engine.obj": (
        "_palette", "_palookup", "clearview_", "nextpage_",
        "_gotpic", "_headspritesect", "_headspritestat", "_nextspritesect", "_nextspritestat",
        "_numsectors", "_numwalls", "_picanm", "_randomseed", "_sector",
        "_show2dsector", "_show2dwall", "_sintable", "_sprite", "_tilesizx", "_tilesizy", "_totalclock",
        "_vgacompatible", "_vidoption", "_waloff", "_wall", "_windowx1",
        "_windowx2", "_windowy1", "_windowy2", "_xdim", "_ydim", "_yxaspect", "drawline256_", "getzsofslope_",
        "changespritesect_", "changespritestat_", "clipmove_", "deletesprite_", "dragpoint_", "getzrange_",
        "getceilzofslope_", "getflorzofslope_", "pushmove_", "updatesector_",
        "rotatepoint_", "setbrightness_", "setsprite_", "setview_", "flushperms_", "makepalookup_",
        "allocatepermanenttile_", "cansee_", "getangle_", "hitscan_", "inside_", "krand_", "rotatesprite_",
    ),
    r"mact\control.obj": ("CONTROL_DefineFlag_",),
    r"mact\keyboard.obj": (
        "_KB_LastScan", "_KB_KeyDown", "KB_Getch_", "KB_KeyWaiting_", "KB_FlushKeyboardQueue_",
    ),
    r"mact\mathutil.obj": ("FindDistance2D_", "FindDistance3D_"),
    r"crt\clockxib.obj": ("clock_",),
    r"crt\rand.obj": ("rand_", "srand_"),
    r"crt\toupper.obj": ("toupper_",),
    r"game\cachespr.obj": ("cache_sprite_tiles_",),
    r"game\random.obj": ("select_random_",),
    r"game\menubg.obj": ("draw_menu_background_",),
    r"game\view.obj": ("scan_player_view_",),
    r"game\farangle.obj": ("furthest_angle_",),
    r"game\incang.obj": ("get_inc_angle_",),
    r"game\tgtspeed.obj": ("random_target_speed_",),
    r"game\huntdef.obj": (
        "_random_initialized", "_hunt_key_step", "_hunt_pause", "_hunt_request", "_hunt_request_value",
    ),
    r"game\togmap.obj": ("toggle_hunt_map_",),
    r"game\tictog.obj": ("toggle_tics_",),
    r"game\textpair.obj": ("draw_text_",),
    r"game\getdecoy.obj": ("get_decoy_count_",),
    r"game\huntdata.obj": (
        "_decoy_clock", "_decoy_count", "_hunt_minutes", "_hunt_seconds", "_hunt_subsecond",
        "_hunt_ticks", "_kill_distance", "_kill_icon", "_kill_weight", "_map_enabled", "_range_minutes",
        "_range_hits", "_range_score", "_range_seconds", "_range_state", "_range_tick_clock", "_status_flags",
        "_timer0", "_timer1", "_timer2", "_timer3", "_wind_angle",
        "_idle_speech_clock", "_event_speech_clock", "_last_speech_clock",
    ),
    r"game\scordata.obj": ("_current_score",),
    r"game\scopdata.obj": ("_scope_width", "_scope_height", "_water_count", "_water_phase"),
    r"game\gamevars.obj": tuple(control.GAME_BSS),
    r"game\cfgstate.obj": (
        "_board_filename", "_camera_distance", "_camera_clock", "_serial_game", "_timer_handle",
        "_input_length", "_show_tics",
    ),
    r"game\weapinit.obj": ("reset_weapons_",),
    r"game\inventry.obj": ("reset_inventory_",),
    r"game\gamedef.obj": (
        "_rdnkfriction", "_spriteqamount", "_bufferjitter", "_interpolation_count", "_interpolation_fixed_count", "_WindTime", "_WindDir",
        "_word_119BD8", "_BellTime", "_word_119BE0", "_word_119BE2",
    ),
    r"game\setinter.obj": ("set_interpolation_",),
    r"game\delinter.obj": ("stop_interpolation_",),
    r"game\predict.obj": ("predict_movement_",),
    r"game\movespr.obj": ("move_sprite_engine_",),
    r"game\movevel.obj": ("move_sprite_velocity_",),
    r"game\ceilspac.obj": ("ceiling_space_",),
    r"game\florspac.obj": ("floor_space_",),
    r"game\badguy.obj": ("badguy_",),
    r"game\scpspr.obj": ("initialize_scope_sprites_",),
    r"crt\ltoa.obj": ("ltoa_",),
}

# The dispatch table precedes the entry and has one address per case.
PREFIX_DATA = {"INITIAL": 35 * 4, "HUNTKEYS": 6 * 4, "NETINIT": len(control.MMULTI_DELIMITERS)}


def sources():
    root = ROOT / "src"
    files = {"GAME/" + tag + ".C": (root / (stem + ".c")).read_text(encoding="ascii")
             for tag, stem in SOURCES.items()}
    for stem in SOURCES.values():
        for source, alias in control.C_COMPILE_INCLUDE_FILES.get(stem, ()):
            path = "GAME/" + alias.upper()
            text = (root / source).read_text(encoding="ascii")
            if files.setdefault(path, text) != text:
                raise ValueError(f"Conflicting DOS include for {stem}: {alias}")
    files["GAME/MAKEFILE"] = (root / "conventional/game.mak").read_text(encoding="ascii")
    files["GAME.RSP"] = (root / "conventional/game.rsp").read_text(encoding="ascii")
    return files


def expand_game_objects(objects):
    """Reuse the WMAKE object only for wrappers that still include its entire source."""
    owners = {name: owner for owner, group in SHARED.items() for name, _, _ in group[1:]}
    names = (*SHARED, *owners)
    shared = control.shared_c_objects(
        [ROOT / "src" / (name + ".c") for name in names],
        {name: control.compiler_flags(name) for name in names}, control.C_COMPILE_INCLUDE_FILES)
    if shared != owners:
        raise ValueError("Shared game source or compiler flags differ")
    return {**objects, **{name: objects[owner] for name, owner in owners.items()}}


def placements():
    """Require contiguous original spans, including every entry in a shared object."""
    spans = {name: (base, length) for name, base, length, _ in control.CODE}
    result = {}
    for tag, stem in UNITS.items():
        base, size = spans[stem][0], 0
        for name in MEMBERS[stem]:
            if (name in control.C_CODE_PATCHES or name in control.C_ASM_GUARDS
                    or name in control.C_FRAME_SLOT_PATCHES
                    or name in control.C_PADDING_SYMBOLS
                    or (name in control.SHARED_C_REFS) != (stem in SHARED)):
                raise ValueError(f"Not a complete unpatched game unit: {name}")
            if spans[name][0] != base + size:
                raise ValueError(f"Non-contiguous native game entries: {stem}")
            size += spans[name][1]
        result[tag] = base, size
    return result


def bind_imports(tables):
    """Check canonical providers first. WLINK reports only the canonical spelling."""
    _, symbols, exports = tables
    for provider, names in PROVIDERS.items():
        for name in names:
            address = symbols.get(provider, {}).get(name)
            if address is None or exports.get(name) != address:
                raise ValueError(f"Wrong game provider for {name}: expected {provider}")
    # The front screen reads these two adjacent words together in both links.
    section, count = exports["_numplayers"]
    original, width = control.GAME_BSS["_numplayers"]
    if (width != 2 or exports["_myconnectindex"] != [section, count + 2]
            or control.GAME_BSS["_myconnectindex"] != (original + 2, 2)):
        raise ValueError("Nonadjacent packed player count and index")
    for alias, canonical in ALIASES.items():
        address = exports[canonical]
        if exports.setdefault(alias, address) != address:
            raise ValueError(f"Wrong game alias: {alias}")


def entry_labels(tag):
    if UNITS[tag] in SHARED:
        return [(offset, label) for _, label, offset in SHARED[UNITS[tag]]]
    if tag in AUDIO_HOOKS:
        return [(0, AUDIO_HOOKS[tag])]
    if tag == "TEXTPAIR":
        return [(0, "draw_text_"), (312, "draw_text_with_apostrophe_")]
    if tag in ("MCGUARD", "MCFREEOP", "MCTERR", "MCAUTOFL", "MCPATH", "MCRPTREC",
               "MCSETHP", "MCSETFN", "MCOPNAME", "MCINITAL", "MCERRNAM",
               "MCMKFILE", "MCLCTN", "MCRECORD", "MCDESCR", "MCLGOPEN"):
        return [(0, UNITS[tag].upper())]
    if tag in ("MCPRTLN", "MCREADOP", "MCPARSE"):
        return [(0, "_" + UNITS[tag])]
    if tag == "MCCALL":
        return [(0, "_handle_noop")]
    return [(PREFIX_DATA.get(tag, 0), UNITS[tag] + "_")]


def check_entry(tag, labels, fields):
    """Qualify public layouts and the raw switch operands."""
    prefix = PREFIX_DATA.get(tag, 0)
    if labels != entry_labels(tag):
        raise ValueError(f"Unexpected game entries: {tag}")
    if tag == "NETINIT":
        local = [row for row in fields if row[0] < prefix or row[2] == "@segment:_TEXT"]
        if local != [(21, False, "@segment:_TEXT", 0)]:
            raise ValueError("Unexpected multiplayer delimiter reference")
    elif prefix:
        slots = [(site, relative, name) for site, relative, name, _ in fields if site < prefix]
        if slots != [(site, False, "@segment:_TEXT") for site in range(0, prefix, 4)]:
            raise ValueError(f"Unexpected game dispatch table: {tag}")


def check_code_imports(locations):
    """Cross-check the exact linker's call targets against WLINK's named providers."""
    targets = {symbol: (1, start + offset - OBJECTS[0].base)
               for tag, (start, _) in locations.items()
               for offset, symbol in entry_labels(tag)}
    for module in link.MODULES:
        if module.name not in ("ENGINE", "CACHE1D"):
            continue
        _, _, names, _ = link.read_module(control.INPUTS / "rides-again/enginera", module)
        for offset, symbol in names:
            if offset < module.size:
                targets[symbol] = (1, module.base + offset - OBJECTS[0].base)
    for stem in CODE_STEMS:
        for symbol, target in control.C_SYMBOL_BINDINGS[stem].items():
            provider = ALIASES.get(symbol, symbol)
            if provider in targets and tuple(target) != targets[provider]:
                raise ValueError(f"Wrong CODE target for {stem} {symbol}")


def check_memcheck_imports(objects):
    """Resolve runtime entries inside their original CLIB contributions."""
    rows = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["watcom"]["sections"]
    targets = {"_mc_guard_pattern": (1, control.memcheck_layout.PATTERN_BASE - OBJECTS[0].base)}
    for alias, (member, public) in MC_RUNTIME.items():
        row, = (item for item in rows if item["member"] == member)
        _, _, labels, _ = link.read_section(objects[member.upper()], row["section"])
        offsets = [offset for offset, label in labels if label == public]
        if (len(offsets) != 1 or not 0 <= offsets[0] < row["size"]
                or ALIASES[alias] != public or public not in PROVIDERS[rf"crt\{member}.obj"]):
            raise ValueError(f"Unexpected MemCheck provider for {alias}")
        targets[alias] = (1, int(row["address"], 16) + offsets[0] - OBJECTS[0].base)
    seen = set()
    for stem in CODE_STEMS:
        bindings = control.C_SYMBOL_BINDINGS[stem]
        for name in bindings.keys() & targets.keys():
            if tuple(bindings[name]) != targets[name]:
                raise ValueError(f"Wrong MemCheck target for {stem} {name}")
            seen.add(name)
    if seen != targets.keys():
        raise ValueError("Missing MemCheck runtime reference")


def check_bss_imports(stem, symbols):
    """Selected units refer to the bases of these individual reservations."""
    for symbol, target in symbols.items():
        provider = ALIASES.get(symbol, symbol)
        for layout in control.BSS_UNITS.values():
            if provider in layout and list(target) != [3, layout[provider][0]]:
                raise ValueError(f"Wrong BSS target for {stem} {symbol}")


def check_packet_imports():
    """Validate both the native send path and the exact build's receive-only references."""
    clib = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["watcom"]
    args = next(r for r in clib["data"] if r["member"] == "argcv386")
    argv = int(args["offset"], 16)
    targets = {"__argc": (3, argv), "__argv": (3, argv + 4)}
    for name in ("strtok", "stricmp", "atol", "int386"):
        row = next(r for r in clib["sections"] if r["member"] == name)
        targets[name + "_"] = (1, int(row["address"], 16) - OBJECTS[0].base)

    reservations = set()
    for stem in control.MMULTI_UNITS:
        imports = control.C_SYMBOL_BINDINGS[stem]
        check_bss_imports(stem, imports)
        reservations.update(imports.keys() & control.PACKET_BSS.keys())
        for name, target in imports.items():
            if name in targets and tuple(target) != targets[name]:
                raise ValueError(f"Wrong packet runtime target for {stem} {name}")
    if reservations != control.PACKET_BSS.keys():
        raise ValueError("Missing multiplayer reservation reference")


def check_scanner_imports():
    """Check script and configuration names against the two tables and CLIB."""
    clib = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["watcom"]
    classify = next(r for r in clib["data"] if r["member"] == "istable")
    compare = next(r for r in clib["sections"] if r["member"] == "cmp386")
    compare_case = next(r for r in clib["sections"] if r["member"] == "stricmp")
    targets = {
        "__IsTable": (3, int(classify["offset"], 16)),
        "strcmp_": (1, int(compare["address"], 16) - OBJECTS[0].base),
        "stricmp_": (1, int(compare_case["address"], 16) - OBJECTS[0].base),
        **{symbol: (3, layout[1][1] - OBJECTS[2].base)
           for symbol, layout in control.STRING_TABLES.values()},
    }
    scanner = {"keyword", "is_alt_token", "is_special", "get_label",
               "translate_word", "translate_number", "action_lookup", "action_name", "analog_lookup"}
    for name, address, _, _ in control.CODE:
        if name in scanner:
            targets[name + "_"] = (1, address - OBJECTS[0].base)
    for stem in scanner | {"script_parser", "read_keys", "setup_mouse", "setup_gamepad", "setup_joystick"}:
        check_bss_imports(stem, control.C_SYMBOL_BINDINGS[stem])
        for name, target in control.C_SYMBOL_BINDINGS[stem].items():
            provider = ALIASES.get(name, name)
            if provider in targets and tuple(target) != targets[provider]:
                raise ValueError(f"Wrong scanner target for {stem} {name}")


def check_engine_data_imports():
    """Compare each Build data alias to its base after the independent link."""
    bindings = json.loads((ROOT / "tools/data/enginera-bindings.json").read_text(encoding="utf-8"))
    engine = bindings["ENGINE"]
    arrays = {name for name in PROVIDERS["engine.obj"] if name.startswith("_")}
    for stem in CODE_STEMS:
        for symbol, target in control.C_SYMBOL_BINDINGS[stem].items():
            provider = ALIASES.get(symbol, symbol)
            if provider in arrays and list(target) != engine.get(provider):
                raise ValueError(f"Wrong Build data target for {stem} {symbol}")


def check_keyboard_imports(blob):
    """Keep MACT scan data distinct from the two keyboard queue entries."""
    row = mact_layout.layout_rows()["KEYBOARD"]
    _, _, publics, _ = link.read_section(blob, row["section"])
    base = int(row["address"], 16) - OBJECTS[0].base
    targets = {symbol: (1, base + offset) for offset, symbol in publics}
    for name in ("_KB_KeyDown", "_KB_LastScan"):
        obj, offset = row["bindings"][name]
        targets[name] = (obj, int(offset, 16))
    for stem in CODE_STEMS:
        for symbol, target in control.C_SYMBOL_BINDINGS[stem].items():
            provider = ALIASES.get(symbol, symbol)
            if provider in PROVIDERS[r"mact\keyboard.obj"] and tuple(target) != targets.get(provider):
                raise ValueError(f"Wrong keyboard target for {stem} {symbol}")


def check_timer_imports(objects):
    """The task queue belongs to MACT. Its game handle is initialized data."""
    row = mact_layout.layout_rows()["TASK_MAN"]
    _, _, tasks, _ = link.read_section(objects["TASK_MAN"], row["section"])
    base = int(row["address"], 16) - OBJECTS[0].base
    targets = {symbol: (1, base + off) for off, symbol in tasks}
    _, _, data, _ = link.read_section(objects["CFGSTATE"], 4)
    config = control.GAME_STATE_LAYOUTS["game_configuration_defaults"][0] - OBJECTS[2].base
    targets.update({symbol: (3, config + off) for off, symbol in data if symbol == "_timer_handle"})
    for stem in ("start_game_timer", "stop_game_timer"):
        for name, target in control.C_SYMBOL_BINDINGS[stem].items():
            # The common CODE check verifies the game callback.
            if name != "next_counter_" and targets.get(name) != tuple(target):
                raise ValueError(f"Wrong timer target for {stem} {name}")


def check_audio_imports(objects, audio):
    """Compare driver and game symbols in both directions at their retail addresses."""
    targets = {}

    def collect(tag, section, obj, base):
        _, _, symbols, _ = link.read_section(objects[tag], section)
        for off, symbol in symbols:
            targets[symbol] = (obj, base + off)

    for tag, row in (("FX_MAN", audio["FX_MAN"]), ("MUSIC", audio["MUSIC"]),
                     ("UTIL_LIB", mact_layout.layout_rows()["UTIL_LIB"])):
        collect(tag, row["section"], 1, int(row["address"], 16) - OBJECTS[0].base)
    music = next(row for row in audio["MUSIC"]["data"] if row["section"] == 4)
    collect("MUSIC", 4, 3, int(music["offset"], 16))
    config = control.GAME_STATE_LAYOUTS["game_configuration_defaults"][0]
    collect("CFGSTATE", 4, 3, config - OBJECTS[2].base)
    for stem in (*control.AUDIO_CONTROL, "audio_get_memory", "audio_free_memory"):
        for name, target in control.C_SYMBOL_BINDINGS[stem].items():
            # The common CODE and BSS checks verify the game callback and globals.
            if name in control.GAME_BSS or name == "sound_callback_":
                continue
            if targets.get(name) != tuple(target):
                raise ValueError(f"Wrong audio target for {stem} {name}")

    locations = placements()
    hooks = {name: (1, locations[tag][0] - OBJECTS[0].base)
             for tag, name in AUDIO_HOOKS.items()}
    for tag in ("MULTIVOC", "MIDI", "GUSMIDI"):
        for name, target in hooks.items():
            obj, off = audio[tag]["bindings"].get(name, (0, "0"))
            if (obj, int(off, 16)) != target:
                raise ValueError(f"Wrong audio hook for {tag} {name}")


def original_modules(objects, audio):
    """Use Deer's bindings only after the independent WMAKE and WLINK run."""
    locations = placements()
    check_code_imports(locations)
    check_memcheck_imports(objects)
    check_scanner_imports()
    check_packet_imports()
    check_engine_data_imports()
    check_keyboard_imports(objects["KEYBOARD"])
    check_timer_imports(objects)
    check_audio_imports(objects, audio)
    used = set(AUDIO_HOOKS.values())
    for tag, unit in STATE_UNITS.items():
        if unit in control.MC_DATA_CALLBACKS:
            symbol, _, _ = control.MC_DATA_CALLBACKS[unit]
            _, fields, _, _ = link.read_section(objects[tag], 4)
            if fields != [(0, False, symbol, 0)]:
                raise ValueError(f"Unexpected MemCheck callback provider in {unit}")
            used.add(symbol)
    for tag, stem in UNITS.items():
        start, size = locations[tag]
        blob = objects[tag]
        code, fields, labels, sections = link.read_section(blob, 1)
        if (len(code) != size or sections[1]["name"] != "_TEXT" or sections[1]["cls"] != "CODE"
                or any(row["data"] for row in sections[2:])):
            raise ValueError(f"Unexpected game section: {stem}")
        check_entry(tag, labels, fields)
        if stem in SHARED:
            # Also check all ordered OMF fields and cross-entry branches in the uncut object.
            control.split_shared_c_context(stem, *control.parse_c_object(stem, blob))
        symbols = {}
        for member in MEMBERS[stem]:
            for key, target in control.C_SYMBOL_BINDINGS[member].items():
                if symbols.setdefault(key, list(target)) != list(target):
                    raise ValueError(f"Conflicting shared game import: {stem} {key}")
        check_bss_imports(stem, symbols)
        if tag in PREFIX_DATA:
            symbols["@segment:_TEXT"] = [1, start - OBJECTS[0].base]
        if {name for _, _, name, _ in fields} != set(symbols):
            raise ValueError(f"Unexpected game imports: {stem}")
        used.update(ALIASES.get(k, k) for k in symbols if k != "@segment:_TEXT")
        yield tag, 1, start, symbols
    if used != {key for group in PROVIDERS.values() for key in group}:
        raise ValueError("Incomplete WLINK game provider map")
