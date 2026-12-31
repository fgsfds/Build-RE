//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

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

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/
//-------------------------------------------------------------------------

/* EPB adaptation of GAME.C room, camera and mirror display. */
#include "roomview.h"
#include "actabs.h"
#include "actmul.h"
#include "roomdiv.h"

#define INTERPOLATE(a, b) SUM(a, mulscale16(DELTA(b, a), smoothratio))
#define MAXSECTORS 1024
#define MAXTILES 6144
#define MIRROR 560

#define max(a, b) ((a) > (b) ? (a) : (b))

extern unsigned char text_changed, overhead_on, show_help, screencapt, walock[], display_mirror,
    earthquaketime;
extern long screen_tilting, detail, visibility, lastvisinc, const_visibility, oyrepeat, yxaspect;
extern long windowx1, windowy1, windowx2, windowy2, waloff[], picanm[];
extern long myx, myy, myz, omyx, omyy, omyz;
extern short numplayers, camerasprite, pause_on, startumost[], startdmost[];
extern short mirrorcnt, mirrorwall[], mirrorsector[];
extern short myang, omyang, myhoriz, omyhoriz, myhorizoff, omyhorizoff, mycursectnum;

extern void dointerpolations(long), restoreinterpolations(void), animatecamsprite(void);
extern void setaspect(long, long), allocache(long *, long, unsigned char *),
    setviewtotile(short, long, long), setviewback(void);
extern void preparemirror(long, long, long, short, short, short, short, long *, long *, short *),
    completemirror(void);
extern void rotatesprite(long, long, long, long, short, signed char, unsigned char, int, long, long,
                         long, long);

void displayrooms(short snum, long smoothratio)
{
    long cposx, cposy, cposz, dst, j, fz, cz;
    short sect, cang, k, choriz;
    struct Player *p;
    long tposx, tposy, i;
    short tang;

    p = &ps[snum];

    if (text_changed > 0) {
        if (screen_size > 8)
            drawbackground();
        text_changed = 0;
    }

    if (overhead_on == 2 || show_help || p->cursectnum == -1)
        return;

    smoothratio = min(max(smoothratio, 0), 65536);

    visibility = p->visibility;

    if (pause_on || ps[snum].on_crane > -1)
        smoothratio = 65536;

    sect = p->cursectnum;
    if (sect < 0 || sect >= MAXSECTORS)
        return;

    dointerpolations(smoothratio);

    animatecamsprite();

    if (camerasprite >= 0) {
        spritetype *s;

        s = &sprite[camerasprite];

        if (s->yvel < 0)
            s->yvel = -100;
        else if (s->yvel > 199)
            s->yvel = 300;

        cang = hittype[camerasprite].tempang +
               mulscale16((long)(((s->ang + 1024 - hittype[camerasprite].tempang) & 2047) - 1024),
                          smoothratio);

        se40code(s->x, s->y, s->z, cang, s->yvel, smoothratio);

        drawrooms(s->x, s->y, DELTA(s->z, 4 << 8), cang, s->yvel, s->sectnum);
        animatesprites(s->x, s->y, cang, smoothratio);
        drawmasks();
    } else {
        i = divscale22(1, sprite[p->i].yrepeat + 28);
        if (i != oyrepeat) {
            oyrepeat = i;
            setaspect(oyrepeat, yxaspect);
        }

        if (screencapt) {
            walock[MAXTILES - 1] = 199;
            if (waloff[MAXTILES - 1] == 0)
                allocache((long *)&waloff[MAXTILES - 1], 100 * 160, &walock[MAXTILES - 1]);
            setviewtotile(MAXTILES - 1, 100L, 160L);
        } else if ((screen_tilting && p->rotscrnang) || detail == 0) {
            if (screen_tilting)
                tang = p->rotscrnang;
            else
                tang = 0;

            walock[MAXTILES - 2] = 255;
            if (waloff[MAXTILES - 2] == 0)
                allocache(&waloff[MAXTILES - 2], 320L * 320L, &walock[MAXTILES - 2]);
            if ((tang & 1023) == 0)
                setviewtotile(MAXTILES - 2, 200L >> (1 - detail), 320L >> (1 - detail));
            else
                setviewtotile(MAXTILES - 2, 320L >> (1 - detail), 320L >> (1 - detail));
            if ((tang & 1023) == 512) {
                j = ((320 - 60) >> (1 - detail));
                for (i = (60 >> (1 - detail)) - 1; i >= 0; i--) {
                    startumost[i] = 1;
                    startumost[i + j] = 1;
                    startdmost[i] = 0;
                    startdmost[i + j] = 0;
                }
            }

            i = (tang & 511);
            if (i > 256)
                i = 512 - i;
            i = sintable[i + 512] * 8 + sintable[i] * 5L;
            setaspect(i >> 1, yxaspect);
        }

        /* Only the local multiplayer view uses the prediction history. */
        if ((snum == myconnectindex) && (numplayers > 1)) {
            cposx = INTERPOLATE(omyx, myx);
            cposy = INTERPOLATE(omyy, myy);
            cposz = INTERPOLATE(omyz, myz);
            cang =
                omyang + mulscale16((long)(((myang + 1024 - omyang) & 2047) - 1024), smoothratio);
            choriz = omyhoriz + omyhorizoff +
                     mulscale16((long)(myhoriz + myhorizoff - omyhoriz - omyhorizoff), smoothratio);
            sect = mycursectnum;
        } else {
            cposx = INTERPOLATE(p->oposx, p->posx);
            cposy = INTERPOLATE(p->oposy, p->posy);
            cposz = INTERPOLATE(p->oposz, p->posz);
            cang = p->oang +
                   mulscale16((long)(((p->ang + 1024 - p->oang) & 2047) - 1024), smoothratio);
            choriz =
                (unsigned long)p->ohoriz + p->ohorizoff +
                mulscale16((long)((unsigned long)p->horiz + p->horizoff - p->ohoriz - p->ohorizoff),
                           smoothratio);
        }
        cang += p->look_ang;

        if (p->newowner >= 0) {
            cang = p->ang + p->look_ang;
            choriz = SUM(p->horiz, p->horizoff);
            cposx = p->posx;
            cposy = p->posy;
            cposz = p->posz;
            sect = sprite[p->newowner].sectnum;
            smoothratio = 65536L;
        } else if (p->over_shoulder_on == 0)
            cposz = SUM(cposz, INTERPOLATE(p->opyoff, p->pyoff));
        else
            view(p, &cposx, &cposy, &cposz, &sect, cang, choriz);

        cz = hittype[p->i].ceilingz;
        fz = hittype[p->i].floorz;

        if (earthquaketime > 0 && p->on_ground == 1) {
            cposz = SUM(cposz, 256 - ((earthquaketime & 1) << 9));
            cang += (2 - ((earthquaketime) & 2)) << 2;
        }

        if (sprite[p->i].pal == 1)
            cposz = DELTA(cposz, 18 << 8);

        if (p->newowner >= 0)
            choriz = 100 + sprite[p->newowner].shade;
        else if (p->spritebridge == 0) {
            if (cposz < (SUM(p->truecz, 4 << 8)))
                cposz = SUM(cz, 4 << 8);
            else if (cposz > (DELTA(p->truefz, 4 << 8)))
                cposz = DELTA(fz, 4 << 8);
        }

        if (sect >= 0) {
            getzsofslope(sect, cposx, cposy, &cz, &fz);
            if (cposz < SUM(cz, 4 << 8))
                cposz = SUM(cz, 4 << 8);
            if (cposz > DELTA(fz, 4 << 8))
                cposz = DELTA(fz, 4 << 8);
        }

        if (choriz > 299)
            choriz = 299;
        else if (choriz < -99)
            choriz = -99;

        se40code(cposx, cposy, cposz, cang, choriz, smoothratio);

        if ((gotpic[MIRROR >> 3] & (1 << (MIRROR & 7))) > 0) {
            /* Nearest mirror by Manhattan distance; a tie keeps the first. */
            dst = 0x7fffffff;
            i = 0;
            for (k = 0; k < mirrorcnt; k++) {
                j = klabs(DELTA(wall[mirrorwall[k]].x, cposx));
                j = SUM(j, klabs(DELTA(wall[mirrorwall[k]].y, cposy)));
                if (j < dst) {
                    dst = j;
                    i = k;
                }
            }

            if (wall[mirrorwall[i]].overpicnum == MIRROR) {
                preparemirror(cposx, cposy, cposz, cang, choriz, mirrorwall[i], mirrorsector[i],
                              &tposx, &tposy, &tang);

                j = visibility;
                visibility = (j >> 1) + (j >> 2);

                drawrooms(tposx, tposy, cposz, tang, choriz, mirrorsector[i] + MAXSECTORS);

                display_mirror = 1;
                animatesprites(tposx, tposy, tang, smoothratio);
                display_mirror = 0;

                drawmasks();
                completemirror();
                visibility = j;
            }
            gotpic[MIRROR >> 3] &= ~(1 << (MIRROR & 7));
        }

        drawrooms(cposx, cposy, cposz, cang, choriz, sect);
        animatesprites(cposx, cposy, cang, smoothratio);
        drawmasks();

        if (screencapt == 1) {
            setviewback();
            screencapt = 0;
        } else if ((screen_tilting && p->rotscrnang) || detail == 0) {
            if (screen_tilting)
                tang = p->rotscrnang;
            else
                tang = 0;
            setviewback();
            picanm[MAXTILES - 2] &= 0xff0000ff;
            i = (tang & 511);
            if (i > 256)
                i = 512 - i;
            i = sintable[i + 512] * 8 + sintable[i] * 5L;
            if ((1 - detail) == 0)
                i >>= 1;
            rotatesprite(160 << 16, 100 << 16, i, tang + 512, MAXTILES - 2, 0, 0, 4 + 2 + 64,
                         windowx1, windowy1, windowx2, windowy2);
            walock[MAXTILES - 2] = 199;
        }
    }

    restoreinterpolations();

    if (totalclock < lastvisinc) {
        if (klabs(DELTA(p->visibility, const_visibility)) > 8)
            p->visibility = SUM(p->visibility, DELTA(const_visibility, p->visibility) >> 2);
    } else
        p->visibility = const_visibility;
}
