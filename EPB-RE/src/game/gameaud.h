/* EPB music control shared by the file loader and shutdown. */
#ifndef EPB_GAMEAUDIO_H
#define EPB_GAMEAUDIO_H

#include "music.h"
extern int music_device;
extern unsigned char mute_network_music;
extern short numplayers;
#define NO_MUSIC_DEVICE (music_device == NumSoundCards)
#define SKIP_NETWORK_MUSIC (mute_network_music && numplayers > 1)

#endif
