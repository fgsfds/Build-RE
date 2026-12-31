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
extern int *g_t, multimode, player_skill, g_x, rdnk_friction;
extern short g_i, g_p;
extern char shaded_sector[1024];
extern const char move_trace1[], move_trace2[], move_trace3[], move_trace4[];

short get_angle(int, int);
#pragma aux get_angle modify exact [eax edx]
short get_inc_angle(short, short);
#pragma aux get_inc_angle modify exact [eax edx]
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
void set_sprite(short, int, int, int);
#pragma aux set_sprite modify exact [eax ebx ecx edx]
void alter_angle(short);
#pragma aux alter_angle modify exact [eax]
char dodge(struct sprite_record *);
#pragma aux dodge modify exact [eax]
int get_floor_z(short, int, int);
#pragma aux get_floor_z modify exact [eax ebx edx]
int get_ceiling_z(short, int, int);
#pragma aux get_ceiling_z modify exact [eax ebx edx]
int check_wall(short);
#pragma aux check_wall modify exact [eax]
int check_sector(short);
#pragma aux check_sector modify exact [eax]
void trace_sector(struct sector_record *, const char *);
#pragma aux trace_sector modify exact [eax]
int delete_sprite(short);
#pragma aux delete_sprite modify exact [eax]

int actor_sign(int);
#pragma aux actor_sign = "add ebx,ebx" "sbb eax,eax" "cmp eax,ebx" "adc al,0" parm nomemory [ebx] value [eax] modify exact [eax ebx];
int mulscale(int,int,int);
#pragma aux mulscale = "imul edx" "shrd eax,edx,cl" parm nomemory [eax] [edx] [ecx] value [eax] modify exact [eax edx];
/* The last use keeps the classification live in DI across collision recovery.
 * badguy returns only AX. The high word of EAX is unspecified. */
short classification(short);
#pragma aux classification = parm nomemory [di] value [di] modify exact [];
/* Keep the first projected coordinate in EBX across the second division. */
long predicted_x(long);
#pragma aux predicted_x = parm nomemory [ebx] value [ebx] modify exact nomemory [];

/* ESI holds the player sprite through the ceiling clamp. */
struct sprite_record *active_sprite(struct sprite_record *);
#pragma aux active_sprite = parm nomemory [esi] value [esi] modify exact nomemory [];

/* The two recovery paths enter the shared trace with different sprite
   registers. These pointer identities emit no instructions. */
struct sprite_record *actor_in_edx(struct sprite_record *);
#pragma aux actor_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
struct sprite_record *actor_in_eax(struct sprite_record *);
#pragma aux actor_in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];

void move_actor(void)
{
    long l, *moveptr;
    struct sector_record *current;
    short j, a, goalang, angdif;
    long daxvel;
    const char *trace_tag;
    /* Both collision recovery paths share the original sector trace/store tail. */
    a = g_sp->hitag;
    if (a == -1)
        a = 0;
    g_t[0]++;
    if (a & 1) {
        if (players[g_p].newowner >= 0)
            goalang = get_angle(players[g_p].oposx - g_sp->x, players[g_p].oposy - g_sp->y);
        else
            goalang = get_angle(players[g_p].posx - g_sp->x, players[g_p].posy - g_sp->y);
        angdif = get_inc_angle(g_sp->ang, goalang) >> 2;
        if (angdif > -8 && angdif < 0)
            angdif = 0;
        g_sp->ang += angdif;
    }
    if (a & 32)
        g_sp->ang += sintable[(g_t[0] << 3) & 2047] >> 6;
    if (a & 16) {
        if (players[g_p].newowner >= 0)
            goalang = get_angle(players[g_p].oposx - g_sp->x, players[g_p].oposy - g_sp->y);
        else
            goalang = get_angle(players[g_p].posx - g_sp->x, players[g_p].posy - g_sp->y);
        angdif = actor_sign(get_inc_angle(g_sp->ang, goalang)) << 5;
        if (angdif > -32 && angdif < 0) {
            angdif = 0;
            g_sp->ang = goalang;
        }
        g_sp->ang += angdif;
    }
    if (a & 32768) {
        if (players[g_p].newowner >= 0)
            goalang =
                (get_angle(players[g_p].oposx - g_sp->x, players[g_p].oposy - g_sp->y) + 1024) &
                2047;
        else
            goalang =
                (get_angle(players[g_p].posx - g_sp->x, players[g_p].posy - g_sp->y) + 1024) &
                2047;
        angdif = actor_sign(get_inc_angle(g_sp->ang, goalang)) << 5;
        if (angdif > -32 && angdif < 0) {
            angdif = 0;
            g_sp->ang = goalang;
        }
        g_sp->ang += angdif;
    }
    if ((a & 257) == 257)
        if (g_t[0] < 16)
            g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] >> 5;
    if (a & 256) {
        if (g_sp->picnum == 7280) {
            if (g_t[0] < 8)
                g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] / 30;
        } else if (g_sp->picnum == 8705) {
            if (g_t[0] < 8)
                g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] / 35;
        }
    }
    if (a & 8192) {
        if (g_sp->picnum == 7280) {
            if (g_t[0] < 8)
                g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] / 24;
        } else if (g_sp->picnum == 8705) {
            if (g_t[0] < 8)
                g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] / 28;
        }
    }
    if (a & 16384)
        if (g_t[0] < 8)
            g_sp->zvel -= sintable[(512 + (g_t[0] << 4)) & 2047] / 24;
    if (a & 64) {
        long newx, newy;
        newx = predicted_x(players[g_p].posx + players[g_p].posxv / 768);
        newy = players[g_p].posy + players[g_p].posyv / 768;
        goalang = get_angle(newx - g_sp->x, newy - g_sp->y);
        angdif = get_inc_angle(g_sp->ang, goalang) >> 2;
        if (angdif > -8 && angdif < 0)
            angdif = 0;
        g_sp->ang += angdif;
    }
    if (g_t[1] == 0 || a == 0) {
        if ((badguy(g_sp) && g_sp->extra <= 0) || hittype[g_i].bposx != g_sp->x ||
            hittype[g_i].bposy != g_sp->y) {
            hittype[g_i].bposx = g_sp->x;
            hittype[g_i].bposy = g_sp->y;
            set_sprite(g_i, g_sp->x, g_sp->y, g_sp->z);
        }
        if (badguy(g_sp) && g_sp->extra <= 0) {
            if (sectors[g_sp->sectnum].ceilingstat & 1) {
                if (shaded_sector[g_sp->sectnum] == 1)
                    g_sp->shade += (16 - g_sp->shade) >> 1;
                else
                    g_sp->shade += (sectors[g_sp->sectnum].ceilingshade - g_sp->shade) >> 1;
            } else
                g_sp->shade += (sectors[g_sp->sectnum].floorshade - g_sp->shade) >> 1;
        }
        return;
    }
    moveptr = (long *)g_t[1];
    if (a & 2)
        g_sp->xvel += (*moveptr - g_sp->xvel) >> 1;
    if (a & 4)
        g_sp->zvel += ((moveptr[1] << 4) - g_sp->zvel) >> 1;
    if (a & 4096)
        dodge(g_sp);
    if (g_sp->picnum != 3845)
        alter_angle(a);
    if (g_sp->xvel > -6 && g_sp->xvel < 6)
        g_sp->xvel = 0;
    a = badguy(g_sp);
    if (g_sp->xvel || g_sp->zvel) {
        if (a) {
            if (g_sp->picnum == 4916 && g_sp->extra > 0) {
                if (g_sp->zvel > 0) {
                    hittype[g_i].floorz = l = get_floor_z(g_sp->sectnum, g_sp->x, g_sp->y);
                    if (g_sp->z > l - 7168)
                        g_sp->z = l - 7168;
                } else {
                    hittype[g_i].ceilingz = l = get_ceiling_z(g_sp->sectnum, g_sp->x, g_sp->y);
                    if (g_sp->z - l < 12800) {
                        g_sp->z = l + 12800;
                        g_sp->zvel = 0;
                    }
                }
            }
            if (g_sp->zvel > 0 && hittype[g_i].floorz < g_sp->z)
                g_sp->z = hittype[g_i].floorz;
            if (g_sp->zvel < 0) {
                l = get_ceiling_z(g_sp->sectnum, g_sp->x, g_sp->y);
                if (g_sp->z - l < 16896 && !(sectors[g_sp->sectnum].ceilingstat & 1)) {
                    g_sp->z = l + 16896;
                    g_sp->zvel >>= 1;
                }
            }
        } else if (g_sp->picnum == 3845)
            if (g_sp->z - hittype[g_i].ceilingz < 8192)
                active_sprite(g_sp)->z = hittype[g_i].ceilingz + 8192;
        daxvel = g_sp->xvel;
        angdif = g_sp->ang;
        if (a) {
            if (g_x < 960 && g_sp->xrepeat > 16) {
                daxvel = -(1024 - g_x);
                angdif = get_angle(players[g_p].posx - g_sp->x, players[g_p].posy - g_sp->y);
                if (g_x < 512) {
                    players[g_p].posxv = 0;
                    players[g_p].posyv = 0;
                } else {
                    players[g_p].posxv =
                        mulscale(players[g_p].posxv, rdnk_friction - 0x2000, 16);
                    players[g_p].posyv =
                        mulscale(players[g_p].posyv, rdnk_friction - 0x2000, 16);
                }
            } else if (g_sp->picnum != 4916 && g_sp->picnum != 5501 && g_sp->picnum != 5260) {
                if (hittype[g_i].bposz != g_sp->z || (multimode < 2 && player_skill < 2)) {
                    if ((g_t[0] & 1) || players[g_p].actorsqu == g_i)
                        return;
                    else
                        daxvel <<= 1;
                } else {
                    if ((g_t[0] & 3) || players[g_p].actorsqu == g_i)
                        return;
                    else
                        daxvel <<= 2;
                }
            }
        }
        if (sectors[g_sp->sectnum].lotag != 1) {
            switch (g_sp->picnum) {
                case 7192:
                case 7199:
                    daxvel >>= 1;
                    break;
            }
        } else if (sectors[g_sp->sectnum].lotag == 1) {
            switch (g_sp->picnum) {
                case 5890:
                case 5891:
                    daxvel >>= 1;
                    break;
            }
        }
        j = hittype[g_i].movflag =
            move_sprite_engine(g_i, (daxvel * sintable[(angdif + 512) & 2047]) >> 14,
                               (daxvel * sintable[angdif & 2047]) >> 14, g_sp->zvel, 0x10001);
        if (g_sp->picnum != 4260) {
            if ((j & 49152) == 32768) {
                if (check_wall(j & 8191)) {
                    g_sp->z = sectors[g_sp->sectnum].ceilingz;
                    move_sprite_engine(g_i, (daxvel * sintable[(angdif + 512) & 2047]) >> 14,
                                       (daxvel * sintable[angdif & 2047]) >> 14, g_sp->zvel,
                                       0x10001);
                    trace_sector_index(g_sp->sectnum, move_trace1);
                    current = &sectors[actor_in_eax(g_sp)->sectnum];
                    trace_tag = move_trace2;
                    goto TRACE_RECOVERY;
                }
            } else if ((j & 49152) == 16384)
                if (check_sector(j & 1023)) {
                    move_sprite_engine(g_i, (daxvel * sintable[(angdif + 512) & 2047]) >> 14,
                                       (daxvel * sintable[angdif & 2047]) >> 14, g_sp->zvel,
                                       0x10001);
                    trace_sector_index(g_sp->sectnum, move_trace3);
                    current = &sectors[actor_in_edx(g_sp)->sectnum];
                    trace_tag = move_trace4;
TRACE_RECOVERY:
                    trace_sector(current, trace_tag);
                    g_sp->z = sectors[g_sp->sectnum].floorz;
                }
        }
    }
    if (classification(a)) {
        if (sectors[g_sp->sectnum].ceilingstat & 1) {
            if (shaded_sector[g_sp->sectnum] == 1)
                g_sp->shade += (16 - g_sp->shade) >> 1;
            else
                g_sp->shade += (sectors[g_sp->sectnum].ceilingshade - g_sp->shade) >> 1;
        } else
            g_sp->shade += (sectors[g_sp->sectnum].floorshade - g_sp->shade) >> 1;
        if (sectors[actor_in_eax(g_sp)->sectnum].floorpicnum == 1089)
            delete_sprite(g_i);
    }
}
