/*
 * Adapted from NBlood/Redneck-Rampage-RE sector1.c / player1.c / menus3.c, sector and view helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/tree/main
 */
#include "ANIMATE.H"

int get_animation_goal(long *animptr)
{
    long i, j;

    j = -1;
    for (i = animatecnt - 1; i >= 0; i--)
        if (animptr == (long *)animateptr[i]) {
            j = i;
            break;
        }
    return (j);
}
