/*
 * Adapted from NBlood/Redneck-Rampage-RE game5.c, sprite animation.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game5.c
 */
#include "USERDEFS.H"
#include "MOTION.H"

extern struct sprite_record temp_sprites[1024];
extern short view_player, numsectors, tilesizx[9216];
extern int sprite_sort_count;
extern char shaded_sector[1024], display_mirror;
extern int *actor_scripts[9216];
extern const char animation_trace[], source_name[];

void animation_notice(short, const char *);
#pragma aux animation_notice parm [eax] [edx] modify exact [eax edx]
void hunt_notice(int);
#pragma aux hunt_notice modify exact [eax]
short get_angle(int, int);
#pragma aux get_angle modify exact [eax edx]
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
void debug_copy(void *, const void *, unsigned, const char *, int, int);
#pragma aux debug_copy modify exact [eax ebx ecx edx]
int mulscale16(int, int);
#pragma aux mulscale16 = "imul edx" "shrd eax,edx,16" parm nomemory [eax] [edx] value [eax] modify exact [eax edx];
int animation_abs(int);
#pragma aux animation_abs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax];

void animate_sprites(int x, int y, short a, int smoothratio)
{
    struct sprite_record *s;
    short i;
    int l;
    short k;
    short bg;
    struct sprite_record *t;
    short sect;
    int *action;
    short j;
    int t3, daz, xrep, yrep;
    bg = 0;
    animation_notice(view_player, animation_trace);
    for (j = 0; j < sprite_sort_count; j++) {
        t = &temp_sprites[j];
        i = t->owner;
        s = &sprites[t->owner];
        switch (t->picnum) {
            case 0x10a4:
            case 0x1351:
            case 0x1603:
            case 0x1a02:
                if ((t->cstat & 32768) == 0 && (t->cstat & 257) &&
                    animation_abs(players[view_player].posx - t->x) +
                            animation_abs(players[view_player].posy - t->y) <
                        46080) {
                    short daang = get_angle(t->x - players[view_player].posx,
                                            t->y - players[view_player].posy) &
                                  2047;
                    if (animation_abs(players[view_player].ang - daang) < 128)
                        hunt_notice(32);
                    else
                        hunt_notice(64);
                }
            default:
                if ((t->cstat & 16) || (badguy(t) && t->extra > 0) || t->statnum == 10) {
                    if (shaded_sector[s->sectnum] == 1 && s->statnum != 1) {
                        s->shade = 16;
                        t->shade = 16;
                    }
                    continue;
                }
        }
        /* The actor classification call still runs on parallax ceilings. */
        if (sectors[t->sectnum].ceilingstat & 1) {
            if (badguy(s))
                l = s->shade;
            else
                l = s->shade;
        } else
            l = sectors[t->sectnum].floorshade;
        if (l < -127)
            l = -127;
        if (l > 128)
            l = 127;
        t->shade = l;
    }
    for (j = 0; j < sprite_sort_count; j++) {
        t = &temp_sprites[j];
        i = t->owner;
        s = &sprites[t->owner];
        if (t->statnum == 99)
            continue;
        if (s->statnum != 1 && s->picnum == 0xf05 && players[s->yvel].newowner == -1 &&
            s->owner >= 0) {
            t->x -=
                mulscale16(65536 - smoothratio, players[s->yvel].posx - players[s->yvel].oposx);
            t->y -=
                mulscale16(65536 - smoothratio, players[s->yvel].posy - players[s->yvel].oposy);
            t->z = players[s->yvel].oposz +
                   mulscale16(smoothratio, players[s->yvel].posz - players[s->yvel].oposz);
            t->z += (40 << 8);
            s->xrepeat = 24;
            s->yrepeat = 17;
        } else if ((s->statnum == 0 && s->picnum != 0x512) || s->statnum == 10 ||
                   s->statnum == 6 || s->statnum == 4 || s->statnum == 5 || s->statnum == 1) {
            t->x -= mulscale16(65536 - smoothratio, s->x - hittype[i].bposx);
            t->y -= mulscale16(65536 - smoothratio, s->y - hittype[i].bposy);
            t->z -= mulscale16(65536 - smoothratio, s->z - hittype[i].bposz);
        }
        /* Script state holds the frame index and the action record address. */
        sect = s->sectnum;
        t3 = hittype[i].temp_data[3];
        action = (int *)hittype[i].temp_data[4];
        switch (s->picnum) {
            case 0x6ee:
                k = get_angle(s->x - x, s->y - y);
                k = ((s->ang + 3072 + 128 - k) & 2047) / 170;
                if (k > 6) {
                    k = 12 - k;
                    t->cstat |= 4;
                } else
                    t->cstat &= ~4;
                t->picnum = 0x6ee + k;
                break;
            case 0xf05:
                break;
            default:
                if (sectors[sect].floorpal)
                    t->pal = sectors[sect].floorpal;
                break;
        }
        if (actor_scripts[s->picnum] && (t->cstat & 48) != 48) {
            if (action) {
                l = action[2];
                switch (l) {
                    case 2:
                        k = (((s->ang + 3072 + 128 - a) & 2047) >> 8) & 1;
                        break;
                    case 3:
                    case 4:
                        k = (((s->ang + 3072 + 128 - a) & 2047) >> 7) & 7;
                        if (k > 3) {
                            t->cstat |= 4;
                            k = 7 - k;
                        } else
                            t->cstat &= ~4;
                        break;
                    case 5:
                        k = get_angle(s->x - x, s->y - y);
                        k = (((s->ang + 3072 + 128 - k) & 2047) >> 8) & 7;
                        if (k > 4) {
                            k = 8 - k;
                            t->cstat |= 4;
                        } else
                            t->cstat &= ~4;
                        break;
                    case 7:
                        k = get_angle(s->x - x, s->y - y);
                        k = ((s->ang + 3072 + 128 - k) & 2047) / 170;
                        if (k > 6) {
                            k = 12 - k;
                            t->cstat |= 4;
                        } else
                            t->cstat &= ~4;
                        break;
                    case 8:
                        k = (((s->ang + 3072 + 128 - a) & 2047) >> 8) & 7;
                        t->cstat &= ~4;
                        break;
                    default:
                        bg = badguy(s);
                        if (bg && s->statnum == 2 && s->extra > 0) {
                            k = get_angle(s->x - x, s->y - y);
                            k = (((s->ang + 3072 + 128 - k) & 2047) >> 8) & 7;
                            if (k > 4) {
                                k = 8 - k;
                                t->cstat |= 4;
                            } else
                                t->cstat &= ~4;
                            break;
                        }
                        k = 0;
                        bg = 0;
                        break;
                }
                /* The original tests bg here even though the two paths agree. */
                if (bg)
                    t->picnum += k + action[0] + l * t3;
                else
                    t->picnum += k + action[0] + l * t3;
                if (l > 0)
                    while (tilesizx[t->picnum] == 0 && t->picnum > 0)
                        t->picnum -= l;
                if (hittype[i].dispicnum >= 0)
                    hittype[i].dispicnum = t->picnum;
            } else if (display_mirror == 1)
                t->cstat |= 4;
        }
        if (s->statnum == 13 || badguy(s))
            if ((s->cstat & 48) == 0 && t->statnum != 99) {
                if (hittype[i].dispicnum < 0) {
                    hittype[i].dispicnum++;
                    continue;
                } else {
                    int flag = 0;
                    if (sect >= 0 && sect < numsectors &&
                        animation_abs(sectors[sect].ceilingheinum - sectors[sect].floorheinum) >
                            576)
                        flag = 1;
                    if (!flag && ud.shadows && sprite_sort_count < 1022) {
                        daz = sectors[sect].floorz;
                        if (s->z - daz < (8 << 8))
                            if (players[view_player].posz < daz) {
                                debug_copy(&temp_sprites[sprite_sort_count], t,
                                           sizeof(struct sprite_record), source_name, 243, 4);
                                temp_sprites[sprite_sort_count].statnum = 99;
                                temp_sprites[sprite_sort_count].yrepeat = t->yrepeat >> 3;
                                if (t->yrepeat < 4)
                                    t->yrepeat = 4;
                                temp_sprites[sprite_sort_count].shade = 127;
                                temp_sprites[sprite_sort_count].cstat |= 2;
                                temp_sprites[sprite_sort_count].z = daz;
                                /* Preserve the two repeat round trips in the shadow copy. */
                                xrep = temp_sprites[sprite_sort_count].xrepeat;
                                temp_sprites[sprite_sort_count].xrepeat = xrep;
                                temp_sprites[sprite_sort_count].pal = 4;
                                yrep = temp_sprites[sprite_sort_count].yrepeat;
                                temp_sprites[sprite_sort_count].yrepeat = yrep;
                                sprite_sort_count++;
                            }
                    }
                }
            }
        if (s->statnum == 806)
            t->statnum = 1023;
        hittype[i].dispicnum = t->picnum;
        if (sectors[t->sectnum].floorpicnum == 1089)
            t->xrepeat = t->yrepeat = 0;
    }
}
