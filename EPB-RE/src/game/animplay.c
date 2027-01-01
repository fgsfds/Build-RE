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
//-------------------------------------------------------------------------

/* EPB's animation driver and frame cues, adapted from MENUES.C.
 * The sound names follow the donor. Only the original EPB cue IDs
 * determine which sound is requested. */
#include "animlib.h"

#define MAXTILES 6144
#define ANIM_TILE(type) (MAXTILES - 3 - (type))

extern long lastanimhack;
extern long volume_number;
extern unsigned char walock[], tempbuf[];
extern short tilesizx[], tilesizy[];
extern long waloff[];
extern volatile long totalclock;
extern long ototalclock, xdim, ydim;
extern void KB_FlushKeyboardQueue(void);
extern long KB_KeyWaiting(void);
extern void sound(short);
extern void FX_StopAllSounds(void);
extern long kopen4load(char *, char);
extern long kfilelength(long);
extern void allocache(struct anim_state **, unsigned long, unsigned char *);
extern long kread(long, void *, long);
extern void kclose(long);
extern void VBE_setPalette(long, long, unsigned char *);
extern void getpackets(void);
/* Watcom passes full 32-bit angle, tile and flags values. */
extern void draw_animation(long, long, long, int, int, int, int, int, long, long, long, long);
#pragma aux draw_animation "rotatesprite_";
extern void nextpage(void);

#define WIND_AMBIENCE 91
#define ENDSEQVOL2SND1 295
#define ENDSEQVOL2SND2 296
#define THUD 158
#define ENDSEQVOL2SND3 297
#define ENDSEQVOL2SND4 298
#define ENDSEQVOL2SND5 299
#define ENDSEQVOL2SND6 300
#define ENDSEQVOL2SND7 301
#define WIND_REPEAT 308
#define DUKE_GRUNT 38
#define SQUISHED 69
#define ENDSEQVOL3SND3 30
#define ENDSEQVOL3SND2 29
#define PIPEBOMB_EXPLODE 14
#define FLY_BY 244
#define INTRO4_B 392
#define SHORT_CIRCUIT 21
#define INTRO4_5 367
#define INTRO4_1 363
#define INTRO4_2 364
#define INTRO4_3 365
#define INTRO4_4 366
#define INTRO4_6 368
#define DUKE_UNDERWATER 48
#define VOL4ENDSND1 384
#define VOL4ENDSND2 385
#define BOSS4_DEADSPEECH 370
#define BIGBANG 393

void endanimsounds(long frame)
{
    switch (volume_number) {
    case 0:
        break;
    case 1:
        switch (frame) {
        case 1:
            sound(WIND_AMBIENCE);
            break;
        case 26:
            sound(ENDSEQVOL2SND1);
            break;
        case 36:
            sound(ENDSEQVOL2SND2);
            break;
        case 54:
            sound(THUD);
            break;
        case 62:
            sound(ENDSEQVOL2SND3);
            break;
        case 75:
            sound(ENDSEQVOL2SND4);
            break;
        case 81:
            sound(ENDSEQVOL2SND5);
            break;
        case 115:
            sound(ENDSEQVOL2SND6);
            break;
        case 124:
            sound(ENDSEQVOL2SND7);
            break;
        }
        break;
    case 2:
        switch (frame) {
        case 1:
            sound(WIND_REPEAT);
            break;
        case 98:
            sound(DUKE_GRUNT);
            break;
        case 102:
            sound(THUD);
            sound(SQUISHED);
            break;
        case 124:
            sound(ENDSEQVOL3SND3);
            break;
        case 134:
            sound(ENDSEQVOL3SND2);
            break;
        case 158:
            sound(PIPEBOMB_EXPLODE);
            break;
        }
        break;
    }
}

void logoanimsounds(long frame)
{
    switch (frame) {
    case 1:
        sound(FLY_BY);
        break;
    case 19:
        sound(PIPEBOMB_EXPLODE);
        break;
    }
}

void intro4animsounds(long frame)
{
    switch (frame) {
    case 1:
        sound(INTRO4_B);
        break;
    case 12:
    case 34:
        sound(SHORT_CIRCUIT);
        break;
    case 18:
        sound(INTRO4_5);
        break;
    }
}

void first4animsounds(long frame)
{
    switch (frame) {
    case 1:
        sound(INTRO4_1);
        break;
    case 12:
        sound(INTRO4_2);
        break;
    case 7:
        sound(INTRO4_3);
        break;
    case 26:
        sound(INTRO4_4);
        break;
    }
}

void intro42animsounds(long frame)
{
    switch (frame) {
    case 10:
        sound(INTRO4_6);
        break;
    }
}

void endanimvol41(long frame)
{
    switch (frame) {
    case 3:
        sound(DUKE_UNDERWATER);
        break;
    case 35:
        sound(VOL4ENDSND1);
        break;
    }
}

void endanimvol42(long frame)
{
    switch (frame) {
    case 11:
        sound(DUKE_UNDERWATER);
        break;
    case 20:
        sound(VOL4ENDSND1);
        break;
    case 39:
        sound(VOL4ENDSND2);
        break;
    case 50:
        FX_StopAllSounds();
        break;
    }
}

void endanimvol43(long frame)
{
    switch (frame) {
    case 1:
        sound(BOSS4_DEADSPEECH);
        break;
    case 40:
        sound(VOL4ENDSND1);
        sound(DUKE_UNDERWATER);
        break;
    case 50:
        sound(BIGBANG);
        break;
    }
}

void playanm(char *filename, char type)
{
    char *animbuf;
    unsigned char *palptr;
    long i, j, k, length = 0, numframes = 0;
    long handle = -1;

    if (type != 7 && type != 9 && type != 10 && type != 11)
        KB_FlushKeyboardQueue();

    if (KB_KeyWaiting()) {
        FX_StopAllSounds();
        goto finish;
    }

    handle = kopen4load(filename, 0);
    if (handle == -1)
        return;
    length = kfilelength(handle);

    walock[ANIM_TILE(type)] = 219 + type;

    /* A repeat of the same type reuses its cache allocation. */
    if (!anim || lastanimhack != ANIM_TILE(type))
        allocache(&anim, length + sizeof(*anim), &walock[ANIM_TILE(type)]);

    animbuf = (char *)((unsigned long)anim + sizeof(*anim));

    lastanimhack = ANIM_TILE(type);

    tilesizx[ANIM_TILE(type)] = 200;
    tilesizy[ANIM_TILE(type)] = 320;

    kread(handle, animbuf, length);
    kclose(handle);

    anim_load(animbuf);
    numframes = anim_num_frames();

    /* Convert RGB triplets to BGR0 with six bits per channel. */
    palptr = anim_get_palette();
    for (i = 0; i < 256; i++) {
        j = (i << 2);
        k = j - i;
        tempbuf[j + 0] = (palptr[k + 2] >> 2);
        tempbuf[j + 1] = (palptr[k + 1] >> 2);
        tempbuf[j + 2] = (palptr[k + 0] >> 2);
        tempbuf[j + 3] = 0;
    }

    VBE_setPalette(0L, 256L, tempbuf);

    ototalclock = totalclock + 10ul;

    for (i = 1; i < numframes; i++) {
        while (totalclock < ototalclock) {
            if (KB_KeyWaiting())
                goto finish;
            getpackets();
        }

        if (type == 10)
            ototalclock += 14ul;
        else if (type == 9)
            ototalclock += 10ul;
        else if (type == 7)
            ototalclock += 18ul;
        else if (type == 6)
            ototalclock += 14ul;
        else if (type == 5)
            ototalclock += 9ul;
        else if (volume_number == 3)
            ototalclock += 10ul;
        else if (volume_number == 2)
            ototalclock += 10ul;
        else if (volume_number == 1)
            ototalclock += 18ul;
        else
            ototalclock += 10ul;

        waloff[ANIM_TILE(type)] = (unsigned long)anim_draw_frame(i);
        draw_animation(0 << 16, 0 << 16, 65536L, 512, ANIM_TILE(type), 0, 0, 2 + 4 + 8 + 16 + 64, 0,
                       0, xdim - 1, ydim - 1);
        nextpage();

        if (type == 8)
            endanimvol41(i);
        else if (type == 10)
            endanimvol42(i);
        else if (type == 11)
            endanimvol43(i);
        else if (type == 9)
            intro42animsounds(i);
        else if (type == 7)
            intro4animsounds(i);
        else if (type == 6)
            first4animsounds(i);
        else if (type == 5)
            logoanimsounds(i);
        else if (type < 4)
            endanimsounds(i);
    }

/* The pre-open key check also takes this cleanup path. */
finish:
    anim_free();
    walock[ANIM_TILE(type)] = 1;
}
