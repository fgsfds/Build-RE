/* CONFIG globals at object 3 offset 0xc0050, in the order used by Deer.
 * The seven dwords passed to FX_SetupSoundBlaster follow fx_man.h. */
#ifndef DEER_SETUP_H
#define DEER_SETUP_H

struct blaster_config {
    unsigned long address, type, irq, dma8, dma16, midi, emu;
};

struct setup_state {
    int script_handle;
    int music, sound, voice, ambience;
    int screen_height, mix_rate, mouse_aiming, screen_mode, midi_port;
    int controller_type, reverse_stereo, screen_width;
    struct blaster_config blaster;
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
