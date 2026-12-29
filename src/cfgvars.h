/* CONFIG globals at object 3 offset 0xc0050, in the order used by Deer.
 * FX_SetupSoundBlaster takes its seven 32-bit settings by value. */
#ifndef DEER_SETUP_H
#define DEER_SETUP_H

/* Apogee Sound System 1.1, the same revision used in AUDIO.MAK. */
#define LIBVER_ASSREV 19960116L
#include "FX_MAN.H"

struct setup_state {
    int script_handle;
    int music, sound, voice, ambience;
    int screen_height, mix_rate, mouse_aiming, screen_mode, midi_port;
    int controller_type, reverse_stereo, screen_width;
    fx_blaster_config blaster;
    int effects_volume, music_volume, voices, channels, bits;
    int music_device, fx_device;
};

extern struct setup_state setup;

#define SETUP_OFFSET(field) ((unsigned)&(((struct setup_state *)0)->field))
typedef char setup_blaster_check[SETUP_OFFSET(blaster) == 0x34 ? 1 : -1];
typedef char setup_volume_check[SETUP_OFFSET(effects_volume) == 0x50 ? 1 : -1];
typedef char setup_end_check[sizeof(struct setup_state) == 0x6c ? 1 : -1];
#undef SETUP_OFFSET

#endif
