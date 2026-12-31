; Exercise the four player movement entries and keyboard turn in one
; frame. The verifier supplies the inputs and intercepts all four services.
; The DOS entry point exits without entering this bridge.
.386
.model flat

extrn begin_player_move_:near
extrn move_player_axes_:near
extrn resolve_player_collision_:near
extrn update_player_turn_:near
extrn apply_player_look_:near

.code
public walk_frame_, resume_geometry_, finish_player_motion_
walk_frame_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    ; A return address and one private spill complete the 28-byte frame.
    sub esp,20
    call begin_player_move_
    sub esp,4
    call move_player_axes_
    jmp short geometry

resume_geometry_:
    ; Deferred movement jumps here with the saved Z pointer at ESP.
    ; Transfer it to the normal slot and skip the keyboard movement.
    mov eax,[esp]
    mov [esp+16],eax
    movsx eax,si
    mov [esp+8],eax
    add esp,4
geometry:
    call resolve_player_collision_
    ; The three private saves and return address fill the first four
    ; slots. The button word stays at offset 24 throughout the call.
    add esp,12
    call update_player_turn_
    sub esp,24
    call apply_player_look_
    jmp short restore
finish_player_motion_:
    ; A negative status takes a tail jump with its return slot still live.
    add esp,4
restore:
    add esp,24
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret

public horizontal_clip_, horizontal_push_, horizontal_get_range_, horizontal_move_listed_
horizontal_clip_:
    int 3
    ret 24
horizontal_push_:
    int 3
    ret 16
horizontal_get_range_:
    int 3
    ret 24
horizontal_move_listed_:
    int 3
    ret

.data?
; The forward, strafe and turn bytes belong to one five-byte input record.
public _entry_inputs, _horizontal_forward, _horizontal_strafe, _horizontal_turn
_entry_inputs label byte
_horizontal_forward db ?
_horizontal_strafe db ?
_horizontal_turn db 78 dup (?)

public _horizontal_run_toggle, _horizontal_angle, _horizontal_player_sprite
public _horizontal_active, _horizontal_sector, _horizontal_x, _horizontal_y, _horizontal_z
_horizontal_run_toggle dw ?
_horizontal_angle dw 16 dup (?)
_horizontal_player_sprite dw 16 dup (?)
_horizontal_active db 16 dup (?)
_horizontal_sector dw 16 dup (?)
_horizontal_x dd 16 dup (?)
_horizontal_y dd 16 dup (?)
_horizontal_z dd 16 dup (?)

public _entry_defer_mode_change, _entry_force_attack_frame, _entry_hit_x, _entry_hit_y
_entry_defer_mode_change dw 16 dup (?)
_entry_force_attack_frame dw 16 dup (?)
_entry_hit_x dd 16 dup (?)
_entry_hit_y dd 16 dup (?)

; The state comparisons include sixteen guard bytes on each side.
public _horizontal_turn_index, _horizontal_turn_history
    db 16 dup (?)
_horizontal_turn_index dw ?
_horizontal_turn_history dw 17 dup (?)
    db 16 dup (?)

public _horizontal_ceiling_z, _horizontal_floor_z, _horizontal_floor_hit, _horizontal_ceiling_hit
    db 16 dup (?)
_horizontal_ceiling_z dd ?
_horizontal_floor_z dd ?
    dd ?
_horizontal_floor_hit dd ?
_horizontal_ceiling_hit dd ?
    db 16 dup (?)

public _mouse_delta, _mouse_status, _mouse_horizon, _mouse_special_counter, _mouse_special_flag
_mouse_delta dw ?
_mouse_status dd 16 dup (?)
_mouse_horizon dd 16 dup (?)
_mouse_special_counter dd ?
_mouse_special_flag db ?
    db 3 dup (?)

public _horizontal_sine, _activation_sprites, _horizontal_flags
_horizontal_sine dw 2048 dup (?)
; The list flags are the low byte of cstat within a 44-byte sprite.
_activation_sprites db 12 dup (?)
_horizontal_flags db (4096 * 44 - 12) dup (?)
end
