/* Reconstructed EPB setup defaults. The aim reset always targets player zero. */
#include "player.h"

extern long SoundToggle, music_enabled, VoiceToggle, AmbienceToggle, fx_volume, music_volume;
extern long reverse_stereo, screen_size, lockout, screen_tilting, shadows, m_marker, m_ffire,
    detail, crosshair;
extern char setup_password[];

void CONFIG_SetDefaults(void)
{
    long enabled;
    SoundToggle = 1;
    music_enabled = 1;
    VoiceToggle = 1;
    AmbienceToggle = 1;
    fx_volume = 192;
    music_volume = 128;
    reverse_stereo = 0;
    ps[0].aim_mode = 0;
    screen_size = 8;

    /* Both multiplayer defaults use the same switch as the display options. */
    enabled = 1;
    screen_tilting = enabled;
    shadows = enabled;
    detail = 1;
    lockout = 0;
    setup_password[0] = '\0';
    crosshair = 0;
    m_marker = enabled;
    m_ffire = enabled;
}
