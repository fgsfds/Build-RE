#include "cfgtext.h"
#include "USERDEFS.H"

typedef unsigned int uint32;
extern int setup_read, script_handle, controller_type;
extern short current_player;
extern const char setup_path[];
extern char choice_buffer[];
struct player_state { unsigned char aim_mode; unsigned char reserved[1570]; };
extern struct player_state players[];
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
extern int data_c00a0;
extern int data_c00a4;
extern int data_c0058;
extern int data_c005c;
extern int data_c0060;
extern int data_c0054;
extern int data_c007c;
/* Keep the current player's index in ECX through the aim-mode lookup. */
extern int player_number(int);
#pragma aux player_number = parm nomemory [ecx] value [ecx] modify exact nomemory [];

void write_setup(void)
{
    int i, sensitivity;
    if (setup_read == 0)
        return;
    put_number(script_handle, cfg_screen_setup, cfg_shadows, ud.shadows, 0, 0);
    put_string(script_handle, cfg_screen_setup, cfg_password, ud.pwlockout);
    put_number(script_handle, cfg_screen_setup, cfg_detail, ud.detail, 0, 0);
    put_number(script_handle, cfg_screen_setup, cfg_tilt, ud.screen_tilting, 0, 0);
    put_number(script_handle, cfg_screen_setup, cfg_messages, ud.fta_on, 0, 0);
    put_number(script_handle, cfg_screen_setup, cfg_out, ud.lockout, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_fx_volume, data_c00a0, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_music_volume, data_c00a4, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_sound_toggle, data_c0058, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_voice_toggle, data_c005c, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_ambience_toggle, data_c0060, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_music_toggle, data_c0054, 0, 0);
    put_number(script_handle, cfg_sound_setup, cfg_reverse_stereo, data_c007c, 0, 0);
    put_number(script_handle, cfg_screen_setup, cfg_screen_size, ud.screen_size, 0, 0);
    put_number(script_handle, cfg_screen_setup, cfg_screen_gamma, ud.brightness, 0, 0);
    put_number(script_handle, cfg_misc, cfg_executions, ud.executions, 0, 0);
    put_number(script_handle, cfg_misc, cfg_run_mode, ud.auto_run, 0, 0);
    put_number(script_handle, cfg_misc, cfg_crosshairs, ud.crosshair, 0, 0);
    put_number(script_handle, cfg_controls, cfg_mouse_flip, ud.mouseflip, 0, 0);
    {
        int index = player_number(current_player);
        put_number(script_handle, cfg_controls, cfg_game_mouse_aiming, players[index].aim_mode, 0, 0);
    }
    for (i = 0; i < 10; ++i) {
        debug_line((uint32)cfg_source, 719);
        format_key((uint32)choice_buffer, (uint32)cfg_weapon_choice, i);
        put_number(script_handle, cfg_misc, choice_buffer, ud.wchoice[current_player][i], 0, 0);
    }
    switch (controller_type) {
    case 1:
        sensitivity = mouse_sensitivity();
        put_number(script_handle, cfg_controls, cfg_sensitivity, sensitivity, 0, 0);
        break;
    }
    save_script(script_handle, setup_path);
    free_script(script_handle);
}
