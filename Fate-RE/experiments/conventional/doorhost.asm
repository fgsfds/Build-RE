; Sector trial only. The DOS entry exits in strstart. The CPU tests
; intercept the five service calls below before the traps execute.
.386
.model flat
.code
public finish_neighbor_height_
finish_neighbor_height_:
    ; The height search jumps to the last seven bytes of a shared exit.
    add esp,12
    pop ebp
    pop edi
    pop esi
    ret

public play_sound_, play_positioned_sound_, select_item_
public remove_sprite_, spawn_level_effect_
play_sound_:
    int 3
    ret
play_positioned_sound_:
    int 3
    ret 8
select_item_:
    int 3
    ret
remove_sprite_:
    int 3
    ret
spawn_level_effect_:
    int 3
    ret 4

.data?
public _current_board, _door_sound, _left_icon, _middle_icon, _right_icon
public _level_sector_count, _level_sector_ids, _level_sector_x
_current_board db ?
_door_sound db 31 dup (?)
_left_icon dw ?
_middle_icon dw ?
_right_icon dw ?
_level_sector_count dw 26 dup (?)
    dw ?
_level_sector_ids db 26 * 32 * 4 dup (?)
_level_sector_x db 26 * 32 * 8 dup (?)

public _randomseed, _game_clock, _player_y, _player_x, _last_tile_step
public _puzzle_solved, _key_sprite_consumed, _trigger_count, _trigger_sprite
public _transition_marker, _destination_level, _destination_x, _destination_y
public _previous_effect_active, _effect_active, _effect_x
_randomseed dd ?
_game_clock dd ?
_player_y dd 16 dup (?)
_player_x dd 16 dup (?)
_last_tile_step dd ?
_puzzle_solved dd ?
_key_sprite_consumed dd ?
_trigger_count dw ?
_trigger_sprite db 101 * 4 dup (?)
_transition_marker dw ?
_destination_level db ?
    db 3 dup (?)
_destination_x dd ?
_destination_y dd ?
_previous_effect_active dd ?
_effect_active dd ?
_effect_x dd 3 dup (?)

public _animatecnt, _animateptr, _animategoal, _animatevel, _animateacc
public _numinterpolations, _startofdynamicinterpolations, _curipos, _oldipos, _bakipos
_animatecnt dd ?
_animateptr dd 512 dup (?)
_animategoal dd 512 dup (?)
_animatevel dd 512 dup (?)
_animateacc dd 512 dup (?)
_numinterpolations dd ?
_startofdynamicinterpolations dd ?
_curipos dd 1024 dup (?)
_oldipos dd 1024 dup (?)
_bakipos dd 1024 dup (?)

public _sprite
_sprite db 4096 * 44 dup (?)
end
