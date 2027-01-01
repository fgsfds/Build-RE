/* Use the same 25 scan codes as the keyboard configuration screen.
 * Slot numbers follow the ordered key_actions in keyunit.c. */
#include "keydata.h"

enum {
    bind_forward = 0, bind_backward = 1, bind_left = 2, bind_right = 3,
    bind_run = 4, bind_strafe = 5, bind_action_11 = 6, bind_action_10 = 7,
    bind_action_0 = 8, bind_action_1 = 9, bind_action_2 = 10, bind_action_3 = 11,
    bind_reset_view = 12, bind_strafe_left = 13, bind_strafe_right = 14,
    bind_action_12 = 15, bind_action_4 = 16, bind_action_5 = 17,
    bind_latched_secondary = 18, bind_toggle_mode = 19,
    bind_toggle_word = 22, bind_adjust_view = 24
};

#define KEY(k) key_state[active_key_bindings[bind_##k]]
#include "inp100.c"
