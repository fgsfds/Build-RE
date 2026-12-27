#include "maptypes.h"
#include "proplay.h"

extern long lot7p_forward_axis, lot7p_strafe_axis, lot7p_turn_axis;
extern signed char lot7p_forward_input[2], lot7p_strafe_input[2], lot7p_turn_input[2];
extern short lot7p_input_ready;
extern volatile unsigned char lot7p_input_state[256];
extern unsigned char lot7p_view_cycle, lot7p_volume_settings;
extern short lot7p_input_flags[2], lot7p_previous_buttons;
extern long lot7p_player_control_state[2];
extern unsigned long lot7p_game_clock, lot7p_animation_clock, lot7p_saved_clock;
extern unsigned char lot7p_tick_step;
extern short lot7p_effects_level, lot7p_music_level;
extern long lot7p_effects_wall, lot7p_music_wall;
extern int lot7p_volume_levels[10];
extern unsigned short lot7p_interface_state;

#pragma pack(2)
struct input_sample {
    long reserved_word, ready;
    short buttons, strafe, unused, forward, mode, turn;
    unsigned char reserved[8];
};
#pragma pack()
typedef char sample_size[sizeof(struct input_sample) == 28 ? 1 : -1];
extern struct input_sample lot7p_device_sample, lot7p_previous_sample;

extern void lot7p_read_mouse_motion(short *, short *, short *);
#pragma aux lot7p_read_mouse_motion modify exact [eax edx ebx]
extern short lot7p_call_real_mode_driver(int, void *);
#pragma aux lot7p_call_real_mode_driver modify exact [eax edx]
extern void *lot7p_copy_bytes(void *, const void *, unsigned);
#pragma aux lot7p_copy_bytes modify exact [eax edx ebx]
extern unsigned long lot7p_absolute(long);
#pragma aux lot7p_absolute parm nomemory [eax] value [eax] modify exact nomemory [eax]
extern void lot7p_fx_operation_03(int);
#pragma aux lot7p_fx_operation_03 modify exact [eax]
extern int lot7p_set_music_control(int);
#pragma aux lot7p_set_music_control modify exact [eax]
extern void lot7p_return_input(void);
#pragma aux lot7p_return_input aborts modify exact []

/* Keep the mouse delta in the accumulator during scaling. */
extern long mouse_delta(long);
#pragma aux mouse_delta = parm nomemory [eax] value [eax] modify exact nomemory []
#define SAMPLE lot7p_device_sample
#define MAG(x) ((long)lot7p_absolute(x))

/* Devices 0, 1 and 2 are the keyboard, mouse and real-mode controller. */
void lot7p_read_prologue_input(short player)
{
    short buttons, y, x;
    long value, largest;

    lot7p_forward_input[player] = lot7p_forward_axis;
    lot7p_strafe_input[player] = lot7p_strafe_axis;
    lot7p_turn_input[player] = lot7p_turn_axis;
    /* Display setup stores the active device separately from the configured byte. */
    switch (lot7p_input_ready) {
    case 0:
        buttons = 0;  /* keyboard alone has no device buttons */
        break;
    case 1:
        lot7p_read_mouse_motion(&x, &y, &buttons);
        value = lot7p_turn_input[player] + mouse_delta(x) * 8;
        if (value < -128) value = -128;
        else if (value > 127) value = 127;
        lot7p_turn_input[player] = value;
        value = lot7p_forward_input[player] - y * 8;
        if (value < -128) value = -128;
        else if (value > 127) value = 127;
        lot7p_forward_input[player] = value;
        break;
    case 2:
        lot7p_call_real_mode_driver(11, &SAMPLE);
        if (!SAMPLE.ready)
            lot7p_copy_bytes(&SAMPLE, &lot7p_previous_sample, sizeof(SAMPLE));
        else
            lot7p_copy_bytes(&lot7p_previous_sample, &SAMPLE, sizeof(SAMPLE));
        buttons = SAMPLE.buttons;
        /* Large mode values restrict motion to the strongest axis. */
        if (MAG(SAMPLE.mode) > 4096) {
            value = 0;
            largest = MAG(SAMPLE.turn);
            if (MAG(SAMPLE.forward) > MAG(SAMPLE.turn)) {
                value = 1;
                largest = MAG(SAMPLE.forward);
            }
            if (MAG(SAMPLE.strafe) > largest)
                goto strafe;
            switch (value) {
            case 0: lot7p_turn_input[player] = -(SAMPLE.turn >> 6); break;
            case 1: lot7p_forward_input[player] = -(SAMPLE.forward >> 4); break;
            case 2:
strafe:
                lot7p_strafe_input[player] = -(SAMPLE.strafe >> 4);
                break;
            }
        } else {
            lot7p_turn_input[player] = -(SAMPLE.turn >> 6);
            lot7p_forward_input[player] = -(SAMPLE.forward >> 4);
            lot7p_strafe_input[player] = -(SAMPLE.strafe >> 4);
        }
    }
    /* Space and a rising button-mask value share the same action. */
    lot7p_input_flags[player] = 0;
    lot7p_input_flags[player] += (((buttons & 6) > (lot7p_previous_buttons & 6))
                              | (lot7p_input_state[57] == 1)) << 10;
    lot7p_previous_buttons = buttons;
    if ((lot7p_input_flags[player] & 2048) > 0 && lot7p_player_control_state[player] == 1)
        lot7p_previous_buttons = buttons & ~1;
    if (player < 2) {
        value = lot7p_game_clock - lot7p_animation_clock;
        if (value > 255) value = 255;
        lot7p_tick_step = value;
    }

    /* The wall tiles show the selected effects and music levels. */
    if (lot7p_input_state[26] > 0) {
        if (--lot7p_effects_level < 0) lot7p_effects_level = 0;
        lot7p_walls[lot7p_effects_wall].tile = 810 + lot7p_effects_level;
        lot7p_fx_operation_03(lot7p_volume_levels[lot7p_effects_level]);
        lot7p_input_state[26] = 0;
    }
    if (lot7p_input_state[27] > 0) {
        if (++lot7p_effects_level > 9) lot7p_effects_level = 9;
        lot7p_walls[lot7p_effects_wall].tile = 810 + lot7p_effects_level;
        lot7p_fx_operation_03(lot7p_volume_levels[lot7p_effects_level]);
        lot7p_input_state[27] = 0;
    }
    if (lot7p_input_state[51] > 0) {
        if (--lot7p_music_level < 0) lot7p_music_level = 0;
        lot7p_walls[lot7p_music_wall].tile = 820 + lot7p_music_level;
        lot7p_set_music_control(lot7p_volume_levels[lot7p_music_level]);
        lot7p_input_state[51] = 0;
    }
    if (lot7p_input_state[52] > 0) {
        if (++lot7p_music_level > 9) lot7p_music_level = 9;
        lot7p_walls[lot7p_music_wall].tile = 820 + lot7p_music_level;
        lot7p_set_music_control(lot7p_volume_levels[lot7p_music_level]);
        lot7p_input_state[52] = 0;
    }
    lot7p_volume_settings = (lot7p_music_level << 4) + lot7p_effects_level;
    if (lot7p_input_state[1] > 0) {
        lot7p_saved_clock = lot7p_game_clock;
        lot7p_interface_state = 1;
        lot7p_input_state[1] = 0;
    }
    if (lot7p_input_state[25] > 0) {
        lot7p_input_state[25] = 0;
        if (++lot7p_view_cycle > 2)
            lot7p_view_cycle = 0;
    }
    lot7p_return_input();
}
