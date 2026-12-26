/* Shared CONFIG.C strings, in original initialized data order.
 * Instantiate the writable DOS arrays once in config_select.c. The slot
 * reader changes the underscore in game_.sav to the current slot digit.
 * Round each array including its terminator up to a four-byte boundary.
 * This follows Fate-RE's fixed-size save strings and Watcom DATA placement.
 * https://github.com/fgsfds/Fate-RE/blob/2d790fadfdca386db7f680633b732f376bce247f/src/fate/save_game_strings.c
 */
#ifndef CONFIG_TEXT_H
#define CONFIG_TEXT_H

#ifdef CONFIG_TEXT_OWNER
#pragma data_seg("_DATA", "DATA")
#define CONFIG_TEXT(name, text) char name[(sizeof(text) + 3) & ~3U] = text
#else
#define CONFIG_TEXT(name, text) extern char name[]
#endif

/* Configuration file selection */
CONFIG_TEXT(cfg_source, "config.c");
CONFIG_TEXT(cfg_default_file, "HUNTING.CFG");
CONFIG_TEXT(cfg_pattern, "SETUPFILE");
CONFIG_TEXT(cfg_multiple_files, "\nMultiple Configuration Files Encountered\n");
CONFIG_TEXT(cfg_separator, "========================================\n");
CONFIG_TEXT(cfg_choose_file, "Please choose a configuration file from the following list by pressing its\n");
CONFIG_TEXT(cfg_choose_letter, "corresponding letter:\n");
CONFIG_TEXT(cfg_choice, "%c. %s\n");
CONFIG_TEXT(cfg_default_choice, "%c. %s <DEFAULT>\n");
CONFIG_TEXT(cfg_newline, "\n");
CONFIG_TEXT(cfg_timeout, "(%s will be used if no selection is made within 10 seconds.)\n\n");
CONFIG_TEXT(cfg_countdown, "%ld seconds left. \r");
CONFIG_TEXT(cfg_blank_line, "\n\n");
CONFIG_TEXT(cfg_selected, "Using Setup file: '%s'\n");

/* Analog controls and keyboard */
CONFIG_TEXT(cfg_turning, "analog_turning");
CONFIG_TEXT(cfg_strafing, "analog_strafing");
CONFIG_TEXT(cfg_moving, "analog_moving");
CONFIG_TEXT(cfg_looking, "analog_lookingupanddown");
CONFIG_TEXT(cfg_key_definitions, "KeyDefinitions");

/* Mouse */
CONFIG_TEXT(cfg_mouse_button, "MouseButton%ld");
CONFIG_TEXT(cfg_controls, "Controls");
CONFIG_TEXT(cfg_mouse_clicked, "MouseButtonClicked%ld");
CONFIG_TEXT(cfg_mouse_analog, "MouseAnalogAxes%ld");
CONFIG_TEXT(cfg_mouse_negative, "MouseDigitalAxes%ld_0");
CONFIG_TEXT(cfg_mouse_positive, "MouseDigitalAxes%ld_1");
CONFIG_TEXT(cfg_mouse_scale, "MouseAnalogScale%ld");
CONFIG_TEXT(cfg_sensitivity, "MouseSensitivity");

/* Gamepad and joystick */
CONFIG_TEXT(cfg_joystick_button, "JoystickButton%ld");
CONFIG_TEXT(cfg_joystick_clicked, "JoystickButtonClicked%ld");
CONFIG_TEXT(cfg_gamepad_negative, "GamePadDigitalAxes%ld_0");
CONFIG_TEXT(cfg_gamepad_positive, "GamePadDigitalAxes%ld_1");
CONFIG_TEXT(cfg_joystick_port, "JoystickPort");
CONFIG_TEXT(cfg_joystick_analog, "JoystickAnalogAxes%ld");
CONFIG_TEXT(cfg_joystick_negative, "JoystickDigitalAxes%ld_0");
CONFIG_TEXT(cfg_joystick_positive, "JoystickDigitalAxes%ld_1");
CONFIG_TEXT(cfg_joystick_scale, "JoystickAnalogScale%ld");
CONFIG_TEXT(cfg_enable_rudder, "EnableRudder");

/* Save slots */
CONFIG_TEXT(cfg_save_filename, "game_.sav");
CONFIG_TEXT(cfg_read_binary, "rb");

/* Setup file sections and options */
CONFIG_TEXT(cfg_missing_file, "ReadSetup: %s does not exist\n           Please run SETUP.EXE\n");
CONFIG_TEXT(cfg_comm_setup, "Comm Setup");
CONFIG_TEXT(cfg_player_name, "PlayerName");
CONFIG_TEXT(cfg_name_option, "NAME");
CONFIG_TEXT(cfg_map_option, "MAP");
CONFIG_TEXT(cfg_map_extension, ".map");
CONFIG_TEXT(cfg_map_message, "Using level: '%s'.\n");
CONFIG_TEXT(cfg_rts_name, "RTSName");
CONFIG_TEXT(cfg_shadows, "Shadows");
CONFIG_TEXT(cfg_screen_setup, "Screen Setup");
CONFIG_TEXT(cfg_password, "Password");
CONFIG_TEXT(cfg_detail, "Detail");
CONFIG_TEXT(cfg_tilt, "Tilt");
CONFIG_TEXT(cfg_messages, "Messages");
CONFIG_TEXT(cfg_screen_width, "ScreenWidth");
CONFIG_TEXT(cfg_screen_height, "ScreenHeight");
CONFIG_TEXT(cfg_screen_mode, "ScreenMode");
CONFIG_TEXT(cfg_screen_gamma, "ScreenGamma");
CONFIG_TEXT(cfg_screen_size, "ScreenSize");
CONFIG_TEXT(cfg_out, "Out");
CONFIG_TEXT(cfg_executions, "Executions");
CONFIG_TEXT(cfg_misc, "Misc");
CONFIG_TEXT(cfg_run_mode, "RunMode");
CONFIG_TEXT(cfg_crosshairs, "Crosshairs");
CONFIG_TEXT(cfg_weapon_choice, "WeaponChoice%ld");
CONFIG_TEXT(cfg_fx_device, "FXDevice");

/* Sound and input settings */
CONFIG_TEXT(cfg_sound_setup, "Sound Setup");
CONFIG_TEXT(cfg_music_device, "MusicDevice");
CONFIG_TEXT(cfg_fx_volume, "FXVolume");
CONFIG_TEXT(cfg_music_volume, "MusicVolume");
CONFIG_TEXT(cfg_sound_toggle, "SoundToggle");
CONFIG_TEXT(cfg_music_toggle, "MusicToggle");
CONFIG_TEXT(cfg_voice_toggle, "VoiceToggle");
CONFIG_TEXT(cfg_ambience_toggle, "AmbienceToggle");
CONFIG_TEXT(cfg_voices, "NumVoices");
CONFIG_TEXT(cfg_channels, "NumChannels");
CONFIG_TEXT(cfg_bits, "NumBits");
CONFIG_TEXT(cfg_mix_rate, "MixRate");
CONFIG_TEXT(cfg_midi_port, "MidiPort");
CONFIG_TEXT(cfg_blaster_address, "BlasterAddress");
CONFIG_TEXT(cfg_blaster_type, "BlasterType");
CONFIG_TEXT(cfg_blaster_interrupt, "BlasterInterrupt");
CONFIG_TEXT(cfg_blaster_dma8, "BlasterDma8");
CONFIG_TEXT(cfg_blaster_dma16, "BlasterDma16");
CONFIG_TEXT(cfg_blaster_emu, "BlasterEmu");
CONFIG_TEXT(cfg_reverse_stereo, "ReverseStereo");
CONFIG_TEXT(cfg_controller_type, "ControllerType");
CONFIG_TEXT(cfg_mouse_flip, "MouseFlip");
CONFIG_TEXT(cfg_mouse_aiming, "MouseAiming");
CONFIG_TEXT(cfg_game_mouse_aiming, "GameMouseAiming");

#undef CONFIG_TEXT
#endif
