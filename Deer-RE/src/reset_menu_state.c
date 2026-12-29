/*
 * Restored from the original Deer menu-state initialization instructions.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/menus1.c
 */
#include "MENU.H"

/* The original stores zero from four registers across the packed fields. */
int zero_dx(int);
#pragma aux zero_dx = parm nomemory [edx] value [edx] modify exact [edx];
int zero_cx(int);
#pragma aux zero_cx = parm nomemory [ecx] value [ecx] modify exact [ecx];
short zero_bx(short);
#pragma aux zero_bx = parm nomemory [bx] value [bx] modify exact [ebx];
int zero_di(int);
#pragma aux zero_di = parm nomemory [edi] value [edi] modify exact [edi];
/* Zero-byte register identities retain the original independent clear values. */

void reset_menu_state(void)
{
    int position = zero_dx(0);
    int dormant = zero_cx(0);
    short tile = zero_bx(0);
    int step = zero_di(0);

    menu_actor.state = position;
    menu_actor.x = position;
    menu_actor.offset = position;
    menu_actor.scale_delta = position;
    menu_actor.tile = tile;
    menu_actor.step_clock = step;
    menu_actor.dormant_clock = dormant;
    menu_actor.angle = zero_dx(0);
}
