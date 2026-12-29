/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef2.c, actor movement.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef2.c
 */
#include "MOTION.H"

extern struct sprite_record *g_sp;
extern int *g_t;
extern short g_i, g_p;
extern int WindDir;

int krand(void);
#pragma aux krand modify exact [eax]
short get_angle(int, int);
#pragma aux get_angle modify exact [eax edx]
short get_inc_angle(short, short);
#pragma aux get_inc_angle modify exact [eax edx]
long scan_player_view(short);
#pragma aux scan_player_view modify exact [eax]
short furthest_angle(short, short);
#pragma aux furthest_angle modify exact [eax edx]

/* Upstream PRAGMAS.H absolute value kernel, counted as inline assembly. */
int actor_abs(int);
#pragma aux actor_abs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];

/* Keep the actor and both X coordinates in the original registers.
 * These bindings emit no instructions. */
struct sprite_record *wind_actor(struct sprite_record *);
#pragma aux wind_actor = parm [eax] value [eax] modify exact nomemory [];
long origin_x(long);
#pragma aux origin_x = parm nomemory [ebx] value [ebx] modify exact nomemory [];
long last_x(long);
#pragma aux last_x = parm nomemory [eax] value [eax] modify exact nomemory [];

/* The owner update copies EAX to EDX after furthest_angle. Only the
 * low word is stored in the sprite, so the upper bits are immaterial. */
int angle_value(short);
#pragma aux angle_value = parm nomemory [ax] value [eax] modify exact [];
int face_angle(int);
#pragma aux face_angle = parm nomemory [edx] value [edx] modify exact nomemory [];

void alter_angle(short a)
{
    short aang, angdif, goalang, j;
    long ticselapsed, *moveptr;

    moveptr = (long *)g_t[1];
    ticselapsed = g_t[0] & 31;
    aang = g_sp->ang;
    g_sp->xvel += (*moveptr - g_sp->xvel) / 5;
    if (g_sp->zvel < 648)
        g_sp->zvel += ((moveptr[1] << 4) - g_sp->zvel) / 5;

    if (a & 0x4000)
        wind_actor(g_sp)->ang = WindDir;
    else if (a & 512) {
        g_sp->owner = players[g_p].i;
        if (sprites[g_sp->owner].picnum == 3845) {
            long goaly = hittype[g_i].lastvy - g_sp->y;
            long goalx = last_x(hittype[g_i].lastvx) - origin_x(g_sp->x);
            goalang = get_angle(goalx, goaly);
        } else {
            goalang = get_angle(sprites[g_sp->owner].x - g_sp->x,
                                sprites[g_sp->owner].y - g_sp->y);
        }
        if (g_sp->xvel && g_sp->picnum != 4916) {
            angdif = get_inc_angle(aang, goalang);
            if (ticselapsed < 2) {
                if (actor_abs(angdif) < 256) {
                    j = 128 - (krand() & 256);
                    g_sp->ang += j;
                    if (scan_player_view(g_i) < 844)
                        g_sp->ang -= j;
                }
            } else if (ticselapsed > 18 && ticselapsed < 26) {
                if (actor_abs(angdif >> 2) < 128)
                    g_sp->ang = goalang;
                else
                    g_sp->ang += angdif >> 2;
            }
        } else
            g_sp->ang = goalang;
    }
    if (ticselapsed < 1) {
        j = 2;
        if (a & 1024) {
            goalang = face_angle(angle_value(furthest_angle(g_i, j)));
            g_sp->ang = goalang;
            g_sp->owner = players[g_p].i;
        }
        if (a & 128) {
            goalang = furthest_angle(g_i, j);
            g_sp->ang = goalang;
        }
    }
}
