; Sparse uninitialized storage for panning and player trials. Match the
; demo data offsets so pointers passed between sector handling
; and path calls stay comparable. Each BSS contribution starts on
; an aligned boundary and keeps all local public offsets below 64 KiB.
.386
.model flat
.data?

ifdef JD00
    db 1284 dup (?)
public _door_sound
_door_sound db 6964 dup (?)
public _left_icon
_left_icon db 2 dup (?)
public _middle_icon
_middle_icon db 2 dup (?)
public _right_icon
_right_icon db 2 dup (?)
public _horizontal_run_toggle
_horizontal_run_toggle db 2988 dup (?)
public _pan_sector_count
_pan_sector_count db 97862 dup (?)
endif

ifdef JD01
    db 4 dup (?)
public _animatevel
_animatevel db 2048 dup (?)
public _animategoal
_animategoal db 260684 dup (?)
endif

ifdef JD02
    db 12 dup (?)
public _entry_inputs
_entry_inputs label byte
public _horizontal_forward
_horizontal_forward db 1 dup (?)
public _horizontal_strafe
_horizontal_strafe db 1 dup (?)
public _horizontal_turn
_horizontal_turn db 110 dup (?)
public _horizontal_sector
_horizontal_sector label byte
public _player_geometry_player_sector
_player_geometry_player_sector db 32 dup (?)
public _horizontal_z
_horizontal_z label byte
public _deferred_clip_fields_z
_deferred_clip_fields_z label byte
public _player_geometry_z
_player_geometry_z db 64 dup (?)
public _horizontal_y
_horizontal_y label byte
public _player_geometry_y
_player_geometry_y db 64 dup (?)
public _player_geometry_x
_player_geometry_x label byte
public _deferred_clip_fields_x
_deferred_clip_fields_x label byte
public _horizontal_x
_horizontal_x db 33168 dup (?)
public _horizontal_player_sprite
_horizontal_player_sprite label byte
public _player_geometry_player_sprite
_player_geometry_player_sprite db 96 dup (?)
public _prefix_tail_horizon
_prefix_tail_horizon db 256 dup (?)
public _horizontal_angle
_horizontal_angle db 32 dup (?)
public _horizontal_active
_horizontal_active label byte
public _deferred_clip_fields_active
_deferred_clip_fields_active db 51140 dup (?)
endif

ifdef JD03
    db 12 dup (?)
public _deferred_clip_fields_force_attack
_deferred_clip_fields_force_attack label byte
public _entry_force_attack_frame
_entry_force_attack_frame db 3136 dup (?)
public _pan_sectors
_pan_sectors db 1152 dup (?)
public _deferred_clip_fields_hit_y
_deferred_clip_fields_hit_y label byte
public _entry_hit_y
_entry_hit_y db 64 dup (?)
public _entry_hit_x
_entry_hit_x label byte
public _deferred_clip_fields_hit_x
_deferred_clip_fields_hit_x db 64 dup (?)
public _entry_defer_mode_change
_entry_defer_mode_change db 16352 dup (?)
public _level_sector_x
_level_sector_x db 6656 dup (?)
public _level_sector_ids
_level_sector_ids db 3336 dup (?)
public _horizontal_ceiling_z
_horizontal_ceiling_z db 4 dup (?)
public _horizontal_floor_z
_horizontal_floor_z db 8 dup (?)
public _horizontal_floor_hit
_horizontal_floor_hit db 4 dup (?)
public _horizontal_ceiling_hit
_horizontal_ceiling_hit db 4 dup (?)
public _actor_clock
_actor_clock db 14724 dup (?)
public _level_sector_count
_level_sector_count db 20020 dup (?)
endif

ifdef JD04
    db 14 dup (?)
public _current_board
_current_board db 23002 dup (?)
public _horizontal_turn_index
_horizontal_turn_index label byte
public _player_geometry_turn_index
_player_geometry_turn_index db 2 dup (?)
public _horizontal_turn_history
_horizontal_turn_history label byte
public _player_geometry_turn_history
_player_geometry_turn_history db 1568326 dup (?)
endif

ifdef JD05
public _horizontal_sprites
_horizontal_sprites db 12 dup (?)
public _player_geometry_sprite_cstat
_player_geometry_sprite_cstat db 180212 dup (?)
endif

ifdef JD06
public _horizontal_sine
_horizontal_sine db 4096 dup (?)
public _wall
_wall db 307968 dup (?)
endif

ifdef JD07
public _sector
_sector db 57184 dup (?)
endif
end
