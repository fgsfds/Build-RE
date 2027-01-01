//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/

/* EPB sample loading and playback, adapted from Duke's SOUNDS.C.
 * Callers supply a valid sprite for positional playback. Looped samples
 * have a 16-bit start offset at byte 20 and a length that fits the
 * 32-bit cache together with that offset. */
#include "sndfx.h"
#include "actabs.h"

#define MODE_MENU 1

extern unsigned char soundpr[];
extern short soundps[], soundpe[];

#pragma pack(push, 1)
struct LoopHeader {
    unsigned char before_start[20];
    unsigned short start;
};
#pragma pack(pop)
#define LOOP_START(n) (((const struct LoopHeader *)sample_state[n].data)->start)

extern long FXDevice, SoundToggle, VoiceToggle, lockout, multimode, coop, soundsiz[];
extern short myconnectindex;
extern unsigned char loadfromgrouponly;
extern char sounds[][14], fta_quotes[][64], missing_sound[];
extern int rand(void), sprintf(char *, const char *, ...);
extern void FTA(short, struct Player *);
extern long kopen4load(char *, char), kread(long, void *, long), kfilelength(long);
extern void kclose(long), allocache(long *, long, unsigned char *);
extern short badguy(spritetype *);

char loadsound(unsigned short num)
{
    long fp, l;

    if (num >= NUM_SOUNDS || SoundToggle == 0)
        return 0;
    if (FXDevice == NumSoundCards)
        return 0;

    fp = kopen4load(sounds[num], loadfromgrouponly);
    if (fp == -1) {
        sprintf(&fta_quotes[113][0], missing_sound, sounds[num], (long)num);
        FTA(113, &ps[myconnectindex]);
        return 0;
    }

    l = kfilelength(fp);
    soundsiz[num] = l;
    LOCK(num) = 200;
    allocache((long *)&sample_state[num].data, l, &sample_state[num].lock);
    kread(fp, sample_state[num].data, l);
    kclose(fp);
    return 1;
}

int play_xyz(short num, short i, long x, long y, long z)
{
    long sndist, cx, cy, cz, j, k;
    short pitche, pitchs, cs;
    int voice, sndang, ca, pitch;

    if (num >= NUM_SOUNDS || FXDevice == NumSoundCards || ((soundm[num] & 8) && lockout) ||
        SoundToggle == 0 || sample_state[num].count > 3 || FX_VoiceAvailable(soundpr[num]) == 0 ||
        (ps[myconnectindex].timebeforeexit > 0 && ps[myconnectindex].timebeforeexit <= 26 * 3) ||
        ps[myconnectindex].gm & MODE_MENU)
        return -1;

    if (soundm[num] & 128) {
        sound(num);
        return 0;
    }

    if (soundm[num] & 4) {
        if (VoiceToggle == 0 || (multimode > 1 && sprite[i].picnum == APLAYER &&
                                 sprite[i].yvel != screenpeek && coop != 1))
            return -1;
        for (j = 0; j < NUM_SOUNDS; j++)
            for (k = 0; k < sample_state[j].count; k++)
                if ((sample_state[j].count > 0) && (soundm[j] & 4))
                    return -1;
    }

    cx = ps[screenpeek].oposx;
    cy = ps[screenpeek].oposy;
    cz = ps[screenpeek].oposz;
    cs = ps[screenpeek].cursectnum;
    ca = ps[screenpeek].ang + ps[screenpeek].look_ang;
    sndist = FindDistance3D(DELTA(cx, x), DELTA(cy, y), DELTA(cz, z) >> 4);
    if (i >= 0 && (soundm[num] & 16) == 0 && sprite[i].picnum == MUSICANDSFX &&
        sprite[i].lotag < 999 && (sector[sprite[i].sectnum].lotag & 0xff) < 9)
        sndist = divscale14(sndist, (sprite[i].hitag + 1));

    pitchs = soundps[num];
    pitche = soundpe[num];
    /* From here on, the pitch span also replaces the listener x
     * coordinate in the visibility test and angle calculation. */
    cx = klabs(pitche - pitchs);
    if (cx) {
        if (pitchs < pitche)
            pitch = pitchs + (rand() % cx);
        else
            pitch = pitche + (rand() % cx);
    } else
        pitch = pitchs;

    sndist += (unsigned long)soundvo[num];
    if (sndist < 0)
        sndist = 0;
    if (sndist && sprite[i].picnum != MUSICANDSFX &&
        !cansee(cx, cy, DELTA(cz, 24 << 8), cs, sprite[i].x, sprite[i].y,
                DELTA(sprite[i].z, 24 << 8), sprite[i].sectnum))
        sndist += (unsigned long)(sndist >> 5);
    switch (num) {
    case PIPEBOMB_EXPLODE:
    case LASERTRIP_EXPLODE:
    case RPG_EXPLODE:
        if (sndist > (6144))
            sndist = 6144;
        if (sector[ps[screenpeek].cursectnum].lotag == 2)
            pitch -= 1024;
        break;
    default:
        if (sector[ps[screenpeek].cursectnum].lotag == 2 && (soundm[num] & 4) == 0)
            pitch = -768;
        if (sndist > 31444 && sprite[i].picnum != MUSICANDSFX)
            return -1;
        break;
    }

    if (sample_state[num].count > 0 && sprite[i].picnum != MUSICANDSFX) {
        if (sample_voices[num][0].owner == i)
            stop_last_voice(num);
        else if (sample_state[num].count > 1)
            stop_last_voice(num);
        else if (badguy(&sprite[i]) && sprite[i].extra <= 0)
            stop_last_voice(num);
    }
    if (sprite[i].picnum == APLAYER && sprite[i].yvel == screenpeek) {
        sndang = 0;
        sndist = 0;
    } else {
        sndang = 2048 + ca - getangle(DELTA(cx, x), DELTA(cy, y));
        sndang &= 2047;
    }

    if (sample_state[num].data == 0) {
        if (loadsound(num) == 0)
            return 0;
    } else {
        if (LOCK(num) < 200)
            LOCK(num) = 200;
        else
            LOCK(num)++;
    }
    if (soundm[num] & 16)
        sndist = 0;
    if (sndist < ((255 - LOUDESTVOLUME) << 6))
        sndist = ((255 - LOUDESTVOLUME) << 6);

    if (soundm[num] & 1) {
        unsigned short start;
        if (sample_state[num].count > 0)
            return -1;
        start = LOOP_START(num);
        if (*sample_state[num].data == 'C')
            voice = FX_PlayLoopedVOC((char *)sample_state[num].data, start, start + soundsiz[num],
                                     pitch, sndist >> 6, sndist >> 6, 0, soundpr[num], num);
        else
            voice = FX_PlayLoopedWAV((char *)sample_state[num].data, start, start + soundsiz[num],
                                     pitch, sndist >> 6, sndist >> 6, 0, soundpr[num], num);
    } else {
        if (*sample_state[num].data == 'C')
            voice = FX_PlayVOC3D((char *)sample_state[num].data, pitch, sndang >> 6, sndist >> 6,
                                 soundpr[num], num);
        else
            voice = FX_PlayWAV3D((char *)sample_state[num].data, pitch, sndang >> 6, sndist >> 6,
                                 soundpr[num], num);
    }

    if (voice > FX_Ok) {
        sample_voices[num][sample_state[num].count].owner = i;
        sample_voices[num][sample_state[num].count].handle = voice;
        sample_state[num].count++;
    } else
        LOCK(num)--;
    return (voice);
}

void sound(short num)
{
    short pitch, pitche, pitchs, cx;
    int voice;
    long start;

    if (FXDevice == NumSoundCards)
        return;
    if (SoundToggle == 0)
        return;
    if (VoiceToggle == 0 && (soundm[num] & 4))
        return;
    if ((soundm[num] & 8) && lockout)
        return;
    if (FX_VoiceAvailable(soundpr[num]) == 0)
        return;

    pitchs = soundps[num];
    pitche = soundpe[num];
    cx = klabs(pitche - pitchs);
    if (cx) {
        if (pitchs < pitche)
            pitch = pitchs + (rand() % cx);
        else
            pitch = pitche + (rand() % cx);
    } else
        pitch = pitchs;

    if (sample_state[num].data == 0) {
        if (loadsound(num) == 0)
            return;
    } else {
        if (LOCK(num) < 200)
            LOCK(num) = 200;
        else
            LOCK(num)++;
    }

    if (soundm[num] & 1) {
        if (*sample_state[num].data == 'C') {
            start = (long)LOOP_START(num);
            voice = FX_PlayLoopedVOC((char *)sample_state[num].data, start, start + soundsiz[num],
                                     pitch, LOUDESTVOLUME, LOUDESTVOLUME, LOUDESTVOLUME,
                                     soundpr[num], num);
        } else {
            start = (long)LOOP_START(num);
            voice = FX_PlayLoopedWAV((char *)sample_state[num].data, start, start + soundsiz[num],
                                     pitch, LOUDESTVOLUME, LOUDESTVOLUME, LOUDESTVOLUME,
                                     soundpr[num], num);
        }
    } else {
        if (*sample_state[num].data == 'C')
            voice = FX_PlayVOC3D((char *)sample_state[num].data, pitch, 0, 255 - LOUDESTVOLUME,
                                 soundpr[num], num);
        else
            voice = FX_PlayWAV3D((char *)sample_state[num].data, pitch, 0, 255 - LOUDESTVOLUME,
                                 soundpr[num], num);
    }

    if (voice > FX_Ok)
        return;
    LOCK(num)--;
}
