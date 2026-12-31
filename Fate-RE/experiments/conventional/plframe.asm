; Test-only bridge for three private C entries. The game falls through
; from one body to the next inside the original motion routine.
.386
.model flat

extrn update_vertical_pose_:near
extrn update_player_activation_:near
extrn update_player_weapon_tail_:near

.code
public player_frame_
player_frame_:
    ; ESI carries the player, EBX the event and EDX the input word.
    push ebp
    push edi
    push esi
    push ebx
    push edx
    ; Stack offsets from the live game frame are 24, 12 and 4 before
    ; each CALL. Its return slot and the local allocation fill the rest.
    call update_vertical_pose_
    push dword ptr [esp+4]        ; restore event at +20 after the first RET
    sub esp,8
    call update_player_activation_
    sub esp,8
    call update_player_weapon_tail_
    add esp,24
    pop ebx
    pop esi
    pop edi
    pop ebp
    ret

; Distinct stop points for services outside this trial. The CPU checks
; intercept each entry before the breakpoint. The DOS entry only exits.
public horizontal_clip_, play_positioned_sound_, setsprite_, adjust_player_status_
public neartag_, activate_sector_, dispatch_hit_event_, play_sound_, refresh_inventory_
horizontal_clip_:
    int 3
    ret 24
play_positioned_sound_:
    int 3
    ret 8
setsprite_:
    int 3
    ret
adjust_player_status_:
    int 3
    ret
neartag_:
    int 3
    ret 28
activate_sector_:
    int 3
    ret
dispatch_hit_event_:
    int 3
    ret
play_sound_:
    int 3
    ret
refresh_inventory_:
    int 3
    ret

; Private storage for the synthetic cases. Keep shared fields at the
; same addresses even where the three C sources use different names.
.data?
public _randomseed, _vertical_timer, _vertical_water_timer, _vertical_clock
public _vertical_until, _vertical_velocity, _horizontal_sector, _horizontal_player_sprite
public _horizontal_angle, _horizontal_x, _horizontal_y, _horizontal_z, _mouse_status
public _entry_hit_x, _entry_hit_y, _entry_defer_mode_change, _board_state_5ae1c
public _horizontal_ceiling_hit, _horizontal_floor_hit, _horizontal_ceiling_z
public _pose_player_mode, _weapon_player_mode, _pose_numsectors
public _activation_latch, _weapon_previous_buttons, _use_held_wall, _use_heal_timer
public _activation_near_wall, _activation_near_sector, _activation_near_sprite
public _use_near_distance, _vertical_water_sound, _pose_damage_sound
public _activation_sound, _use_heal_sound
_randomseed dd ?
_vertical_timer dw 16 dup (?)
_vertical_water_timer dw 16 dup (?)
_vertical_clock dd ?
_vertical_until dd 16 dup (?)
_vertical_velocity dd 16 dup (?)
_horizontal_sector dw 16 dup (?)
_horizontal_player_sprite dw 16 dup (?)
_horizontal_angle dw 16 dup (?)
_horizontal_x dd 16 dup (?)
_horizontal_y dd 16 dup (?)
_horizontal_z dd 16 dup (?)
_mouse_status dd 16 dup (?)
_entry_hit_x dd 16 dup (?)
_entry_hit_y dd 16 dup (?)
_entry_defer_mode_change dw 16 dup (?)
_board_state_5ae1c dd 16 dup (?)
_horizontal_ceiling_hit dd ?
_horizontal_floor_hit dd ?
_horizontal_ceiling_z dd ?
_pose_player_mode label byte
_weapon_player_mode db 16 dup (?)
_activation_latch label word
_weapon_previous_buttons dw 16 dup (?)
_use_held_wall dw 16 dup (?)
_use_heal_timer dw 16 dup (?)
_use_near_distance dd ?
_activation_near_sector dw ?
_activation_near_sprite dw ?
_activation_near_wall dw ?
_pose_numsectors dw ?
_vertical_water_sound db 16 dup (?)
_pose_damage_sound db 16 dup (?)
_activation_sound db 16 dup (?)
_use_heal_sound db 16 dup (?)

public _weapon_key_state, _weapon_primary_key, _weapon_secondary_key, _weapon_charge_key
public _weapon_selected, _weapon_action, _weapon_motion_disabled, _weapon_status_flag
public _weapon_primary_stock, _weapon_alternate_stock, _weapon_charge, _weapon_effect_speed
_weapon_key_state db 256 dup (?)
_weapon_primary_key db ?
_weapon_secondary_key db ?
_weapon_charge_key db ?
align 2
_weapon_selected dw ?
_weapon_action dw ?
_weapon_motion_disabled dw ?
_weapon_status_flag dw ?
_weapon_primary_stock dw 8 dup (?)
_weapon_alternate_stock dw 8 dup (?)
_weapon_charge dw ?
_weapon_effect_speed dw ?

public _activation_sprites
_activation_sprites db 4096 * 44 dup (?)
end
