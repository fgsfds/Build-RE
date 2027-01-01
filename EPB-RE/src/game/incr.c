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

#include "player.h"
#include "world.h"

#define DUKE_JETPACK_IDLE 50
#define DUKE_JETPACK_ON 49
#define KNEE 2521

extern void FTA(short, struct Player *), checkavailinven(struct Player *), setpal(struct Player *);
extern void shoot(short, short), stop_last_voice(short);
extern char checkhitswitch(short, long, char);

#ifdef GAME_UPDATE
/* The update's empty setpal is inlined here. Its player argument
 * still goes to EAX, with no instructions inside the helper. */
#pragma aux setpal = parm[eax] modify exact[];
#endif

char doincrements(struct Player *p)
{
    long snum;

    snum = sprite[p->i].yvel;

    p->player_par += 1UL;

    if (p->invdisptime > 0)
        p->invdisptime--;

    if (p->tipincs > 0)
        p->tipincs--;

    if (p->last_pissed_time > 0) {
        p->last_pissed_time--;

        if (p->last_pissed_time == (26 * 218)) {
            p->holster_weapon = 0;
            p->weapon_pos = 10;
        }
    }

    if (p->steroids_amount > 0 && p->steroids_amount < 400) {
        p->steroids_amount--;
        if (p->steroids_amount == 0)
            checkavailinven(p);
    }
    if (p->heat_on && p->heat_amount > 0) {
        p->heat_amount--;
        if (p->heat_amount == 0) {
            p->heat_on = 0;
            checkavailinven(p);
            setpal(p);
        }
    }

    if (p->holoduke_on >= 0) {
        p->holoduke_amount--;
        if (p->holoduke_amount <= 0) {
            p->holoduke_on = -1;
            checkavailinven(p);
        }
    }

    if (p->jetpack_on && p->jetpack_amount > 0) {
        p->jetpack_amount--;
        if (p->jetpack_amount <= 0) {
            p->jetpack_on = 0;
            checkavailinven(p);
            stop_last_voice(DUKE_JETPACK_IDLE);
            stop_last_voice(DUKE_JETPACK_ON);
        }
    }

    if (p->quick_kick > 0 && sprite[p->i].pal != 1) {
        p->quick_kick--;
        if (p->quick_kick == 8)
            shoot(p->i, KNEE);
    }

    if (p->access_incs && sprite[p->i].pal != 1) {
        p->access_incs++;
        if (sprite[p->i].extra <= 0)
            p->access_incs = 12;
        if (p->access_incs == 12) {
            if (p->access_spritenum >= 0) {
                checkhitswitch(snum, p->access_spritenum, 1);
                switch (sprite[p->access_spritenum].pal) {
                case 0:
                    p->got_access &= (0xffff - 0x1);
                    break;
                case 21:
                    p->got_access &= (0xffff - 0x2);
                    break;
                case 23:
                    p->got_access &= (0xffff - 0x4);
                    break;
                }
                p->access_spritenum = -1;
            } else {
                checkhitswitch(snum, p->access_wallnum, 0);
                switch (wall[p->access_wallnum].pal) {
                case 0:
                    p->got_access &= (0xffff - 0x1);
                    break;
                case 21:
                    p->got_access &= (0xffff - 0x2);
                    break;
                case 23:
                    p->got_access &= (0xffff - 0x4);
                    break;
                }
            }
        }

        if (p->access_incs > 20) {
            p->access_incs = 0;
            p->weapon_pos = 10;
            p->kickback_pic = 0;
        }
    }

    if (p->scuba_on == 0 && sector[p->cursectnum].lotag == 2) {
        if (p->scuba_amount > 0) {
            p->scuba_on = 1;
            p->inven_icon = 6;
            FTA(76, p);
        } else {
            if (p->airleft > 0)
                p->airleft--;
            else {
                p->extra_extra8 += 32;
            }
        }
    } else if (p->scuba_amount > 0 && p->scuba_on) {
        p->scuba_amount--;
        if (p->scuba_amount == 0) {
            p->scuba_on = 0;
            checkavailinven(p);
        }
    }

    return 0;
}

#define SPLAT_B 637
extern short weapon_sprites[17];
extern int krand(void);
extern short spawn(short, short);

void checkweapons(struct Player *p)
{
    short cw = p->curr_weapon;

    if (cw < 1 || cw >= 17)
        return;
    if (cw) {
        if (krand() & 1)
            spawn(p->i, weapon_sprites[cw]);
        else
            switch (cw) {
            case 1:
#ifndef GAME_UPDATE
            case 2:
#else
            case 7:
#endif
            case 3:
            case 4:
            case 5:
                spawn(p->i, SPLAT_B);
                break;
            }
    }
}
