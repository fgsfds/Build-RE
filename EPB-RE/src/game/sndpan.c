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

/* EPB positional updates and mixer completion, adapted from Duke's
 * SOUNDS.C. The mixer owns at most four active voices per sample.
 * Negative callback values identify the ten playable RTS slots. */
#include "sndfx.h"

extern short camerasprite;

extern long numenvsnds;
extern unsigned char lumplockbyte[11];

void stopenvsound(short num, short i)
{
    short j, k;

    if (sample_state[num].count > 0) {
        k = sample_state[num].count;
        for (j = 0; j < k; j++)
            if (sample_voices[num][j].owner == i) {
                FX_StopSound(sample_voices[num][j].handle);
                break;
            }
    }
}

void pan3dsound(void)
{
    long sndist, sx, sy, sz, cx, cy, cz;
    short sndang, ca, j, k, i, cs;

    numenvsnds = 0;
    if (camerasprite == -1) {
        cx = ps[screenpeek].oposx;
        cy = ps[screenpeek].oposy;
        cz = ps[screenpeek].oposz;
        cs = ps[screenpeek].cursectnum;
        ca = ps[screenpeek].ang + ps[screenpeek].look_ang;
    } else {
        cx = sprite[camerasprite].x;
        cy = sprite[camerasprite].y;
        cz = sprite[camerasprite].z;
        cs = sprite[camerasprite].sectnum;
        ca = sprite[camerasprite].ang;
    }

    for (j = 0; j < NUM_SOUNDS; j++)
        for (k = 0; k < sample_state[j].count; k++) {
            i = sample_voices[j][k].owner;
            sx = sprite[i].x;
            sy = sprite[i].y;
            sz = sprite[i].z;
            if (sprite[i].picnum == APLAYER && sprite[i].yvel == screenpeek) {
                sndang = 0;
                sndist = 0;
            } else {
                sndang = 2048 + ca - getangle(DELTA(cx, sx), DELTA(cy, sy));
                sndang &= 2047;
                sndist = FindDistance3D(DELTA(cx, sx), DELTA(cy, sy), DELTA(cz, sz) >> 4);
                if (i >= 0 && (soundm[j] & 16) == 0 && sprite[i].picnum == MUSICANDSFX &&
                    sprite[i].lotag < 999 && (sector[sprite[i].sectnum].lotag & 0xff) < 9)
                    sndist = divscale14(sndist, (sprite[i].hitag + 1));
            }

            sndist += (unsigned long)soundvo[j];
            if (sndist < 0)
                sndist = 0;
            if (sndist && sprite[i].picnum != MUSICANDSFX &&
                !cansee(cx, cy, DELTA(cz, 24 << 8), cs, sx, sy, DELTA(sz, 24 << 8),
                        sprite[i].sectnum))
                sndist += (unsigned long)(sndist >> 5);
            if (sprite[i].picnum == MUSICANDSFX && sprite[i].lotag < 999)
                numenvsnds++;
            switch (j) {
            case PIPEBOMB_EXPLODE:
            case LASERTRIP_EXPLODE:
            case RPG_EXPLODE:
                if (sndist > (6144))
                    sndist = (6144);
                break;
            default:
                if (sndist > 31444 && sprite[i].picnum != MUSICANDSFX) {
                    stop_last_voice(j);
                    continue;
                }
            }

            if (sample_state[j].data == 0 && loadsound(j) == 0)
                continue;
            if (soundm[j] & 16)
                sndist = 0;
            if (sndist < ((255 - LOUDESTVOLUME) << 6))
                sndist = ((255 - LOUDESTVOLUME) << 6);
            FX_Pan3D(sample_voices[j][k].handle, sndang >> 6, sndist >> 6);
        }
}

void release_sound(int num)
{
    short tempi, tempj, tempk;

    if (num < 0) {
        if (lumplockbyte[-num] >= 200)
            lumplockbyte[-num]--;
        return;
    }

    tempk = sample_state[num].count;
    if (tempk > 0) {
        /* A completed ambient source clears its latch. The last voice
         * fills the vacated slot before the count is reduced. */
        if ((soundm[num] & 16) == 0)
            for (tempj = 0; tempj < tempk; tempj++) {
                tempi = sample_voices[num][tempj].owner;
                if (sprite[tempi].picnum == MUSICANDSFX &&
                    sector[sprite[tempi].sectnum].lotag < 3 && sprite[tempi].lotag < 999) {
                    hittype[tempi].temp_data[0] = 0;
                    if ((tempj + 1) < tempk) {
                        sample_voices[num][tempj].handle = sample_voices[num][tempk - 1].handle;
                        sample_voices[num][tempj].owner = sample_voices[num][tempk - 1].owner;
                    }
                    break;
                }
            }
        sample_state[num].count--;
        sample_voices[num][tempk - 1].owner = -1;
    }
    LOCK(num)--;
}

void clearsoundlocks(void)
{
    long i;

    for (i = 0; i < NUM_SOUNDS; i++)
        if (LOCK(i) >= 200)
            LOCK(i) = 199;
    for (i = 0; i < 11; i++)
        if (lumplockbyte[i] >= 200)
            lumplockbyte[i] = 199;
}
