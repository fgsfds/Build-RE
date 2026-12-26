/*
 * SAMPLE and SOUNDOWNER adapted from NBlood/Redneck-Rampage-RE DUKE3D.H.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * GNU General Public License version 2 or later. See GPL-2.0.TXT.
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/DUKE3D.H
 */
#ifndef DEER_SOUND_H
#define DEER_SOUND_H

#define SOUND_COUNT 500
#define SOUND_VOICES 4

struct sound_state {
    char *pointer;
    volatile unsigned char lock;
    int length, count;
};

struct sound_owner {
    short index;
    int voice;
};

typedef char sound_state_stride_check[sizeof(struct sound_state) == 13 ? 1 : -1];
typedef char sound_owner_stride_check[sizeof(struct sound_owner) == 6 ? 1 : -1];

extern struct sound_state sounds[SOUND_COUNT];
extern struct sound_owner owners[SOUND_COUNT][SOUND_VOICES];
extern unsigned char sound_flags[SOUND_COUNT];

extern short pitch_start[SOUND_COUNT], pitch_end[SOUND_COUNT], sound_distance[SOUND_COUNT];
extern int sound_sizes[SOUND_COUNT];
extern unsigned char sound_priority[SOUND_COUNT];
extern char sound_names[SOUND_COUNT][14];

#endif
