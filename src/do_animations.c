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
#include "INTERPOL.H"
#include "MOTION.H"

#define TICSPERFRAME 4
#define MOVEFIFOSIZ 256
#define min(a,b) ((a)<(b)?(a):(b))
#define max(a,b) ((a)>(b)?(a):(b))

extern long myz, myzvel, myzbak[MOVEFIFOSIZ];
extern int fakemovefifoplc;
extern short headspritesect[1025], nextspritesect[4096];
short callsound(short,short);
#pragma aux callsound modify exact [eax]

void do_animations(void)
{
    long i, j, a, p, v, dasect;

    for (i = animatecnt - 1; i >= 0; i--) {
        a = *animateptr[i];
        v = animatevel[i] * TICSPERFRAME;
        dasect = animatesect[i];

        if (a == animategoal[i]) {
            stop_interpolation(animateptr[i]);

            animatecnt--;
            animateptr[i] = animateptr[animatecnt];
            animategoal[i] = animategoal[animatecnt];
            animatevel[i] = animatevel[animatecnt];
            animatesect[i] = animatesect[animatecnt];
            if (sectors[animatesect[i]].lotag == 18 || sectors[animatesect[i]].lotag == 19)
                if (animateptr[i] == &sectors[animatesect[i]].ceilingz)
                    continue;

            if ((sectors[dasect].lotag & 0xff) != 22)
                callsound(dasect, -1);

            continue;
        }

        if (v > 0) {
            a = min(a + v, animategoal[i]);
        } else {
            a = max(a + v, animategoal[i]);
        }

        if (animateptr[i] == &sectors[animatesect[i]].floorz) {
            for (p = connecthead; p >= 0; p = connectpoint2[p])
                if (players[p].cursectnum == dasect)
                    if ((sectors[dasect].floorz - players[p].posz) < (64 << 8))
                        if (sprites[players[p].i].owner >= 0) {
                            players[p].posz += v;
                            players[p].poszv = 0;
                            if (p == myconnectindex) {
                                myz += v;
                                myzvel = 0;
                                myzbak[((fakemovefifoplc - 1) & (MOVEFIFOSIZ - 1))] =
                                    players[p].posz;
                            }
                        }

            for (j = headspritesect[dasect]; j >= 0; j = nextspritesect[j])
                if (sprites[j].statnum != 3) {
                    hittype[j].bposz = sprites[j].z;
                    sprites[j].z += v;
                    hittype[j].floorz = sectors[dasect].floorz + v;
                }
        }

        *animateptr[i] = a;
    }
}
