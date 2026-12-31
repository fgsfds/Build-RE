; Sparse uninitialized storage for sprite and projectile trials. Match the
; demo data offsets so pointers passed between movement, sequences
; and projectiles stay comparable. Each BSS contribution starts on
; an aligned boundary and keeps all local public offsets below 64 KiB.
.386
.model flat
.data?

ifdef SM00
    db 432 dup (?)
public _start_sequence_overflow_text
_start_sequence_overflow_text db 36 dup (?)
public _player_projectile_overflow
_player_projectile_overflow db 36 dup (?)
public _actor_projectile_overflow
_actor_projectile_overflow db 224 dup (?)
public _destination_scan_limit_message
_destination_scan_limit_message db 33 dup (?)
public _destination_search_limit_message
_destination_search_limit_message db 44 dup (?)
public _sprite_scan_limit_message
_sprite_scan_limit_message db 34 dup (?)
public _sprite_search_limit_message
_sprite_search_limit_message db 7984 dup (?)
public _item_stock
_item_stock db 32 dup (?)
public _player_action
_player_action db 4 dup (?)
public _advance_clock
_advance_clock db 2375 dup (?)
public _projectile_selected_weapon
_projectile_selected_weapon db 4 dup (?)
public _projectile_close_hit_tile
_projectile_close_hit_tile db 2 dup (?)
public _listed_sprite_count
_listed_sprite_count db 6 dup (?)
public _projectile_count
_projectile_count db 2 dup (?)
public _mouse_side
_mouse_side db 2 dup (?)
public _mouse_forward
_mouse_forward db 2 dup (?)
public _mouse_vertical
_mouse_vertical db 2 dup (?)
public _held_sprite_type
_held_sprite_type db 2 dup (?)
public _held_sprite
_held_sprite db 2 dup (?)
public _holding_sprite
_holding_sprite db 2 dup (?)
public _mouse_motion_disabled
_mouse_motion_disabled db 4073 dup (?)
public _cursor_mode
_cursor_mode db 1 dup (?)
public _trigger_count
_trigger_count db 550 dup (?)
public _release_timer
_release_timer db 59876 dup (?)
endif

ifdef SM01
    db 4 dup (?)
public _first_trigger_state
_first_trigger_state db 2 dup (?)
public _second_trigger_state
_second_trigger_state db 2 dup (?)
public _encounter_sequence
_encounter_sequence db 14 dup (?)
public _exit_scan_initialized
_exit_scan_initialized db 2 dup (?)
public _exit_sequence
_exit_sequence db 12 dup (?)
public _encounter_clock
_encounter_clock db 6548 dup (?)
public __8087
__8087 db 51332 dup (?)
public _sprite_old_positions
_sprite_old_positions db 238276 dup (?)
endif

ifdef SM02
    db 12 dup (?)
public _player_sector
_player_sector db 32 dup (?)
public _player_z
_player_z db 64 dup (?)
public _player_y
_player_y db 64 dup (?)
public _player_x
_player_x db 33152 dup (?)
public _player_mode
_player_mode db 112 dup (?)
public _player_horizon
_player_horizon db 256 dup (?)
public _player_angle
_player_angle db 18864 dup (?)
public _active_sequence_sprites
_active_sequence_sprites db 1024 dup (?)
public _start_sequence_error_buffer
_start_sequence_error_buffer label byte
public _error_buffer
_error_buffer db 576 dup (?)
public _object_sequence_definitions
_object_sequence_definitions db 31796 dup (?)
endif

ifdef SM03
    db 12 dup (?)
public _listed_sprites
_listed_sprites db 2176 dup (?)
public _projectile_list
_projectile_list db 9380 dup (?)
public _encounter_position
_encounter_position db 8046 dup (?)
public _first_trigger_sprite
_first_trigger_sprite db 2 dup (?)
public _second_trigger_sprite
_second_trigger_sprite db 7244 dup (?)
public _board4_sector_events
_board4_sector_events db 2952 dup (?)
public _trigger_sprite
_trigger_sprite db 14448 dup (?)
public _ticks_per_step
_ticks_per_step db 12706 dup (?)
public _encounter_sprite_index
_encounter_sprite_index db 906 dup (?)
public _rotating_sector_count
_rotating_sector_count db 32 dup (?)
public _active_sequence_count
_active_sequence_count db 2 dup (?)
public _mouse_buttons
_mouse_buttons db 4 dup (?)
public _alternate_fire_requested
_alternate_fire_requested db 1093 dup (?)
public _first_actor_state
_first_actor_state db 1 dup (?)
public _second_actor_state
_second_actor_state db 3506 dup (?)
public _first_actor_kind
_first_actor_kind db 1 dup (?)
public _second_actor_kind
_second_actor_kind db 1502 dup (?)
public _first_actor_mode
_first_actor_mode db 1 dup (?)
public _second_actor_mode
_second_actor_mode db 518 dup (?)
public _vertical_bias
_vertical_bias db 4 dup (?)
public _held_previous_x
_held_previous_x db 4 dup (?)
public _held_previous_y
_held_previous_y db 4 dup (?)
public _held_previous_z
_held_previous_z db 22736 dup (?)
endif

ifdef SM04
    db 8 dup (?)
public _exit_scan_index
_exit_scan_index db 1474040 dup (?)
endif

ifdef SM05
public _sprite_visibility
_sprite_visibility db 20608 dup (?)
public _tilesizx
_tilesizx db 8192 dup (?)
public _tile_height
_tile_height label byte
public _start_sequence_tile_heights
_start_sequence_tile_heights label byte
public _tilesizy
_tilesizy db 65664 dup (?)
endif

ifdef SM06
public _sprite_x
_sprite_x label byte
public _sprite
_sprite db 4 dup (?)
public _sprite_y
_sprite_y db 20 dup (?)
public _sprite_sector
_sprite_sector db 180200 dup (?)
endif

ifdef SM07
public _sintable
_sintable label byte
public _sine_table
_sine_table db 4096 dup (?)
public _wall
_wall db 307968 dup (?)
endif

ifdef SM08
public _sector
_sector db 4 dup (?)
public _sector_ceiling_z
_sector_ceiling_z db 4 dup (?)
public _sector_floor_z
_sector_floor_z db 52652 dup (?)
public _numsectors
_numsectors db 4 dup (?)
endif
end
