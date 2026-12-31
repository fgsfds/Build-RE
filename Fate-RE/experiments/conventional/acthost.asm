; Isolated WLINK trial. The executable exits through strstart.
; The CPU checks intercept external services before the traps.
.386
.model flat
.code
public activate_sprite_at_position_
activate_sprite_at_position_:
    int 3
    ret 8
public adjust_status_value_
adjust_status_value_:
    int 3
    ret
public cansee_
cansee_:
    int 3
    ret 16
public changespritesect_
changespritesect_:
    int 3
    ret
public clipmove_
clipmove_:
    int 3
    ret 24
public getzrange_
getzrange_:
    int 3
    ret 24
public play_sound_
play_sound_:
    int 3
    ret
public route_actor_toward_target_
route_actor_toward_target_:
    int 3
    ret
public start_sequence_
start_sequence_:
    int 3
    ret
public updatesector_
updatesector_:
    int 3
    ret

; Space for the synthetic board. The actor arrays have 501 slots.
.data?
public _player_action, _advance_clock, _patrol_points, _rotate_player_input_word
_player_action dw ?, ?
_advance_clock dw ?
_patrol_points dd 256 * 2 dup (?)
_rotate_player_input_word dw ?
public _player_sector, _player_z, _player_y, _player_x
_player_sector dw 16 dup (?)
_player_z dd 16 dup (?)
_player_y dd 16 dup (?)
_player_x dd 16 dup (?)
public _player_horizon, _player_angle, _force_attack_frame, _player_hit_timer
_player_horizon dd 16 dup (?)
_player_angle dw 16 dup (?)
_force_attack_frame dw ?
_player_hit_timer dw 16 dup (?)
public _player_hit_y, _player_hit_x, _defer_mode_change, _actor_destinations
_player_hit_y dd 16 dup (?)
_player_hit_x dd 16 dup (?)
_defer_mode_change dw ?
_actor_destinations dd 501 * 4 dup (?)
public _actor_clock, _startup_actor_waypoints, _actor_z_offset, _actor_x
_actor_clock dd ?
_startup_actor_waypoints dw 501 * 2 dup (?)
_actor_z_offset dd 501 dup (?)
_actor_x dd 501 dup (?)
public _actor_y, _ticks_per_step, _actor_tiles, _actor_sector
_actor_y dd 501 dup (?)
_ticks_per_step dd ?
_actor_tiles dw 501 * 10 dup (?)
_actor_sector dw 501 dup (?)
public _actor_sprite_index, _actor_target, _alternate_fire_requested, _actor_has_fired
_actor_sprite_index dw 501 dup (?)
_actor_target dw ?
_alternate_fire_requested dw ?
_actor_has_fired db 501 dup (?)
public _actor_engaged, _actor_sequence_initial, _actor_profile, _actor_projectile_type
_actor_engaged db 501 dup (?)
_actor_sequence_initial db 501 dup (?)
_actor_profile db 501 dup (?)
_actor_projectile_type db 501 dup (?)
public _actor_kind, _actor_recovery_counter, _actor_visibility_timer, _actor_mode
_actor_kind db 501 dup (?)
_actor_recovery_counter db 501 dup (?)
_actor_visibility_timer db 501 dup (?)
_actor_mode db 501 dup (?)
public _previous_mode, _profile_two_last_frame_clock, _profile_two_frame_counter, _profile_two_action
_previous_mode db 501 dup (?)
_profile_two_last_frame_clock dd 501 dup (?)
_profile_two_frame_counter dd 501 dup (?)
_profile_two_action dw 501 dup (?)
public _actor_last_frame_clock, _actor_frame_counter, _target_distance, _actor_action
_actor_last_frame_clock dd 501 dup (?)
_actor_frame_counter dd 501 dup (?)
_target_distance dd ?
_actor_action dw 501 dup (?)
public _sprite
_sprite db 4096 * 44 dup (?)
end
