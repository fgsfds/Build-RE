/* Link-only state for the timer, packet reader and input collector.
 * These definitions do not establish a layout for the game data. */
#ifndef WITH_MENUS
long input_clock;
unsigned long input_frame;
#endif
Input input_history[256][16];
long received_write_index;
short received_checksum[256], generated_checksum[256];
unsigned short sync_error;
unsigned char message_text[255], message_length, peer_ready_stage[16];
#ifndef WITH_MENUS
unsigned char quit_requested;
#endif
unsigned long message_deadline;

#ifdef WITH_MENUS
unsigned char input_mode, key_toggle_mode;
#else
unsigned char input_mode, key_toggle_mode, toggled_mode;
#endif
short selection_1_enabled, selection_2_enabled, selection_3_enabled;
short selection_4_enabled, selection_5_enabled, selection_6_enabled;
short selection_7_enabled;
short selection_2_stock, selection_2_alternate_stock, selection_3_stock;
short selection_4_stock, selection_5_stock, selection_6_stock;
short selection_7_stock;
long selection;

unsigned char key_strafe, key_left, key_right, key_toggle_word, key_reset_view;
#ifdef WITH_MENUS
long keyboard_turn, keyboard_strafe;
#else
long keyboard_turn, keyboard_strafe, strafe_step, strafe_limit;
#endif
unsigned short toggled_word;
#ifdef WITH_MENUS
unsigned char key_backward, key_strafe_left, key_strafe_right;
#else
#ifdef FATE_SYNCPLAY
long player_horizon[16];
#else
long view_adjustment;
#endif
unsigned char key_forward, key_backward, key_strafe_left, key_strafe_right;

short mouse_dx, mouse_dy, mouse_buttons;
#endif
short active_mouse_buttons;
long keyboard_forward;
#ifdef WITH_MENUS
unsigned char key_adjust_view, adjust_view_held;
short cursor_x, cursor_y, mouse_history_index;
#else
unsigned char cursor_mode, key_adjust_view, adjust_view_held;
short cursor_x, cursor_y, map_mode, map_x, map_scale_or_y, map_offset_y;
short mouse_motion_disabled, mouse_history_index;
#endif
short mouse_history[4];
short smoothed_mouse_dx;

unsigned char key_action_0, key_action_1, key_action_2, key_action_3;
unsigned char key_action_4, key_action_5, key_action_10, key_action_11;
unsigned char key_action_12, key_run, key_latched_secondary;
short saved_mouse_buttons;
#ifdef WITH_MENUS
short primary_button_latch, secondary_button_latch;
#else
short button_latch_disabled, primary_button_latch, secondary_button_latch;
#endif
#ifdef WITH_MENUS
short button_alternate, brightness;
#else
short button_alternate, prior_action_word, brightness;
#endif

volatile unsigned char key_fifo_read, key_fifo_write;
#ifndef WITH_MENUS
unsigned char brightness_palette[768];
#endif
