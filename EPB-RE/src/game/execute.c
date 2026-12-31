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

/* GAMEDEF.C script execution, adapted to EPB. */
#include "actors.h"
#include "actabs.h"

#define MAXSECTORS 1024
#define TICSPERFRAME 4
#define EGG 675

extern short g_i, g_p;
extern long *g_t, *insptr, *actorscrptr[], g_x;
extern spritetype *g_sp;
extern unsigned char killit_flag;
extern long respawn_monsters, respawn_items;

extern short badguy(spritetype *);
extern int changespritestat(short, short);
extern char parse(void);
extern void move(void);

void execute(short i, short p, long x)
{
    char done;

    g_i = i;
    g_p = p;
    g_x = x;
    g_sp = &sprite[g_i];
    g_t = &hittype[g_i].temp_data[0];
    if (actorscrptr[g_sp->picnum] == 0)
        return;

    /* Skip the four header words only when an actor script exists. */
    insptr = actorscrptr[g_sp->picnum] + 4;
    killit_flag = 0;
    if (g_sp->sectnum < 0 || g_sp->sectnum >= MAXSECTORS) {
        if (badguy(g_sp))
            ps[g_p].actors_killed++;
        deletesprite(g_i);
        return;
    }

    /* Action words 1, 3 and 4 are the frame count, signed frame step
     * and delay. Preserve the strict test and the initial frame wrap. */
    if (g_t[4]) {
        g_sp->lotag += TICSPERFRAME;
        if (g_sp->lotag > ((long *)g_t[4])[4]) {
            ((unsigned long *)g_t)[2]++;
            g_sp->lotag = 0;
            ((unsigned long *)g_t)[3] += ((long *)g_t[4])[3];
        }
        if (klabs(g_t[3]) >= klabs(((unsigned long *)g_t[4])[1] * ((long *)g_t[4])[3]))
            g_t[3] = 0;
    }

    do
        done = parse();
    while (done == 0);

    /* Only 1 removes an actor. In particular a refused pickup can
     * end the script with 2 and still move and transition to sleep. */
    if (killit_flag == 1) {
        if (ps[g_p].actorsqu == g_i)
            ps[g_p].actorsqu = -1;
        deletesprite(g_i);
    } else {
        move();
        if (g_sp->statnum == 1) {
            if (badguy(g_sp)) {
                if (g_sp->xrepeat > 60)
                    return;
                if (respawn_monsters == 1 && g_sp->extra <= 0)
                    return;
            } else if (respawn_items == 1 && (g_sp->cstat & 32768))
                return;
            if (hittype[g_i].timetosleep > 1)
                hittype[g_i].timetosleep--;
            else if (hittype[g_i].timetosleep == 1)
                changespritestat(g_i, 2);
        } else if (g_sp->statnum == 6)
            switch (g_sp->picnum) {
            case RUBBERCAN:
            case EXPLODINGBARREL:
            case WOODENHORSE:
            case HORSEONSIDE:
            case CANWITHSOMETHING:
            case FIREBARREL:
            case NUKEBARREL:
            case NUKEBARRELDENTED:
            case NUKEBARRELLEAKED:
            case TRIPBOMB:
            case EGG:
                if (hittype[g_i].timetosleep > 1)
                    hittype[g_i].timetosleep--;
                else if (hittype[g_i].timetosleep == 1)
                    changespritestat(g_i, 2);
                break;
            }
    }
}
