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

/* Only the bosses request sounds. The original tile cases for
 * other enemies still shape the switch, but their cues are silent. */
#include "world.h"

extern void sound(short);

#define LIZTROOPONTOILET 1741
#define LIZTROOPJUSTSIT 1742
#define LIZTROOPSHOOT 1715
#define LIZTROOPJETPACK 1725
#define LIZTROOPDUCKING 1744
#define LIZTROOPRUNNING 1681
#define LIZTROOP 1680
#define LIZMAN 2120
#define LIZMANSPITTING 2150
#define LIZMANFEEDING 2160
#define LIZMANJUMP 2165
#define PIGCOP 2000
#define PIGCOPDIVE 2045
#define RECON 1960
#define DRONE 1880
#define COMMANDER 1920
#define COMMANDERSTAYPUT 1921
#define ORGANTIC 2420
#define OCTABRAIN 1820
#define OCTABRAINSTAYPUT 1821
#define BOSS1 2630
#define BOSS2 2710
#define BOSS3 2760
#define BOSS4 4740
#define BOSS4STAYPUT 4741
#define GREENSLIME 2370
#define BOS1_RECOG 97
#define BOS2_RECOG 102
#define WHIPYOURASS 294
#define BOS3_RECOG 151
#define RIPHEADNECK 284
#define BOS4_RECOG 342
#define BOSS4_FIRSTSEE 371

void check_fta_sounds(short i)
{
    if (sprite[i].extra > 0)
        switch (sprite[i].picnum) {
        case LIZTROOPONTOILET:
        case LIZTROOPJUSTSIT:
        case LIZTROOPSHOOT:
        case LIZTROOPJETPACK:
        case LIZTROOPDUCKING:
        case LIZTROOPRUNNING:
        case LIZTROOP:
            break;
        case LIZMAN:
        case LIZMANSPITTING:
        case LIZMANFEEDING:
        case LIZMANJUMP:
            break;
        case PIGCOP:
        case PIGCOPDIVE:
            break;
        case RECON:
            break;
        case DRONE:
            break;
        case COMMANDER:
        case COMMANDERSTAYPUT:
            break;
        case ORGANTIC:
            break;
        case OCTABRAIN:
        case OCTABRAINSTAYPUT:
            break;
        case BOSS1:
            sound(BOS1_RECOG);
            break;
        case BOSS2:
            if (sprite[i].pal == 1)
                sound(BOS2_RECOG);
            else
                sound(WHIPYOURASS);
            break;
        case BOSS3:
            if (sprite[i].pal == 1)
                sound(BOS3_RECOG);
            else
                sound(RIPHEADNECK);
            break;
        case BOSS4:
        case BOSS4STAYPUT:
            if (sprite[i].pal == 1)
                sound(BOS4_RECOG);
            sound(BOSS4_FIRSTSEE);
            break;
        case GREENSLIME:
            break;
        }
}
