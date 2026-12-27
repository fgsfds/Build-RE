/*
 * Adapted from NBlood/Redneck-Rampage-RE game3.c and PRAGMAS.H, view helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle, Ken Silverman.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game3.c
 * Fixed-point reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/PRAGMAS.H
 */
#include "WEAPONS.H"
#include "WALL.H"

extern int camera_distance, camera_clock;
void update_sector_z(int, int, int, short *);
#pragma aux update_sector_z modify exact [eax ebx ecx edx]
/* Build returns the full angle in EAX. The camera stores the low word. */
int get_angle(long, long);
#pragma aux get_angle modify exact [eax edx]

int mulscale16(int, int);
#pragma aux mulscale16 = "imul edx" "shrd eax,edx,16" parm nomemory [eax] [edx] value [eax] modify exact [eax edx];
int mulscale28(int, int);
#pragma aux mulscale28 = "imul edx" "shrd eax,edx,28" parm nomemory [eax] [edx] value [eax] modify exact [eax edx];
int divscale16(int, int);
#pragma aux divscale16 = "mov edx,eax" "sar edx,16" "shl eax,16" "idiv ebx" parm nomemory [eax] [ebx] value [eax] modify exact [eax edx];
int camera_abs(int);
#pragma aux camera_abs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax];
#define minimum(a, b) ((a) < (b) ? (a) : (b))

void view(struct player_record *pp, long *vx, long *vy, long *vz, short *vsectnum,
          short ang, short horiz)
{
    struct sprite_record *sp;
    long distance, nx, ny, nz, hx, hy;
    long hitx, hity, hitz;
    short saved_cstat, hitsect, hitwall, hitsprite, wall_angle;

    nx = sintable[(ang + 1536) & 2047] >> 4;
    ny = sintable[(ang + 1024) & 2047] >> 4;
    nz = (horiz - 100) * 128;
    sp = &sprites[pp->i];
    saved_cstat = sp->cstat;
    sp->cstat &= (short)~0x101;
    update_sector_z(*vx, *vy, *vz, vsectnum);
    hitscan(*vx, *vy, *vz, *vsectnum, nx, ny, nz, &hitsect, &hitwall, &hitsprite,
            &hitx, &hity, &hitz, 0x1000040);
    if (*vsectnum < 0) {
        sp->cstat = saved_cstat;
        return;
    }

    hx = hitx - *vx;
    hy = hity - *vy;
    if (camera_abs(nx) + camera_abs(ny) > camera_abs(hx) + camera_abs(hy)) {
        *vsectnum = hitsect;
        if (hitwall >= 0) {
            wall_angle = get_angle(walls[walls[hitwall].point2].x - walls[hitwall].x,
                                   walls[walls[hitwall].point2].y - walls[hitwall].y);
            distance = nx * sintable[wall_angle] + ny * sintable[(wall_angle + 1536) & 2047];
            if (camera_abs(nx) > camera_abs(ny))
                hx -= mulscale28(nx, distance);
            else
                hy -= mulscale28(ny, distance);
        } else if (hitsprite < 0) {
            if (camera_abs(nx) > camera_abs(ny))
                hx -= nx >> 5;
            else
                hy -= ny >> 5;
        }

        /* Limit the camera immediately when an obstacle moves into view. */
        if (camera_abs(nx) > camera_abs(ny))
            distance = divscale16(hx, nx);
        else
            distance = divscale16(hy, ny);
        if (distance < camera_distance)
            camera_distance = distance;
    }

    *vx = *vx + mulscale16(nx, camera_distance);
    *vy = *vy + mulscale16(ny, camera_distance);
    *vz = *vz + mulscale16(nz, camera_distance);
    camera_distance = minimum(camera_distance + (((int)totalclock - camera_clock) << 10), 65536);
    camera_clock = totalclock;
    update_sector_z(*vx, *vy, *vz, vsectnum);
    sp->cstat = saved_cstat;
}
