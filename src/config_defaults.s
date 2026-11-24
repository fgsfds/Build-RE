# Reconstructed 2026-11-24 from the CONFIG_* consumers and Watcom debug/LE records.
# Every config_* operand binds a named NUL-terminated Object 3 string.
.code32
.text

.globl ps_module_start, ps_module_end

ps_module_start:
    # Fields: function.
_gamefunctions:
    .long config_function_move_forward
    .long config_function_move_backward
    .long config_function_turn_left
    .long config_function_turn_right
    .long config_function_strafe
    .long config_function_strafe_left
    .long config_function_strafe_right
    .long config_function_run
    .long config_function_jump
    .long config_function_crouch
    .long config_function_fire
    .long config_function_open
    .long config_function_look_up
    .long config_function_look_down
    .long config_function_look_straight
    .long config_function_aim_up
    .long config_function_aim_down
    .long config_function_sendmessage
    .long config_function_weapon_1
    .long config_function_weapon_2
    .long config_function_weapon_3
    .long config_function_weapon_4
    .long config_function_weapon_5
    .long config_function_weapon_6
    .long config_function_weapon_7
.if CONFIG_SEPTEMBER
    .long config_function_weapon_8
    .long config_function_weapon_9
    .long config_function_weapon_10
    .long config_function_pause
    .long config_function_map
    .long config_function_zoom_in
    .long config_function_zoom_out
    .long config_function_gamma_correction
    .long config_function_escape
    .long config_function_shrink_screen
    .long config_function_enlarge_screen
    .long config_function_inventory
    .long config_function_inventory_left
    .long config_function_inventory_right
.else
    .long config_function_mouseview
    .long config_function_pause
    .long config_function_map
    .long config_function_zoom_in
    .long config_function_zoom_out
    .long config_function_gamma_correction
    .long config_function_escape
    .long config_function_shrink_screen
    .long config_function_enlarge_screen
    .long config_function_inventory
    .long config_function_inventory_left
    .long config_function_inventory_right
    .long config_function_mouse_sensitivity_up
    .long config_function_mouse_sensitivity_down
.endif

    # Fields: function, primary_key, secondary_key.
_keydefaults:
    .long config_function_move_forward, config_key_up, config_key_kpad8
    .long config_function_move_backward, config_key_down, config_key_kpad2
    .long config_function_turn_left, config_key_left, config_key_kpad4
    .long config_function_turn_right, config_key_right, config_key_kpad6
    .long config_function_strafe, config_key_lalt, config_key_ralt
    .long config_function_strafe_left, config_key_comma, config_unbound
    .long config_function_strafe_right, config_key_period, config_unbound
    .long config_function_run, config_key_lshift, config_key_rshift
    .long config_function_jump, config_key_a, config_unbound
    .long config_function_crouch, config_key_z, config_unbound
    .long config_function_fire, config_key_lctrl, config_key_rctrl
    .long config_function_open, config_key_space, config_unbound
    .long config_function_look_up, config_key_pgup, config_unbound
    .long config_function_look_down, config_key_pgdn, config_unbound
    .long config_function_look_straight, config_key_home, config_unbound
    .long config_function_aim_up, config_key_insert, config_unbound
    .long config_function_aim_down, config_key_delete, config_unbound
    .long config_function_sendmessage, config_key_t, config_unbound
    .long config_function_weapon_1, config_key_1, config_unbound
    .long config_function_weapon_2, config_key_2, config_unbound
    .long config_function_weapon_3, config_key_3, config_unbound
    .long config_function_weapon_4, config_key_4, config_unbound
    .long config_function_weapon_5, config_key_5, config_unbound
    .long config_function_weapon_6, config_key_6, config_unbound
    .long config_function_weapon_7, config_key_7, config_unbound
.if CONFIG_SEPTEMBER
    .long config_function_weapon_8, config_key_8, config_unbound
    .long config_function_weapon_9, config_key_9, config_unbound
    .long config_function_weapon_10, config_key_0, config_unbound
    .long config_function_pause, config_function_pause, config_unbound
    .long config_function_map, config_key_tab, config_unbound
    .long config_function_zoom_in, config_key_equals, config_unbound
    .long config_function_zoom_out, config_key_minus, config_unbound
    .long config_function_gamma_correction, config_key_f11, config_unbound
    .long config_function_escape, config_function_escape, config_unbound
    .long config_function_shrink_screen, config_key_kpad_minus, config_unbound
    .long config_function_enlarge_screen, config_key_kpad_plus, config_unbound
    .long config_function_inventory, config_key_enter, config_unbound
    .long config_function_inventory_left, config_key_left_bracket, config_unbound
    .long config_function_inventory_right, config_key_right_bracket, config_unbound
.else
    .long config_function_mouseview, config_key_slash, config_unbound
    .long config_function_pause, config_function_pause, config_unbound
    .long config_function_map, config_key_tab, config_unbound
    .long config_function_zoom_in, config_key_equals, config_unbound
    .long config_function_zoom_out, config_key_minus, config_unbound
    .long config_function_gamma_correction, config_key_f11, config_unbound
    .long config_function_escape, config_function_escape, config_unbound
    .long config_function_shrink_screen, config_key_kpad_minus, config_unbound
    .long config_function_enlarge_screen, config_key_kpad_plus, config_unbound
    .long config_function_inventory, config_key_enter, config_unbound
    .long config_function_inventory_left, config_key_left_bracket, config_unbound
    .long config_function_inventory_right, config_key_right_bracket, config_unbound
    .long config_function_mouse_sensitivity_down, config_key_f7, config_unbound
    .long config_function_mouse_sensitivity_up, config_key_f8, config_unbound
.endif

    # Fields: function.
_mousedefaults:
    .long config_function_fire
    .long config_function_strafe
    .long config_function_move_forward

    # Fields: function.
_mouseclickeddefaults:
    .long config_unbound
    .long config_function_open
    .long config_unbound

    # Fields: function.
_joystickdefaults:
    .long config_unbound
    .long config_unbound
    .long config_unbound
    .long config_unbound

    # Fields: function.
_joystickclickeddefaults:
    .long config_unbound
    .long config_unbound
    .long config_unbound
    .long config_unbound

ps_module_end:
