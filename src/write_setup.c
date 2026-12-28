#include "cfgtext.h"
#include "USERDEFS.H"
#include "PLAYER.H"
#include "CFGVARS.H"

typedef unsigned int uint32;
extern int setup_read;
extern short myconnectindex;
extern const char setup_path[];
extern char choice_buffer[];
void put_number(int handle, const char *section, const char *key, int value, int flags, int base);
#pragma aux put_number parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void put_string(int handle, const char *section, const char *key, char *value);
#pragma aux put_string parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void __pascal debug_line(uint32 file, uint32 line);
#pragma aux (__pascal) debug_line modify exact [eax ebx ecx edx]
uint32 __cdecl format_key(uint32 destination, uint32 format, ...);
#pragma aux format_key modify exact [eax ebx ecx edx]
int mouse_sensitivity(void);
#pragma aux mouse_sensitivity value [eax] modify exact [eax ebx ecx edx]
void save_script(int handle, const char *path);
#pragma aux save_script parm [eax] [edx] modify exact [eax ebx ecx edx]
void free_script(int handle);
#pragma aux free_script parm [eax] modify exact [eax ebx ecx edx]
/* Keep the current player's index in ECX through the aim-mode lookup. */
extern int player_number(int);
#pragma aux player_number = parm nomemory [ecx] value [ecx] modify exact nomemory [];

void write_setup(void)
{
    int i, sensitivity;
    if (setup_read == 0)
        return;
    put_number(setup.script_handle, cfg_screen_setup, cfg_shadows, ud.shadows, 0, 0);
    put_string(setup.script_handle, cfg_screen_setup, cfg_password, ud.pwlockout);
    put_number(setup.script_handle, cfg_screen_setup, cfg_detail, ud.detail, 0, 0);
    put_number(setup.script_handle, cfg_screen_setup, cfg_tilt, ud.screen_tilting, 0, 0);
    put_number(setup.script_handle, cfg_screen_setup, cfg_messages, ud.fta_on, 0, 0);
    put_number(setup.script_handle, cfg_screen_setup, cfg_out, ud.lockout, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_fx_volume, setup.effects_volume, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_music_volume, setup.music_volume, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_sound_toggle, setup.sound, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_voice_toggle, setup.voice, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_ambience_toggle, setup.ambience, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_music_toggle, setup.music, 0, 0);
    put_number(setup.script_handle, cfg_sound_setup, cfg_reverse_stereo, setup.reverse_stereo, 0, 0);
    put_number(setup.script_handle, cfg_screen_setup, cfg_screen_size, ud.screen_size, 0, 0);
    put_number(setup.script_handle, cfg_screen_setup, cfg_screen_gamma, ud.brightness, 0, 0);
    put_number(setup.script_handle, cfg_misc, cfg_executions, ud.executions, 0, 0);
    put_number(setup.script_handle, cfg_misc, cfg_run_mode, ud.auto_run, 0, 0);
    put_number(setup.script_handle, cfg_misc, cfg_crosshairs, ud.crosshair, 0, 0);
    put_number(setup.script_handle, cfg_controls, cfg_mouse_flip, ud.mouseflip, 0, 0);
    {
        int index = player_number(myconnectindex);
        put_number(setup.script_handle, cfg_controls, cfg_game_mouse_aiming, players[index].aim_mode, 0, 0);
    }
    for (i = 0; i < 10; ++i) {
        debug_line((uint32)cfg_source, 719);
        format_key((uint32)choice_buffer, (uint32)cfg_weapon_choice, i);
        put_number(setup.script_handle, cfg_misc, choice_buffer, ud.wchoice[myconnectindex][i], 0, 0);
    }
    switch (setup.controller_type) {
    case 1:
        sensitivity = mouse_sensitivity();
        put_number(setup.script_handle, cfg_controls, cfg_sensitivity, sensitivity, 0, 0);
        break;
    }
    save_script(setup.script_handle, setup_path);
    free_script(setup.script_handle);
}
