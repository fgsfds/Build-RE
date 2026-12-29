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

/* EPB transporters, adapted from Duke 3D ACTORS.C. Status 9 links
 * each source to its destination through sprite.owner. Save both
 * list successors before changing any sector links. Signed world
 * coordinates wrap at 32 bits on Watcom's original DOS target.
 * Keep the beam spawn results in k as in ACTORS.C. EPB has no
 * teleporter sound calls here, but changing the assignments changes
 * the register allocation of the surrounding switch. */
#include "actors.h"
#include "actabs.h"

#define PHEIGHT (38 << 8)
#define CLIPMASK0 0x10001
#define DESTINATION(i) sprite[sprite[(i)].owner]

extern short screenpeek, connecthead, connectpoint2[], headspritesect[], nextspritesect[];
extern int changespritesect(short, short);
extern short checkcursectnums(short);
extern int FX_StopAllSounds(void);
extern void clearsoundlocks(void);
extern void setpal(struct Player *);

#pragma pack(push, 1)
struct Input {
    signed char avel, horz;
    short fvel, svel;
    unsigned long bits;
};
#pragma pack(pop)
typedef char input_size[sizeof(struct Input) == 10 ? 1 : -1];
extern struct Input sync[];

#define WATERBUBBLE 661
#define TOILETWATER 921
#define BULLETHOLE 952
#define TRANSPORTERBEAM 1261
#define WATERSPLASH2 1380
#define PLAYERONWATER 1420
#define SHARK 1550
#define TRANSPORTERSTAR 1630
#define OCTABRAIN 1820
#define COMMANDER 1920
#define BURNING 2270
#define FIRE 2271
#define BURNING2 2310
#define FIRE2 2311
#define GREENSLIME 2370
#define LASERLINE 2567

void movetransports(void)
{
    char warp;
    short i, j, k, l, p, sect, tag, next_gate, next_sprite;
    long speed_z, on_floor, bubble;

    i = headspritestat[9];

    while (i >= 0) {
        sect = sprite[i].sectnum;
        tag = sector[sect].lotag;

        next_gate = nextspritestat[i];

        if (sprite[i].owner == i) {
            i = next_gate;
            continue;
        }

        on_floor = hittype[i].temp_data[4];

        if (hittype[i].temp_data[0] > 0)
            hittype[i].temp_data[0]--;

        j = headspritesect[sect];
        while (j >= 0) {
            next_sprite = nextspritesect[j];

            switch (sprite[j].statnum) {
            case 10:
                if (sprite[j].owner == -1)
                    break;

                p = sprite[j].yvel;
                ps[p].on_warping_sector = 1;

                /* Grounded water entry can bypass an existing hold. */
                if (ps[p].transporter_hold == 0 && ps[p].jumping_counter == 0) {
                    if (ps[p].on_ground && tag == 0 && on_floor && ps[p].jetpack_on == 0) {
                        if (sprite[i].pal == 0) {
                            spawn(i, TRANSPORTERBEAM);
                        }

                        /* Credit the incoming player for everyone caught at the exit. */
                        for (k = connecthead; k >= 0; k = connectpoint2[k])
                            if (ps[k].cursectnum == DESTINATION(i).sectnum) {
                                ps[k].frag_ps = p;
                                sprite[ps[k].i].extra = 0;
                            }

                        /* Floor pads transfer a player without changing XYZ. */
                        ps[p].ang = DESTINATION(i).ang;

                        if (DESTINATION(i).owner != sprite[i].owner) {
                            hittype[i].temp_data[0] = 13;
                            hittype[sprite[i].owner].temp_data[0] = 13;
                            ps[p].transporter_hold = 13;
                        }

                        changespritesect(j, DESTINATION(i).sectnum);
                        ps[p].cursectnum = sprite[j].sectnum;

                        if (sprite[i].pal == 0) {
                            k = spawn(sprite[i].owner, TRANSPORTERBEAM);
                        }

                        break;
                    }
                } else if (!(tag == 1 && ps[p].on_ground == 1))
                    break;

                /* Suspended pads preserve XY and choose an exit height. */
                if (on_floor == 0 && klabs((long)(sprite[i].z - (unsigned long)ps[p].posz)) < 6144) {
                    if ((ps[p].jetpack_on == 0) || (ps[p].jetpack_on && (sync[p].bits & 1)) ||
                        (ps[p].jetpack_on && (sync[p].bits & 2))) {
                        if (ps[p].jetpack_on && ((sync[p].bits & 1) || ps[p].jetpack_on < 11))
                            ps[p].posz = DESTINATION(i).z - 6144ul;
                        else
                            ps[p].posz = DESTINATION(i).z + 6144ul;
                        ps[p].oposz = ps[p].posz;

                        hittype[ps[p].i].bposx = ps[p].posx;
                        hittype[ps[p].i].bposy = ps[p].posy;
                        hittype[ps[p].i].bposz = ps[p].posz;

                        changespritesect(j, DESTINATION(i).sectnum);
                        ps[p].cursectnum = DESTINATION(i).sectnum;

                        break;
                    }
                }

                /* Tag 1 enters water. Tag 2 returns to the surface. */
                k = 0;

                if (on_floor && tag == 1 && ps[p].on_ground &&
                    ps[p].posz > (long)(sector[sect].floorz - (16ul << 8)) &&
                    ((sync[p].bits & 2) || ps[p].poszv > 2048)) {
                    k = 1;
                    if (screenpeek == p) {
                        FX_StopAllSounds();
                        clearsoundlocks();
                    }

                    ps[p].oposz = ps[p].posz = sector[DESTINATION(i).sectnum].ceilingz + (7ul << 8);

                    ps[p].posxv = 4096 - (krand() & 8192);
                    ps[p].posyv = 4096 - (krand() & 8192);
                }

                if (on_floor && tag == 2 &&
                    ps[p].posz < (long)(sector[sect].ceilingz + (6ul << 8))) {
                    k = 1;

                    if (screenpeek == p) {
                        FX_StopAllSounds();
                        clearsoundlocks();
                    }

                    ps[p].oposz = ps[p].posz = sector[DESTINATION(i).sectnum].floorz - (7ul << 8);

                    ps[p].jumping_toggle = 1;
                    ps[p].jumping_counter = 0;
                }

                if (k == 1) {
                    if (DESTINATION(i).owner != sprite[i].owner)
                        ps[p].transporter_hold = -2;
                    ps[p].cursectnum = DESTINATION(i).sectnum;

                    changespritesect(j, DESTINATION(i).sectnum);
                    setsprite(ps[p].i, ps[p].posx, ps[p].posy, ps[p].posz + (unsigned long)PHEIGHT);

                    setpal(&ps[p]);

                    if ((krand() & 255) < 32)
                        spawn(j, WATERSPLASH2);

                    if (tag == 1) {
                        for (l = 0; l < 9; l++) {
                            bubble = spawn(ps[p].i, WATERBUBBLE);
                            sprite[bubble].z += (unsigned long)krand() & 16383;
                        }
                    }
                }
                break;

            case 1:
                switch (sprite[j].picnum) {
                case SHARK:
                case COMMANDER:
                case OCTABRAIN:
                case GREENSLIME:
                case GREENSLIME + 1:
                case GREENSLIME + 2:
                case GREENSLIME + 3:
                case GREENSLIME + 4:
                case GREENSLIME + 5:
                case GREENSLIME + 6:
                case GREENSLIME + 7:
                    if (sprite[j].extra > 0)
                        goto advance_sprite;
                }
                /* Other actors fall through to the sprite checks. */
            case 4:
            case 5:
            case 12:
            case 13:
                speed_z = klabs(sprite[j].zvel);

                warp = 0;
                if (speed_z && tag == 2 &&
                    sprite[j].z < (long)(sector[sect].ceilingz + (unsigned long)speed_z))
                    warp = 1;

                if (speed_z && tag == 1 &&
                    sprite[j].z > (long)(sector[sect].floorz - (unsigned long)speed_z))
                    warp = 1;

                if (tag == 0 &&
                    (on_floor || klabs((long)(sprite[j].z - (unsigned long)sprite[i].z)) < 4096)) {
                    if (DESTINATION(i).owner != sprite[i].owner && on_floor &&
                        hittype[i].temp_data[0] > 0 && sprite[j].statnum != 5) {
                        /* A busy pad defers the rest of this sector. */
                        hittype[i].temp_data[0] += 1ul;
                        goto advance_gate;
                    }
                    warp = 1;
                }

                if (!warp)
                    goto advance_sprite;
                switch (sprite[j].picnum) {
                case TRANSPORTERSTAR:
                case TRANSPORTERBEAM:
                case TRIPBOMB:
                case BULLETHOLE:
                case WATERSPLASH2:
                case BURNING:
                case BURNING2:
                case FIRE:
                case FIRE2:
                case TOILETWATER:
                case LASERLINE:
                    goto advance_sprite;
                case PLAYERONWATER:
                    if (tag == 2) {
                        sprite[j].cstat &= 32767;
                        break;
                    }
                    /* Fall through for a dry pad or a water entry. */
                default:
                    if (sprite[j].statnum == 5 && !(tag == 1 || tag == 2))
                        break;
                    /* Fall through to the transfer. */
                case WATERBUBBLE:
                    /* A bubble skips the status-5 restriction. */
                    if (tag > 0) {
                        k = spawn(j, WATERSPLASH2);
                        if (tag == 1 && sprite[j].statnum == 4) {
                            sprite[k].xvel = sprite[j].xvel >> 1;
                            sprite[k].ang = sprite[j].ang;
                            ssp(k, CLIPMASK0);
                        }
                    }

                    switch (tag) {
                    case 0:
                        if (on_floor) {
                            if (sprite[j].statnum == 4 ||
                                (checkcursectnums(sect) == -1 &&
                                 checkcursectnums(DESTINATION(i).sectnum) == -1)) {
                                sprite[j].x += DESTINATION(i).x - (unsigned long)sprite[i].x;
                                sprite[j].y += DESTINATION(i).y - (unsigned long)sprite[i].y;
                                sprite[j].z -= (unsigned long)sprite[i].z -
                                               sector[DESTINATION(i).sectnum].floorz;
                                sprite[j].ang = DESTINATION(i).ang;

                                hittype[j].bposx = sprite[j].x;
                                hittype[j].bposy = sprite[j].y;
                                hittype[j].bposz = sprite[j].z;

                                if (sprite[i].pal == 0) {
                                    k = spawn(i, TRANSPORTERBEAM);
                                    k = spawn(sprite[i].owner, TRANSPORTERBEAM);
                                }

                                if (DESTINATION(i).owner != sprite[i].owner) {
                                    hittype[i].temp_data[0] = 13;
                                    hittype[sprite[i].owner].temp_data[0] = 13;
                                }

                                changespritesect(j, DESTINATION(i).sectnum);
                            }
                        } else {
                            sprite[j].x += DESTINATION(i).x - (unsigned long)sprite[i].x;
                            sprite[j].y += DESTINATION(i).y - (unsigned long)sprite[i].y;
                            sprite[j].z = DESTINATION(i).z + 4096ul;

                            hittype[j].bposx = sprite[j].x;
                            hittype[j].bposy = sprite[j].y;
                            hittype[j].bposz = sprite[j].z;

                            changespritesect(j, DESTINATION(i).sectnum);
                        }
                        break;
                    case 1:
                        sprite[j].x += DESTINATION(i).x - (unsigned long)sprite[i].x;
                        sprite[j].y += DESTINATION(i).y - (unsigned long)sprite[i].y;
                        sprite[j].z =
                            sector[DESTINATION(i).sectnum].ceilingz + (unsigned long)speed_z;

                        hittype[j].bposx = sprite[j].x;
                        hittype[j].bposy = sprite[j].y;
                        hittype[j].bposz = sprite[j].z;

                        changespritesect(j, DESTINATION(i).sectnum);
                        break;
                    case 2:
                        sprite[j].x += DESTINATION(i).x - (unsigned long)sprite[i].x;
                        sprite[j].y += DESTINATION(i).y - (unsigned long)sprite[i].y;
                        sprite[j].z =
                            sector[DESTINATION(i).sectnum].floorz - (unsigned long)speed_z;

                        hittype[j].bposx = sprite[j].x;
                        hittype[j].bposy = sprite[j].y;
                        hittype[j].bposz = sprite[j].z;

                        changespritesect(j, DESTINATION(i).sectnum);
                        break;
                    }

                    break;
                }
                break;
            }
        advance_sprite:
            j = next_sprite;
        }
    advance_gate:
        i = next_gate;
    }
}
