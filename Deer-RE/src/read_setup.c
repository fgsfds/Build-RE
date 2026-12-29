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
#include "USERDEFS.H"
#include "PLAYER.H"
#include "CFGVARS.H"

typedef unsigned int uint32;
char *strchr(const char *, int);
#pragma intrinsic(strchr)
extern char setup_path[];
extern char map_path[], text_buffer[];
extern char player_name[13];
extern char **argument_vector;
extern int setup_read;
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
/* NAME keeps its argument index in EDX. MAP keeps the destination in EAX.
 * Both constraints use Watcom's register convention and emit no instructions. */
int name_index(int);
#pragma aux name_index = parm nomemory [edx] value [edx] modify exact nomemory [];
char *map_destination(char *);
#pragma aux map_destination = parm nomemory [eax] value [eax] modify exact nomemory [];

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

void read_setup(void)
{
    int dummy;
    char macro_name[] = "RedneckMacro# ";
    if (!file_exists(setup_path)) setup_error(cfg_missing_file, setup_path);
    setup.sound = 1;
    setup.music = 1;
    setup.voice = 1;
    setup.ambience = 1;
    setup.effects_volume = 192;
    setup.music_volume = 128;
    setup.reverse_stereo = 0;
    players[0].aim_mode = 0;
    ud.screen_size = 8;
    ud.screen_tilting = 1;
    ud.shadows = 1;
    ud.detail = 1;
    ud.lockout = 0;
    ud.pwlockout[0] = 0;
    ud.crosshair = 0;
    ud.m_marker = 1;
    ud.m_ffire = 1;
    setup.script_handle = load_script(setup_path);
    for (dummy = 0; dummy < 10; dummy++) {
        macro_name[13] = dummy + '0';
        get_string(setup.script_handle, cfg_comm_setup, macro_name, ud.ridecule[dummy]);
    }
    get_string(setup.script_handle, cfg_comm_setup, cfg_player_name, player_name);
    dummy = find_option(cfg_name_option);
    if (dummy)
        copy_option(player_name, argument_vector[name_index(dummy) + 1], 13, cfg_source, 0x22b);
    dummy = find_option(cfg_map_option);
    if (dummy) {
        copy_option(map_destination(map_path), argument_vector[dummy + 1], 128, cfg_source, 0x230);
        if (!strchr(map_path, '.')) append_extension(map_path, cfg_map_extension, cfg_source, 0x232, 128);
        set_format_context(cfg_source, 0x233);
        print_message(cfg_map_message, map_path);
    } else map_path[0] = 0;
    get_string(setup.script_handle, cfg_comm_setup, cfg_rts_name, ud.rtsname);
    get_number(setup.script_handle, cfg_screen_setup, cfg_shadows, &ud.shadows);
    get_string(setup.script_handle, cfg_screen_setup, cfg_password, ud.pwlockout);
    get_number(setup.script_handle, cfg_screen_setup, cfg_detail, &ud.detail);
    get_number(setup.script_handle, cfg_screen_setup, cfg_tilt, &ud.screen_tilting);
    get_number(setup.script_handle, cfg_screen_setup, cfg_messages, &ud.fta_on);
    get_number(setup.script_handle, cfg_screen_setup, cfg_screen_width, &setup.screen_width);
    get_number(setup.script_handle, cfg_screen_setup, cfg_screen_height, &setup.screen_height);
    get_number(setup.script_handle, cfg_screen_setup, cfg_screen_mode, &setup.screen_mode);
    get_number(setup.script_handle, cfg_screen_setup, cfg_screen_gamma, &ud.brightness);
    get_number(setup.script_handle, cfg_screen_setup, cfg_screen_size, &ud.screen_size);
    get_number(setup.script_handle, cfg_screen_setup, cfg_out, &ud.lockout);
    get_number(setup.script_handle, cfg_misc, cfg_executions, &ud.executions);
    ud.executions++;
    get_number(setup.script_handle, cfg_misc, cfg_run_mode, &ud.auto_run);
    get_number(setup.script_handle, cfg_misc, cfg_crosshairs, &ud.crosshair);

    if (!ud.wchoice[0][0] && !ud.wchoice[0][1]) {
        ud.wchoice[0][0]=3; ud.wchoice[0][1]=4; ud.wchoice[0][2]=5; ud.wchoice[0][3]=7;
        ud.wchoice[0][4]=8; ud.wchoice[0][5]=6; ud.wchoice[0][6]=0; ud.wchoice[0][7]=2;
        ud.wchoice[0][8]=9; ud.wchoice[0][9]=1;
        for (dummy=0; dummy<10; dummy++) {
            set_index_context(cfg_source, 0x25d);
            format_key((uint32)text_buffer, (uint32)cfg_weapon_choice, dummy);
            get_number(setup.script_handle, cfg_misc, text_buffer, &ud.wchoice[0][dummy]);
        }
    }
    get_number(setup.script_handle, cfg_sound_setup, cfg_fx_device, &setup.fx_device);
    get_number(setup.script_handle, cfg_sound_setup, cfg_music_device, &setup.music_device);
    get_number(setup.script_handle, cfg_sound_setup, cfg_fx_volume, &setup.effects_volume);
    get_number(setup.script_handle, cfg_sound_setup, cfg_music_volume, &setup.music_volume);
    get_number(setup.script_handle, cfg_sound_setup, cfg_sound_toggle, &setup.sound);
    get_number(setup.script_handle, cfg_sound_setup, cfg_music_toggle, &setup.music);
    get_number(setup.script_handle, cfg_sound_setup, cfg_voice_toggle, &setup.voice);
    get_number(setup.script_handle, cfg_sound_setup, cfg_ambience_toggle, &setup.ambience);
    get_number(setup.script_handle, cfg_sound_setup, cfg_voices, &setup.voices);
    get_number(setup.script_handle, cfg_sound_setup, cfg_channels, &setup.channels);
    get_number(setup.script_handle, cfg_sound_setup, cfg_bits, &setup.bits);
    get_number(setup.script_handle, cfg_sound_setup, cfg_mix_rate, &setup.mix_rate);
    get_number(setup.script_handle, cfg_sound_setup, cfg_midi_port, &setup.midi_port);
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_address, &dummy);
    setup.blaster.Address = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_type, &dummy);
    setup.blaster.Type = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_interrupt, &dummy);
    setup.blaster.Interrupt = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_dma8, &dummy);
    setup.blaster.Dma8 = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_dma16, &dummy);
    setup.blaster.Dma16 = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_blaster_emu, &dummy);
    setup.blaster.Emu = dummy;
    get_number(setup.script_handle, cfg_sound_setup, cfg_reverse_stereo, &dummy);
    setup.reverse_stereo = dummy;
    get_number(setup.script_handle, cfg_controls, cfg_controller_type, &setup.controller_type);
    get_number(setup.script_handle, cfg_controls, cfg_mouse_flip, &ud.mouseflip);
    get_number(setup.script_handle, cfg_controls, cfg_mouse_aiming, &setup.mouse_aiming);
    get_number(setup.script_handle, cfg_controls, cfg_game_mouse_aiming, &players[0].setup_aim);
    clear_mappings();
    read_keys();
    switch (setup.controller_type) {
    case 1:
        setup_mouse(setup.script_handle);
        break;
    default:
        setup_mouse(setup.script_handle);
    case 2:
    case 5:
    case 6:
        setup_joystick(setup.script_handle);
        break;
    case 4:
        setup_gamepad(setup.script_handle);
        break;
    }
    setup_read = 1;
}
