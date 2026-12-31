; Sparse uninitialized storage for the map loader trials. Match the
; demo data offsets so pointers passed between the loader, interpolation
; and board callbacks stay comparable. Each BSS contribution starts on
; an aligned boundary and keeps all local public offsets below 64 KiB.
.386
.model flat
.data?

ifdef BM00
    db 396 dup (?)
public _pan_overflow
_pan_overflow db 644 dup (?)
public _destination_map_extension
_destination_map_extension db 5 dup (?)
public _modified_map_extension
_modified_map_extension db 5 dup (?)
public _numbered_board_extension
_numbered_board_extension db 7 dup (?)
public _custom_start_missing_board
_custom_start_missing_board db 31 dup (?)
public _default_start_missing_board
_default_start_missing_board db 31 dup (?)
public _door_limit_message
_door_limit_message db 109 dup (?)
public _board_not_found_message
_board_not_found_message db 17 dup (?)
public _board_door_limit_message
_board_door_limit_message db 7012 dup (?)
public _level_names
_level_names db 2985 dup (?)
public _pan_sector_count
_pan_sector_count db 6 dup (?)
public _map_x
_map_x db 2 dup (?)
public _map_scale_or_y
_map_scale_or_y db 4 dup (?)
public _button_latch_disabled
_button_latch_disabled db 2 dup (?)
public _held_sprite
_held_sprite db 2 dup (?)
public _map_mode
_map_mode db 4076 dup (?)
public _trigger_count
_trigger_count db 246 dup (?)
public _event_write_index
_event_write_index db 4 dup (?)
public _received_write_index
_received_write_index db 4 dup (?)
public _event_read_index
_event_read_index db 6 dup (?)
public _last_tick
_last_tick db 4 dup (?)
public _input_clock
_input_clock db 4 dup (?)
public _numinterpolations
_numinterpolations db 4 dup (?)
public _startofdynamicinterpolations
_startofdynamicinterpolations db 12 dup (?)
public _board_state_3d02
_board_state_3d02 db 1 dup (?)
public _input_mode
_input_mode db 257 dup (?)
public _animatecnt
_animatecnt db 86524 dup (?)
endif

ifdef BM01
    db 2532 dup (?)
public _fountain_wall
_fountain_wall db 8288 dup (?)
public _fountain_count
_fountain_count db 32 dup (?)
public _slime_sound_count
_slime_sound_count db 48 dup (?)
public _rotating_y
_rotating_y db 16 dup (?)
public _rotating_x
_rotating_x db 16 dup (?)
public _rotating_sectors
_rotating_sectors db 1864 dup (?)
public _rotating_wall_y
_rotating_wall_y db 256 dup (?)
public _rotating_wall_x
_rotating_wall_x db 2376 dup (?)
public _rotating_angle
_rotating_angle db 8 dup (?)
public _drag_dx
_drag_dx db 32 dup (?)
public _drag_dy
_drag_dy db 32 dup (?)
public _wall_pan_sectors
_wall_pan_sectors db 32 dup (?)
public _teleport_sectors
_teleport_sectors db 128 dup (?)
public _drag_z
_drag_z db 192 dup (?)
public _drag_max_x
_drag_max_x db 64 dup (?)
public _drag_min_x
_drag_min_x db 64 dup (?)
public _drag_max_y
_drag_max_y db 64 dup (?)
public _drag_min_y
_drag_min_y db 64 dup (?)
public _pan_walls
_pan_walls db 128 dup (?)
public _board_state_1cf6c
_board_state_1cf6c db 288 dup (?)
public _floor_pan_sectors
_floor_pan_sectors db 128 dup (?)
public _drag_sectors
_drag_sectors db 5280 dup (?)
public _board_filename
_board_filename db 592 dup (?)
public _bakipos
_bakipos db 4608 dup (?)
public _oldipos
_oldipos db 4096 dup (?)
public _frame_old_angle
_frame_old_angle db 48 dup (?)
public _frame_sprite_positions
_frame_sprite_positions db 46548 dup (?)
endif

ifdef BM02
    db 2604 dup (?)
public _frame_old_horizon
_frame_old_horizon db 64 dup (?)
public _frame_old_z
_frame_old_z db 64 dup (?)
public _frame_old_x
_frame_old_x db 64 dup (?)
public _frame_old_y
_frame_old_y db 64 dup (?)
public _frame_old_height
_frame_old_height db 64 dup (?)
public _curipos
_curipos db 165012 dup (?)
endif

ifdef BM03
    db 2924 dup (?)
public _previous_input
_previous_input db 20688 dup (?)
public _current_input
_current_input db 80 dup (?)
public _frame_current_input
_frame_current_input db 80 dup (?)
public _frame_previous_sector
_frame_previous_sector db 32 dup (?)
public _player_sector
_player_sector db 32 dup (?)
public _player_z
_player_z db 64 dup (?)
public _player_y
_player_y db 64 dup (?)
public _player_x
_player_x db 128 dup (?)
public _frame_player_height
_frame_player_height db 29156 dup (?)
endif

ifdef BM04
    db 3804 dup (?)
public _board_state_62edc
_board_state_62edc db 64 dup (?)
public _player_mode
_player_mode db 16 dup (?)
public _player_sprite
_player_sprite db 96 dup (?)
public _player_horizon
_player_horizon db 192 dup (?)
public _board_state_6304c
_board_state_6304c db 64 dup (?)
public _player_angle
_player_angle db 48 dup (?)
public _board_state_630bc
_board_state_630bc db 192 dup (?)
public _board_state_6317c
_board_state_6317c db 32 dup (?)
public _status_right_tenths
_status_right_tenths db 19616 dup (?)
public _error_buffer
_error_buffer db 33220 dup (?)
endif

ifdef BM05
    db 1212 dup (?)
public _pan_sectors
_pan_sectors db 1312 dup (?)
public _sprite_actor_index
_sprite_actor_index db 16240 dup (?)
public _board_state_7494c
_board_state_7494c db 32 dup (?)
public _activation_counter
_activation_counter db 16 dup (?)
public _activation_sprite_index
_activation_sprite_index db 32 dup (?)
public _level_sector_x
_level_sector_x db 6656 dup (?)
public _level_sector_ids
_level_sector_ids db 3356 dup (?)
public _actor_clock
_actor_clock db 8 dup (?)
public _second_player_selection
_second_player_selection db 4 dup (?)
public _input_frame
_input_frame db 4 dup (?)
public _selection
_selection db 4 dup (?)
public _input_read_index
_input_read_index db 14704 dup (?)
public _level_sector_count
_level_sector_count db 12412 dup (?)
public _actor_sprite_index
_actor_sprite_index db 1028 dup (?)
public _subway_count
_subway_count db 2 dup (?)
public _swing_count
_swing_count db 2 dup (?)
public _rotating_sector_count
_rotating_sector_count db 2 dup (?)
public _floor_pan_count
_floor_pan_count db 2 dup (?)
public _wall_pan_count
_wall_pan_count db 2 dup (?)
public _drag_count
_drag_count db 4 dup (?)
public _board_state_7deca
_board_state_7deca db 2 dup (?)
public _pan_wall_count
_pan_wall_count db 2 dup (?)
public _teleport_count
_teleport_count db 10 dup (?)
public _status_minimum_width
_status_minimum_width db 24 dup (?)
public _activation_sprite_count
_activation_sprite_count db 4 dup (?)
public _previous_local_input
_previous_local_input db 6528 dup (?)
public _message_length
_message_length db 10 dup (?)
public _current_board
_current_board db 1111938 dup (?)
endif

ifdef BM06
    db 3448 dup (?)
public _connectpoint2
_connectpoint2 db 1298 dup (?)
public _connecthead
_connecthead db 408950 dup (?)
endif

ifdef BM07
    db 32 dup (?)
public _tilesizy
_tilesizy db 65504 dup (?)
endif

ifdef BM08
    db 160 dup (?)
public _sprite
_sprite db 180064 dup (?)
endif

ifdef BM09
    db 160 dup (?)
public _sintable
_sintable db 4096 dup (?)
public _wall
_wall db 307040 dup (?)
endif

ifdef BM10
    db 928 dup (?)
public _sector
_sector db 47832 dup (?)
public _randomseed
_randomseed db 24 dup (?)
public _xdim
_xdim db 4802 dup (?)
public _numwalls
_numwalls db 2 dup (?)
public _numsectors
_numsectors db 4 dup (?)
endif
end
