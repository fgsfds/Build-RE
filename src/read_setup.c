/*
 * Adapted from NBlood/Redneck-Rampage-RE CONFIG.C, CONFIG_ReadSetup and CONFIG_SetDefaults.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/CONFIG.C
 */
#include "cfgtext.h"

typedef unsigned int uint32;
char *strchr(const char *, int);
#pragma intrinsic(strchr)
extern char setup_path[];
extern char map_path[], text_buffer[];
extern char chat_macros[10][40], player_name[13];
extern char **argument_vector;
extern int script_handle, controller_type, setup_read, execution_count, weapon_order[10];
int file_exists(char *);
#pragma aux file_exists parm [eax] modify exact [eax]
void __cdecl setup_error(char *, ...);
int load_script(char *);
#pragma aux load_script parm [eax] modify exact [eax]
void get_string(int, char *, char *, void *);
#pragma aux get_string parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void get_number(int, char *, char *, void *);
#pragma aux get_number parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
unsigned char find_option(char *);
#pragma aux find_option parm [eax] value [al] modify exact [eax ebx ecx edx]
/* Callee removes the final stack argument; other arguments use registers. */
void copy_option(char *destination, char *source, unsigned limit, char *file, unsigned line);
#pragma aux copy_option parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void append_extension(char *destination, char *source, char *file, unsigned line, unsigned limit);
#pragma aux append_extension parm routine [eax] [edx] [ebx] [ecx] modify exact [eax edx]
void __pascal set_format_context(char *, unsigned);
#pragma aux (__pascal) set_format_context modify exact [eax ebx ecx edx]
void __pascal set_index_context(char *, unsigned);
#pragma aux (__pascal) set_index_context modify exact [eax ebx ecx edx]
int __cdecl print_message(char *, ...);
uint32 __cdecl format_key(uint32, uint32, ...);
#pragma aux format_key modify exact [eax]
void clear_mappings(void);
#pragma aux clear_mappings modify exact [eax ebx ecx edx]
void read_keys(void);
#pragma aux read_keys modify exact [eax ebx ecx edx]
void setup_mouse(int handle);
#pragma aux setup_mouse parm [eax] modify exact [eax]
void setup_joystick(int handle);
#pragma aux setup_joystick parm [eax] modify exact [eax]
void setup_gamepad(int handle);
#pragma aux setup_gamepad parm [eax] modify exact [eax]
// Packed field offsets are measured from Deer relocation targets.
struct settings {
    unsigned char state_bf9f4;
    unsigned char reserved_bf9f5[310];
    int state_bfb2b;
    int state_bfb2f;
    unsigned char reserved_bfb33[28];
    int screen_size;
    int state_bfb53;
    int state_bfb57;
    unsigned char reserved_bfb5b[1136];
    int state_bffcb;
    int state_bffcf;
    unsigned char reserved_bffd3[32];
    int state_bfff3;
};
extern struct settings settings;
extern int sound, music, voice, ambience, effects_volume, music_volume, reverse_stereo;
extern unsigned char initial_aim;

extern char data_bfa74[];
extern char data_bfb2f[];
extern char data_bf9f4[];
extern char data_bffcb[];
extern char data_bfb2b[];
extern char data_bfb33[];
extern char data_c0080[];
extern char data_c0064[];
extern char data_c0070[];
extern char data_bffb3[];
extern char data_bfb4f[];
extern char data_bfb53[];
extern char data_bfb57[];
extern char data_c00b8[];
extern char data_c00b4[];
extern char data_c00a0[];
extern char data_c00a4[];
extern char data_c0058[];
extern char data_c0054[];
extern char data_c005c[];
extern char data_c0060[];
extern char data_c00a8[];
extern char data_c00ac[];
extern char data_c00b0[];
extern char data_c0068[];
extern char data_c0074[];
extern char data_bfffb[];
extern char data_c006c[];
extern char data_8c36a[];
extern char data_c0084[];
extern char data_c0088[];
extern char data_c008c[];
extern char data_c0090[];
extern char data_c0094[];
extern char data_c009c[];
extern char data_c007c[];
extern char data_bfb3b[];
void read_setup(void)
{
    int dummy;
    char macro_name[] = "RedneckMacro# ";
    if (!file_exists(setup_path)) setup_error(cfg_missing_file, setup_path);
    sound = 1;
    music = 1;
    voice = 1;
    ambience = 1;
    effects_volume = 192;
    music_volume = 128;
    reverse_stereo = 0;
    initial_aim = 0;
    settings.screen_size = 8;
    settings.state_bfb2b = 1;
    settings.state_bfb2f = 1;
    settings.state_bffcb = 1;
    settings.state_bfb53 = 0;
    settings.state_bf9f4 = 0;
    settings.state_bfb57 = 0;
    settings.state_bfff3 = 1;
    settings.state_bffcf = 1;
    script_handle = load_script(setup_path);
    for (dummy = 0; dummy < 10; dummy++) {
        macro_name[13] = dummy + '0';
        get_string(script_handle, cfg_comm_setup, macro_name, chat_macros[dummy]);
    }
    get_string(script_handle, cfg_comm_setup, cfg_player_name, player_name);
    dummy = find_option(cfg_name_option);
    if (dummy) copy_option(player_name, argument_vector[dummy + 1], 13, cfg_source, 0x22b);
    dummy = find_option(cfg_map_option);
    if (dummy) {
        copy_option(map_path, argument_vector[dummy + 1], 128, cfg_source, 0x230);
        if (!strchr(map_path, '.')) append_extension(map_path, cfg_map_extension, cfg_source, 0x232, 128);
        set_format_context(cfg_source, 0x233);
        print_message(cfg_map_message, map_path);
    } else map_path[0] = 0;
    get_string(script_handle, cfg_comm_setup, cfg_rts_name, &data_bfa74);
    get_number(script_handle, cfg_screen_setup, cfg_shadows, &data_bfb2f);
    get_string(script_handle, cfg_screen_setup, cfg_password, &data_bf9f4);
    get_number(script_handle, cfg_screen_setup, cfg_detail, &data_bffcb);
    get_number(script_handle, cfg_screen_setup, cfg_tilt, &data_bfb2b);
    get_number(script_handle, cfg_screen_setup, cfg_messages, &data_bfb33);
    get_number(script_handle, cfg_screen_setup, cfg_screen_width, &data_c0080);
    get_number(script_handle, cfg_screen_setup, cfg_screen_height, &data_c0064);
    get_number(script_handle, cfg_screen_setup, cfg_screen_mode, &data_c0070);
    get_number(script_handle, cfg_screen_setup, cfg_screen_gamma, &data_bffb3);
    get_number(script_handle, cfg_screen_setup, cfg_screen_size, &data_bfb4f);
    get_number(script_handle, cfg_screen_setup, cfg_out, &data_bfb53);
    get_number(script_handle, cfg_misc, cfg_executions, &execution_count);
    execution_count++;
    get_number(script_handle, cfg_misc, cfg_run_mode, &data_bfb3b);
    get_number(script_handle, cfg_misc, cfg_crosshairs, &data_bfb57);

    if (!weapon_order[0] && !weapon_order[1]) {
        weapon_order[0]=3; weapon_order[1]=4; weapon_order[2]=5; weapon_order[3]=7;
        weapon_order[4]=8; weapon_order[5]=6; weapon_order[6]=0; weapon_order[7]=2;
        weapon_order[8]=9; weapon_order[9]=1;
        for (dummy=0; dummy<10; dummy++) {
            set_index_context(cfg_source, 0x25d);
            format_key((uint32)text_buffer, (uint32)cfg_weapon_choice, dummy);
            get_number(script_handle, cfg_misc, text_buffer, &weapon_order[dummy]);
        }
    }
    get_number(script_handle, cfg_sound_setup, cfg_fx_device, &data_c00b8);
    get_number(script_handle, cfg_sound_setup, cfg_music_device, &data_c00b4);
    get_number(script_handle, cfg_sound_setup, cfg_fx_volume, &data_c00a0);
    get_number(script_handle, cfg_sound_setup, cfg_music_volume, &data_c00a4);
    get_number(script_handle, cfg_sound_setup, cfg_sound_toggle, &data_c0058);
    get_number(script_handle, cfg_sound_setup, cfg_music_toggle, &data_c0054);
    get_number(script_handle, cfg_sound_setup, cfg_voice_toggle, &data_c005c);
    get_number(script_handle, cfg_sound_setup, cfg_ambience_toggle, &data_c0060);
    get_number(script_handle, cfg_sound_setup, cfg_voices, &data_c00a8);
    get_number(script_handle, cfg_sound_setup, cfg_channels, &data_c00ac);
    get_number(script_handle, cfg_sound_setup, cfg_bits, &data_c00b0);
    get_number(script_handle, cfg_sound_setup, cfg_mix_rate, &data_c0068);
    get_number(script_handle, cfg_sound_setup, cfg_midi_port, &data_c0074);
    get_number(script_handle, cfg_sound_setup, cfg_blaster_address, &dummy);
    *(int *)&data_c0084 = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_blaster_type, &dummy);
    *(int *)&data_c0088 = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_blaster_interrupt, &dummy);
    *(int *)&data_c008c = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_blaster_dma8, &dummy);
    *(int *)&data_c0090 = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_blaster_dma16, &dummy);
    *(int *)&data_c0094 = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_blaster_emu, &dummy);
    *(int *)&data_c009c = dummy;
    get_number(script_handle, cfg_sound_setup, cfg_reverse_stereo, &dummy);
    *(int *)&data_c007c = dummy;
    get_number(script_handle, cfg_controls, cfg_controller_type, &controller_type);
    get_number(script_handle, cfg_controls, cfg_mouse_flip, &data_bfffb);
    get_number(script_handle, cfg_controls, cfg_mouse_aiming, &data_c006c);
    get_number(script_handle, cfg_controls, cfg_game_mouse_aiming, &data_8c36a);
    clear_mappings();
    read_keys();
    switch (controller_type) {
    case 1:
        setup_mouse(script_handle);
        break;
    default:
        setup_mouse(script_handle);
    case 2:
    case 5:
    case 6:
        setup_joystick(script_handle);
        break;
    case 4:
        setup_gamepad(script_handle);
        break;
    }
    setup_read = 1;
}
