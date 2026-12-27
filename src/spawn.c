/*
 * Adapted from NBlood/Redneck-Rampage-RE game4.c, helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game4.c
 */
#include "USERDEFS.H"
#include "MOTION.H"
#include "SPAWN.H"

extern int *actor_scripts[9216];
extern char actor_type[9216];
char wall_switch_check(short);
#pragma aux wall_switch_check modify exact[eax]
int change_sprite_stat(short, short);
#pragma aux change_sprite_stat modify exact[eax edx]
short actor_fella(struct sprite_record *);
#pragma aux actor_fella modify exact[eax]
void make_it_fall(short);
#pragma aux make_it_fall modify exact[eax]
void set_fog(short);
#pragma aux set_fog modify exact[eax]

#define T1 hittype[i].temp_data[0]
#define T2 hittype[i].temp_data[1]
#define T3 hittype[i].temp_data[2]
#define T4 hittype[i].temp_data[3]
#define T5 hittype[i].temp_data[4]
#define T6 hittype[i].temp_data[5]
#define PN sprites[i].picnum
#define SX sprites[i].x
#define SY sprites[i].y
#define SZ sprites[i].z
#define CS sprites[i].cstat
#define SS sprites[i].shade
#define SHT sprites[i].hitag
#define SLT sprites[i].lotag
#define SH sprites[i].extra
#define OW sprites[i].owner
#define SECT sprites[i].sectnum

extern short view_player;
/* Read-only low-word binding for the engine impact-damage value. */
extern short impact_damage;

/* Keep the source in ESI before the tile number is spilled. Only the
 * signed low word of the incoming EAX is used. These emit no instructions. */
int actor_source(short);
#pragma aux actor_source = parm nomemory[ax] value[eax] modify exact nomemory[];
int save_source(int);
#pragma aux save_source = parm nomemory[esi] value[esi] modify exact nomemory[];
short tile_input(short);
#pragma aux tile_input = parm nomemory[dx] value[dx] modify exact nomemory[];

short spawn(short source, short pn)
{
    short i, s, j;
    struct sprite_record *sp;
    int k;

    j = save_source(actor_source(source));
    pn = tile_input(pn);

    if (j >= 0) {
        i = egs(sprites[j].sectnum, sprites[j].x, sprites[j].y, sprites[j].z, pn, 0, 0, 0, 0, 0, 0,
                j, 0);
        hittype[i].picnum = sprites[j].picnum;
    } else {
        i = pn;
        hittype[i].picnum = PN;
        hittype[i].timetosleep = 0;
        hittype[i].extra = -1;
        hittype[i].bposx = SX;
        hittype[i].bposy = SY;
        hittype[i].bposz = SZ;
        OW = hittype[i].owner = i;
        hittype[i].cgg = 0;
        hittype[i].movflag = 0;
        hittype[i].tempang = 0;
        hittype[i].dispicnum = 0;
        hittype[i].floorz = sectors[SECT].floorz;
        hittype[i].ceilingz = sectors[SECT].ceilingz;
        hittype[i].lastvx = 0;
        hittype[i].lastvy = 0;
        hittype[i].actorstayput = -1;
        T1 = T2 = T3 = T4 = T5 = T6 = 0;
        if (CS & 48)
            if (!(PN >= 0x433 && PN <= 0x436)) {
                if (SS == 127)
                    return i;
                if (wall_switch_check(i) == 1 && (CS & 16)) {
                    if (PN != 0x52 && PN != 0x81 && sprites[i].pal) {
                        if (ud.multimode < 2 || (ud.multimode > 1 && ud.coop == 1)) {
                            sprites[i].xrepeat = sprites[i].yrepeat = 0;
                            sprites[i].cstat = SLT = SHT = 0;
                            return i;
                        }
                    }
                    CS |= 257;
                    if (sprites[i].pal && PN != 0x52 && PN != 0x81)
                        sprites[i].pal = 0;
                    return i;
                }
                if (SHT) {
                    change_sprite_stat(i, 12);
                    CS |= 257;
                    SH = impact_damage;
                    return i;
                }
            }
        s = PN;
        if (CS & 1)
            CS |= 256;
        if (actor_scripts[s]) {
            SH = actor_scripts[s][0];
            T5 = actor_scripts[s][1];
            T2 = actor_scripts[s][2];
            if (actor_scripts[s][3] && SHT == 0)
                SHT = actor_scripts[s][3];
        } else
            T2 = T5 = 0;
    }

    sp = &sprites[i];
    switch (sp->picnum) {
    default:
        if (actor_scripts[sp->picnum]) {
            if (j == -1 && sp->lotag > ud.player_skill) {
                sp->xrepeat = sp->yrepeat = 0;
                change_sprite_stat(i, 5);
                break;
            }
            if (sp->xrepeat == 0 || sp->yrepeat == 0)
                sp->xrepeat = sp->yrepeat = 1;
            if (actor_type[sp->picnum] & 3) {
                if (ud.monsters_off == 1) {
                    sp->xrepeat = sp->yrepeat = 0;
                    change_sprite_stat(i, 5);
                    break;
                }
                make_it_fall(i);
                if (actor_type[sp->picnum] & 2)
                    hittype[i].actorstayput = sp->sectnum;
                if (actor_fella(sp))
                    players[myconnectindex].max_actors_killed++;
                sp->clipdist = 80;
                if (j >= 0) {
                    if (sprites[j].picnum == 9) {
                        k = i;
                        hittype[k].tempang = sprites[k].pal = sprites[j].pal;
                    }
                    change_sprite_stat(i, 1);
                } else
                    change_sprite_stat(i, 2);
            } else {
                sp->clipdist = 40;
                sp->owner = i;
                change_sprite_stat(i, 1);
            }
            hittype[i].timetosleep = 0;
            if (j >= 0)
                sp->ang = sprites[j].ang;
        }
        break;
    case 0x1f00:
        sp->xrepeat = 0;
        sp->yrepeat = 0;
        set_fog(2);
        players[view_player].fogtype = 2;
        break;
    case 0x6a6:
    case 0x6a8:
        if (j >= 0) {
            short a, snum;
            if (sprites[j].picnum == 0xf05) {
                snum = sprites[j].yvel;
                a = players[snum].ang - (krand() & 63) + 8;
                k = krand() & 1;
                T1 = k;
                if (sp->picnum == 0x6a8)
                    sp->z = 1536 + players[snum].pyoff + players[snum].posz -
                            ((players[snum].horizoff + players[snum].horiz - 100) << 4);
                else
                    sp->z = 768 + players[snum].pyoff + players[snum].posz -
                            ((players[snum].horizoff + players[snum].horiz - 100) << 4);
                sp->zvel = -(krand() & 255);
            } else {
                a = sp->ang;
                sp->z = sprites[j].z - 8448;
            }
            sp->x = sprites[j].x + (sintable[(a + 512) & 2047] >> 7);
            sp->y = sprites[j].y + (sintable[a & 2047] >> 7);
            sp->shade = -8;
            sp->ang = a - 512;
            sp->xvel = 20;
            if (sp->picnum == 0x6a6)
                sp->xrepeat = sp->yrepeat = 2;
            else
                sp->xrepeat = sp->yrepeat = 4;
            change_sprite_stat(i, 5);
        }
        break;
    case 9:
        sp->extra = 53;
        break;
    case 0xf05:
        sp->xrepeat = sp->yrepeat = 0;
        j = ud.coop;
        if (j == 2)
            j = 0;
        if (ud.multimode < 2 || (ud.multimode > 1 && j != sp->lotag))
            change_sprite_stat(i, 5);
        else
            change_sprite_stat(i, 10);
        break;
    }
    return i;
}
