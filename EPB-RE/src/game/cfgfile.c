/* Reconstructed EPB save slot scan and configuration I/O. */
#include "player.h"
#define BYTEVERSION 117
struct File;
/* The template lives in CODE between the RTS routines and the setup
 * chooser. Its space before the terminator is replaced by a digit. */
struct MacroKey {
    char text[15];
};
extern struct MacroKey macro_template;
extern struct File *fopen(const char *, const char *);
extern void dfread(void *, unsigned, unsigned, struct File *);
extern int fclose(struct File *), SafeFileExists(const char *);
extern char save_pattern[], save_read_mode[], savegame[][22], setup_file[], setup_missing[];
extern char comm_setup[], key_player_name[], local_name[], parm_name[], parm_map[], **_argv;
extern char ridecule[][40], boardfilename[128], map_extension[], using_level[], key_rts_name[],
    rts_name[];
extern char screen_setup[], sound_setup[], misc_setup[], controls_setup[], weapon_choice[], buf[],
    key_mouse_sensitivity[];
extern char setup_password[];
extern long setup_handle, setup_loaded, wchoice[][17];
extern short myconnectindex;
extern void Error(char *, ...), CONFIG_SetDefaults(void);
extern int printf(const char *, ...), sprintf(char *, const char *, ...);
extern char CheckParm(char *), *strcpy(char *, const char *), *strcat(char *, const char *),
    *strchr(const char *, int);
extern long SCRIPT_Load(char *), SCRIPT_GetNumber(long, char *, char *, long *);
extern void SCRIPT_GetString(long, char *, char *, char *);
extern void SCRIPT_PutNumber(long, char *, char *, long, long, long);
extern void SCRIPT_PutString(long, char *, char *, char *);
extern void SCRIPT_Save(long, char *), SCRIPT_Free(long);
extern void CONTROL_ClearAssignments(void), CONFIG_ReadKeys(void);
extern void CONFIG_SetupMouse(long), CONFIG_SetupJoystick(long), CONFIG_SetupGamePad(long);
extern long CONTROL_GetMouseSensitivity(void);
extern char key_shadows[], key_password[], key_detail[], key_tilt[], key_messages[],
    key_screen_width[], key_screen_height[], key_screen_mode[], key_screen_gamma[],
    key_screen_size[], key_out[];
extern long shadows, detail, screen_tilting, fta_on, screen_width, screen_height, screen_mode,
    brightness, screen_size, lockout;
extern char key_executions[], key_run_mode[], key_crosshairs[];
extern long executions, auto_run, crosshair;
extern char key_fxdevice[], key_music_device[], key_fx_volume[], key_music_volume[],
    key_sound_toggle[], key_music_toggle[], key_voice_toggle[], key_ambience_toggle[],
    key_num_voices[], key_num_channels[], key_num_bits[], key_mix_rate[], key_midi_port[],
    key_blaster_address[], key_blaster_type[], key_blaster_interrupt[], key_blaster_dma8[],
    key_blaster_dma16[], key_blaster_emu[], key_reverse_stereo[];
extern long FXDevice, music_device, fx_volume, music_volume, SoundToggle, music_enabled,
    VoiceToggle, AmbienceToggle, NumVoices, num_channels, num_bits, mix_rate, midi_port,
    blaster_address, blaster_type, blaster_interrupt, blaster_dma8, blaster_dma16, blaster_emu,
    reverse_stereo;
extern char key_controller_type[], key_mouse_aiming_flipped[], key_mouse_aiming[],
    key_game_mouse_aiming[], key_aiming_flag[];
extern long ControllerType, mouseflip, MouseAiming, myaimmode;

void readsavenames(void)
{
    char *fn = save_pattern;
    short i;
    struct File *fp;
    long ver;
    for (i = 0; i < 10; i++) {
        fn[4] = i + '0';
        fp = fopen(fn, save_read_mode);
        if (fp == 0)
            continue;
        dfread(&ver, 4, 1, fp);
        /* A different version stops the whole scan before fclose. */
        if (ver != BYTEVERSION)
            return;
        dfread(&ver, 4, 1, fp);
        dfread(savegame[i], 19, 1, fp);
        fclose(fp);
    }
}

/* The release expects complete command line options and configuration
 * strings that fit their destinations. The parser stores 32-bit numbers
 * directly into the original settings. */
void CONFIG_ReadSetup(void)
{
    struct MacroKey name = macro_template;
    long i;
    if (!SafeFileExists(setup_file))
        Error(setup_missing, setup_file);
    CONFIG_SetDefaults();
    setup_handle = SCRIPT_Load(setup_file);
    for (i = 0; i < 10; i++) {
        name.text[13] = i + '0';
        SCRIPT_GetString(setup_handle, comm_setup, name.text, ridecule[i]);
    }
    SCRIPT_GetString(setup_handle, comm_setup, key_player_name, local_name);
    i = CheckParm(parm_name);
    if (i)
        strcpy(local_name, _argv[i + 1]);
    i = CheckParm(parm_map);
    if (i) {
        strcpy(boardfilename, _argv[i + 1]);
        if (!strchr(boardfilename, '.'))
            strcat(boardfilename, map_extension);
        printf(using_level, boardfilename);
    } else
        boardfilename[0] = 0;
    SCRIPT_GetString(setup_handle, comm_setup, key_rts_name, rts_name);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_shadows, &shadows);
    SCRIPT_GetString(setup_handle, screen_setup, key_password, setup_password);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_detail, &detail);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_tilt, &screen_tilting);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_messages, &fta_on);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_screen_width, &screen_width);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_screen_height, &screen_height);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_screen_mode, &screen_mode);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_screen_gamma, &brightness);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_screen_size, &screen_size);
    SCRIPT_GetNumber(setup_handle, screen_setup, key_out, &lockout);
    SCRIPT_GetNumber(setup_handle, misc_setup, key_executions, &executions);
    executions += 1UL;
    SCRIPT_GetNumber(setup_handle, misc_setup, key_run_mode, &auto_run);
    SCRIPT_GetNumber(setup_handle, misc_setup, key_crosshairs, &crosshair);
    if (wchoice[0][0] == 0 && wchoice[0][1] == 0) {
        wchoice[0][0] = 3;
        wchoice[0][1] = 4;
        wchoice[0][2] = 5;
        wchoice[0][3] = 7;
        wchoice[0][4] = 8;
        wchoice[0][5] = 6;
        wchoice[0][6] = 0;
        wchoice[0][7] = 2;
        wchoice[0][8] = 9;
        wchoice[0][9] = 1;
        for (i = 0; i < 10; i++) {
            sprintf(buf, weapon_choice, i);
            SCRIPT_GetNumber(setup_handle, misc_setup, buf, &wchoice[0][i]);
        }
    }
    SCRIPT_GetNumber(setup_handle, sound_setup, key_fxdevice, &FXDevice);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_music_device, &music_device);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_fx_volume, &fx_volume);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_music_volume, &music_volume);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_sound_toggle, &SoundToggle);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_music_toggle, &music_enabled);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_voice_toggle, &VoiceToggle);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_ambience_toggle, &AmbienceToggle);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_num_voices, &NumVoices);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_num_channels, &num_channels);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_num_bits, &num_bits);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_mix_rate, &mix_rate);
    SCRIPT_GetNumber(setup_handle, sound_setup, key_midi_port, &midi_port);
    /* A missing or defaulted Blaster field keeps i. It starts with
     * the map switch index or 10 after the weapon choice loop. */
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_address, &i);
    blaster_address = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_type, &i);
    blaster_type = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_interrupt, &i);
    blaster_interrupt = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_dma8, &i);
    blaster_dma8 = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_dma16, &i);
    blaster_dma16 = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_blaster_emu, &i);
    blaster_emu = i;
    SCRIPT_GetNumber(setup_handle, sound_setup, key_reverse_stereo, &i);
    reverse_stereo = i;
    SCRIPT_GetNumber(setup_handle, controls_setup, key_controller_type, &ControllerType);
    SCRIPT_GetNumber(setup_handle, controls_setup, key_mouse_aiming_flipped, &mouseflip);
    SCRIPT_GetNumber(setup_handle, controls_setup, key_mouse_aiming, &MouseAiming);
    SCRIPT_GetNumber(setup_handle, controls_setup, key_game_mouse_aiming, &ps[0].aim_mode);
    SCRIPT_GetNumber(setup_handle, controls_setup, key_aiming_flag, &myaimmode);

    CONTROL_ClearAssignments();
    CONFIG_ReadKeys();
    switch (ControllerType) {
    case 1:
        CONFIG_SetupMouse(setup_handle);
        break;
    default:
    case 3:
        CONFIG_SetupMouse(setup_handle);
        /* Fall through to configure both devices. */
    case 2:
    case 5:
    case 6:
        CONFIG_SetupJoystick(setup_handle);
        break;
    case 4:
        CONFIG_SetupGamePad(setup_handle);
        break;
    }
    setup_loaded = 1;
}

/* Write the selected player's settings. Only controller type 1
 * persists sensitivity, even though type 3 also configures the mouse. */
void CONFIG_WriteSetup(void)
{
    long i, sensitivity;
    if (!setup_loaded)
        return;
    SCRIPT_PutNumber(setup_handle, screen_setup, key_shadows, shadows, 0, 0);
    SCRIPT_PutString(setup_handle, screen_setup, key_password, setup_password);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_detail, detail, 0, 0);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_tilt, screen_tilting, 0, 0);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_messages, fta_on, 0, 0);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_out, lockout, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_fx_volume, fx_volume, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_music_volume, music_volume, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_sound_toggle, SoundToggle, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_voice_toggle, VoiceToggle, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_ambience_toggle, AmbienceToggle, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_music_toggle, music_enabled, 0, 0);
    SCRIPT_PutNumber(setup_handle, sound_setup, key_reverse_stereo, reverse_stereo, 0, 0);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_screen_size, screen_size, 0, 0);
    SCRIPT_PutNumber(setup_handle, screen_setup, key_screen_gamma, brightness, 0, 0);
    SCRIPT_PutNumber(setup_handle, misc_setup, key_executions, executions, 0, 0);
    SCRIPT_PutNumber(setup_handle, misc_setup, key_run_mode, auto_run, 0, 0);
    SCRIPT_PutNumber(setup_handle, misc_setup, key_crosshairs, crosshair, 0, 0);
    SCRIPT_PutNumber(setup_handle, controls_setup, key_mouse_aiming_flipped, mouseflip, 0, 0);
    SCRIPT_PutNumber(setup_handle, controls_setup, key_mouse_aiming, MouseAiming, 0, 0);
    SCRIPT_PutNumber(setup_handle, controls_setup, key_game_mouse_aiming,
                     ps[myconnectindex].aim_mode, 0, 0);
    SCRIPT_PutNumber(setup_handle, controls_setup, key_aiming_flag, myaimmode, 0, 0);

    for (i = 0; i < 10; i++) {
        sprintf(buf, weapon_choice, i);
        SCRIPT_PutNumber(setup_handle, misc_setup, buf, wchoice[myconnectindex][i], 0, 0);
    }
    switch (ControllerType) {
    case 1:
        sensitivity = CONTROL_GetMouseSensitivity();
        SCRIPT_PutNumber(setup_handle, controls_setup, key_mouse_sensitivity, sensitivity, 0, 0);
        break;
    }
    SCRIPT_Save(setup_handle, setup_file);
    SCRIPT_Free(setup_handle);
}
