; Every service has a distinct map address. CPU fixtures intercept the
; calls and check arguments, including the two callee-cleaned stacks.
.386
.model flat
.code
public activate_initial_crushers_
activate_initial_crushers_:
    int 3
    ret
public exit_
exit_:
    int 3
    ret
public finalize_board_state_
finalize_board_state_:
    int 3
    ret
public init_crush_bank_
init_crush_bank_:
    int 3
    ret
public initialize_board_entry_
initialize_board_entry_:
    int 3
    ret
public initialize_board_sprite_state_
initialize_board_sprite_state_:
    int 3
    ret
public loadboard_
loadboard_:
    int 3
    ret 8
public lookup_type_index_
lookup_type_index_:
    int 3
    ret
public printf_
printf_:
    int 3
    ret
public report_game_error_
report_game_error_:
    int 3
    ret
public restore_board_actor_sprites_
restore_board_actor_sprites_:
    int 3
    ret
public set_sprite_motion_
set_sprite_motion_:
    int 3
    ret 12
public shutdown_step_b_
shutdown_step_b_:
    int 3
    ret
public shutdown_step_d_
shutdown_step_d_:
    int 3
    ret
public shutdown_step_e_
shutdown_step_e_:
    int 3
    ret
public spawn_sprite_at_position_
spawn_sprite_at_position_:
    int 3
    ret
public sprintf_
sprintf_:
    int 3
    ret
public strcat_
strcat_:
    int 3
    ret
public strcpy_
strcpy_:
    int 3
    ret
public uninitengine_
uninitengine_:
    int 3
    ret
public uninitgroupfile_
uninitgroupfile_:
    int 3
    ret
public uninitmultiplayers_
uninitmultiplayers_:
    int 3
    ret
public updatesector_
updatesector_:
    int 3
    ret
end
