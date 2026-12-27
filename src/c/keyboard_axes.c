/* The configured scan codes run forward, back, left and right.
   The strafe modifier occupies slot five. */
extern unsigned char lot7p_setup_extra[17];
extern volatile unsigned char lot7p_input_state[256];
extern long lot7p_turn_axis, lot7p_strafe_axis, lot7p_forward_axis;
extern void lot7p_return_six(void);
#pragma aux lot7p_return_six aborts modify exact []

void lot7p_update_keyboard_axes(void)
{
    if (!lot7p_input_state[lot7p_setup_extra[5]]) {
        if (lot7p_input_state[lot7p_setup_extra[2]] > 0) {
            lot7p_turn_axis -= 16;
            if (lot7p_turn_axis < -128)
                lot7p_turn_axis = -128;
        }
        if (lot7p_input_state[lot7p_setup_extra[3]] > 0) {
            lot7p_turn_axis += 16;
            if (lot7p_turn_axis > 127)
                lot7p_turn_axis = 127;
        }
    } else {
        if (lot7p_input_state[lot7p_setup_extra[2]] > 0) {
            lot7p_strafe_axis += 8;
            if (lot7p_strafe_axis > 127)
                lot7p_strafe_axis = 127;
        }
        if (lot7p_input_state[lot7p_setup_extra[3]] > 0) {
            lot7p_strafe_axis -= 8;
            if (lot7p_strafe_axis < -128)
                lot7p_strafe_axis = -128;
        }
    }
    if (lot7p_input_state[lot7p_setup_extra[0]] > 0) {
        lot7p_forward_axis += 8;
        if (lot7p_forward_axis > 127)
            lot7p_forward_axis = 127;
    }
    if (lot7p_input_state[lot7p_setup_extra[1]] > 0) {
        lot7p_forward_axis -= 8;
        if (lot7p_forward_axis < -128)
            lot7p_forward_axis = -128;
    }

    /* Decay each axis towards zero without crossing it. */
    if (lot7p_turn_axis < 0 && (lot7p_turn_axis += 12) > 0)
        lot7p_turn_axis = 0;
    else if (lot7p_turn_axis > 0 && (lot7p_turn_axis -= 12) < 0)
        lot7p_turn_axis = 0;
    if (lot7p_strafe_axis < 0 && (lot7p_strafe_axis += 2) > 0)
        lot7p_strafe_axis = 0;
    else if (lot7p_strafe_axis > 0 && (lot7p_strafe_axis -= 2) < 0)
        lot7p_strafe_axis = 0;
    if (lot7p_forward_axis < 0 && (lot7p_forward_axis += 2) > 0)
        lot7p_forward_axis = 0;
    else if (lot7p_forward_axis > 0 && (lot7p_forward_axis -= 2) < 0)
        lot7p_forward_axis = 0;
    lot7p_return_six();
}
