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
//-------------------------------------------------------------------------

#include "actors.h"
#include "actmul.h"
#include "actabs.h"

#define MAXSPRITESONSCREEN 1024
#define MAXSTATUS 1024
#define OW sprite[i].owner
#ifdef GAME_UPDATE
#define HANDBOMB_WEAPON 13
#else
#define HANDBOMB_WEAPON 10
#endif
#define T1 hittype[i].temp_data[0]
#define T2 hittype[i].temp_data[1]
#define T3 hittype[i].temp_data[2]
#define T4 hittype[i].temp_data[3]
#define T5 hittype[i].temp_data[4]

extern spritetype tsprite[];
extern long spritesortcnt, marker, lockout, recstat, shadows, multimode;
extern long *actorscrptr[];
extern unsigned char display_mirror, restorepalette, showweapons;
extern short tilesizx[], numplayers, myconnectindex, screenpeek, camerasprite, camsprite, myang,
    omyang, mycursectnum;
extern long myx, myy, myz, omyx, omyy, omyz, lastvisinc;
extern volatile long totalclock;
extern short badguy(spritetype *), getincangle(short, short);
extern long ldist(spritetype *, spritetype *);
extern int rand(void);
extern void *memcpy(void *, const void *, unsigned);

#define SECTOREFFECTOR 1
#define CRYSTALAMMO 46
#define ATOMICHEALTH 100
#define FLOORSLIME 200
#define STATIC 351
#define VIEWSCREEN2 499
#define VIEWSCREEN 502
#define CRACK1 546
#define CRACK2 547
#define CRACK3 548
#define CRACK4 549
#define FOOTPRINTS 550
#define DOMELITE 551
#define MIRROR 560
#define FEMMAG1 568
#define FEMMAG2 577
#define REACTOR2 578
#define NAKED1 603
#define CAMERA1 621
#define WATERBUBBLE 661
#define FOOTPRINTS2 672
#define FOOTPRINTS3 673
#define FOOTPRINTS4 674
#define CHAIR3 680
#define STATUE 753
#define SUSHIPLATE1 768
#define SUSHIPLATE2 769
#define SUSHIPLATE3 774
#define SUSHIPLATE4 779
#define STATUEFLASH 869
#define TREE1 908
#define TREE2 910
#define NEON1 925
#define NEON2 926
#define BULLETHOLE 952
#define FEMPIC5 963
#define FEMPIC6 964
#define FEMPIC7 965
#define HANGLIGHT 979
#define NEON3 1007
#define NEON4 1008
#define NEON5 1009
#define NEON6 1046
#define CRANEPOLE 1221
#define BLOODPOOL 1226
#define MONEY 1233
#define RAT 1267
#define FEMPIC1 1280
#define FEMPIC2 1289
#define PODFEM1 1294
#define FEMPIC3 1298
#define FEMPIC4 1306
#define FEM1 1312
#define FEM2 1317
#define FEM3 1321
#define FEM5 1323
#define BLOODYPOLE 1324
#define FEM4 1325
#define FEM6 1334
#define FEM6PAD 1335
#define FEM8 1336
#define FETUSJIB 1347
#define FETUS 1358
#define FETUSBROKE 1359
#define COOLEXPLOSION1 1360
#define WATERSPLASH2 1380
#define FEM7 1395
#define APLAYER 532
#define PLAYERONWATER 1420
#define DUKELYINGDEAD 1518
#define DUKETORSO 1520
#define DUKEGUN 1528
#define DUKELEG 1536
#define SHRINKSPARK 1646
#define HEADJIB1 1768
#define ARMJIB1 1772
#define LEGJIB1 1776
#define DRONE 1880
#define COMMANDER 1920
#define RECON 1960
#define LIZMANHEAD1 2201
#define LIZMANARM1 2205
#define LIZMANLEG1 2209
#define JIBS1 2245
#define JIBS2 2250
#define JIBS3 2255
#define JIBS4 2260
#define JIBS5 2265
#define BURNING 2270
#define FIRE 2271
#define JIBS6 2286
#define BLOODSPLAT1 2296
#define BLOODSPLAT3 2297
#define BLOODSPLAT2 2298
#define BLOODSPLAT4 2299
#define OOZ 2300
#define WALLBLOOD1 2301
#define WALLBLOOD2 2302
#define WALLBLOOD3 2303
#define WALLBLOOD4 2304
#define WALLBLOOD5 2305
#define WALLBLOOD7 2307
#define WALLBLOOD8 2308
#define OOZ2 2309
#define BURNING2 2310
#define FIRE2 2311
#define GREENSLIME 2370
#define SCRAP1 2400
#define SCRAP2 2404
#define SCRAP3 2408
#define SCRAP4 2412
#define SCRAP5 2416
#define GROWSPARK 2448
#define SHELL 2533
#define SHOTGUNSHELL 2535
#define FORCESPHERE 2590
#define RESPAWNMARKERRED 3190
#define RESPAWNMARKERYELLOW 3200
#define RESPAWNMARKERGREEN 3210
#define BLIMP 3400
#define FEM9 3450
#define FRAMEEFFECT1 4095
#define PUKE 4389
#define MAIL 4410
#define HOTMEAT 4427
#define PAPER 4460
#define XXXSTACY 4470
#define FOODOBJECT16 4545
#define TAMPON 4557
#define DOLPHIN1 4591
#define DOLPHIN2 4592
#define FEM10 4864
#define TOUGHGAL 4866
#define MAN 4871
#define MAN2 4872
#define WOMAN 4874
#define NATURALLIGHTNING 4890

/* GAME.C temporary sprites, adapted to both EPB releases.
 * First apply light and marker rules to the original sort list. */
void animatesprites(long x, long y, short a, long smoothratio)
{
    short i, j, k, p, sect;
    long l, t1, t3, t4;
    spritetype *s, *t;

    for (j = 0; j < spritesortcnt; j++) {
        t = &tsprite[j];
        i = t->owner;
        s = &sprite[t->owner];

        switch (t->picnum) {
        case BLOODPOOL:
        case PUKE:
        case FOOTPRINTS:
        case FOOTPRINTS2:
        case FOOTPRINTS3:
        case FOOTPRINTS4:
            if (t->shade == 127)
                continue;
            break;
        case RESPAWNMARKERRED:
        case RESPAWNMARKERYELLOW:
        case RESPAWNMARKERGREEN:
            if (marker == 0)
                t->xrepeat = t->yrepeat = 0;
            continue;
        case CHAIR3:

            k = (((t->ang + 3072 + 128 - a) & 2047) >> 8) & 7;
            if (k > 4) {
                k = 8 - k;
                t->cstat |= 4;
            } else
                t->cstat &= ~4;
            t->picnum = s->picnum + k;
            break;
        case BLOODSPLAT1:
        case BLOODSPLAT2:
        case BLOODSPLAT3:
        case BLOODSPLAT4:
            if (lockout)
                t->xrepeat = t->yrepeat = 0;
            else if (t->pal == 6) {
                t->shade = -127;
                continue;
            }
            /* Fall through. */
        case BULLETHOLE:
        case CRACK1:
        case CRACK2:
        case CRACK3:
        case CRACK4:
            t->shade = 16;
            continue;
        case NEON1:
        case NEON2:
        case NEON3:
        case NEON4:
        case NEON5:
        case NEON6:
            continue;
        case GREENSLIME:
        case GREENSLIME + 1:
        case GREENSLIME + 2:
        case GREENSLIME + 3:
        case GREENSLIME + 4:
        case GREENSLIME + 5:
        case GREENSLIME + 6:
        case GREENSLIME + 7:
            break;
        default:
            if (((t->cstat & 16)) || (badguy(t) && t->extra > 0) || t->statnum == 10)
                continue;
        }

        if (sector[t->sectnum].ceilingstat & 1)
            l = sector[t->sectnum].ceilingshade;
        else
            l = sector[t->sectnum].floorshade;

        if (l < -127)
            l = -127;
        if (l > 128)
            l = 127;
        t->shade = l;
    }

    /* The second pass visits its own additions. Status 99 skips
     * interpolation after the initial owner tile checks. */
    for (j = 0; j < spritesortcnt; j++) {
        t = &tsprite[j];
        i = t->owner;
        s = &sprite[i];

        switch (s->picnum) {
        case SECTOREFFECTOR:
            if (t->lotag == 27 && recstat == 1) {
                t->picnum = 11 + ((totalclock >> 3) & 1);
                t->cstat |= 128;
            } else
                t->xrepeat = t->yrepeat = 0;
            break;
        case NATURALLIGHTNING:
            t->shade = -127;
            break;
        case FEM1:
        case FEM2:
        case FEM3:
        case FEM4:
        case FEM5:
        case FEM6:
        case FEM7:
        case FEM8:
        case FEM9:
        case FEM10:
        case MAN:
        case MAN2:
        case WOMAN:
        case NAKED1:
        case PODFEM1:
        case FEMMAG1:
        case FEMMAG2:
        case FEMPIC1:
        case FEMPIC2:
        case FEMPIC3:
        case FEMPIC4:
        case FEMPIC5:
        case FEMPIC6:
        case FEMPIC7:
        case BLOODYPOLE:
        case FEM6PAD:
        case STATUE:
        case STATUEFLASH:
        case OOZ:
        case OOZ2:
        case WALLBLOOD1:
        case WALLBLOOD2:
        case WALLBLOOD3:
        case WALLBLOOD4:
        case WALLBLOOD5:
        case WALLBLOOD7:
        case WALLBLOOD8:
        case SUSHIPLATE1:
        case SUSHIPLATE2:
        case SUSHIPLATE3:
        case SUSHIPLATE4:
        case FETUS:
        case FETUSJIB:
        case FETUSBROKE:
        case HOTMEAT:
        case FOODOBJECT16:
        case DOLPHIN1:
        case DOLPHIN2:
        case TOUGHGAL:
        case TAMPON:
        case XXXSTACY:
        case 4946:
        case 4947:
        case 693:
        case 2254:
        case 4560:
        case 4561:
        case 4562:
        case 4498:
        case 4957:
            if (lockout) {
                t->xrepeat = t->yrepeat = 0;
                continue;
            }
        }

        if (t->statnum == 99)
            continue;
        if (s->statnum != 1 && s->picnum == APLAYER && ps[s->yvel].newowner == -1 &&
            s->owner >= 0) {
            t->x -= mulscale16(65536UL - smoothratio, ps[s->yvel].posx - ps[s->yvel].oposx);
            t->y -= mulscale16(65536UL - smoothratio, ps[s->yvel].posy - ps[s->yvel].oposy);
            t->z =
                ps[s->yvel].oposz + mulscale16(smoothratio, ps[s->yvel].posz - ps[s->yvel].oposz);
            t->z += (40 << 8);
        } else if ((s->statnum == 0 && s->picnum != CRANEPOLE) || s->statnum == 10 ||
                   s->statnum == 6 || s->statnum == 4 || s->statnum == 5 || s->statnum == 1) {
            t->x -= mulscale16(65536UL - smoothratio, s->x - hittype[i].bposx);
            t->y -= mulscale16(65536UL - smoothratio, s->y - hittype[i].bposy);
            t->z -= mulscale16(65536UL - smoothratio, s->z - hittype[i].bposz);
        }

        sect = s->sectnum;
        t1 = T2;
        t3 = T4;
        t4 = T5;

        switch (s->picnum) {
        case DUKELYINGDEAD:
            t->z += (24 << 8);
            break;
        case BLOODPOOL:
        case FOOTPRINTS:
        case FOOTPRINTS2:
        case FOOTPRINTS3:
        case FOOTPRINTS4:
            if (t->pal == 6)
                t->shade = -127;
        case PUKE:
        case MONEY:
        case MONEY + 1:
        case MAIL:
        case MAIL + 1:
        case PAPER:
        case PAPER + 1:
            if (lockout && s->pal == 2) {
                t->xrepeat = t->yrepeat = 0;
                continue;
            }
            break;
        case TRIPBOMB:
            continue;
        case FORCESPHERE:
            if (t->statnum == 5) {
                short sqa, sqb;

                sqa = getangle(sprite[s->owner].x - ps[screenpeek].posx,
                               sprite[s->owner].y - ps[screenpeek].posy);
                sqb = getangle(sprite[s->owner].x - t->x, sprite[s->owner].y - t->y);

                if (klabs(getincangle(sqa, sqb)) > 512)
                    if (ldist(&sprite[s->owner], t) <
                        ldist(&sprite[ps[screenpeek].i], &sprite[s->owner]))
                        t->xrepeat = t->yrepeat = 0;
            }
            continue;
        case BURNING:
        case BURNING2:
            if (sprite[s->owner].statnum == 10) {
                if (display_mirror == 0 && sprite[s->owner].yvel == screenpeek &&
                    ps[sprite[s->owner].yvel].over_shoulder_on == 0)
                    t->xrepeat = 0;
                else {
                    t->ang = getangle(x - t->x, y - t->y);
                    t->x = sprite[s->owner].x;
                    t->y = sprite[s->owner].y;
                    t->x += sintable[(t->ang + 512) & 2047] >> 10;
                    t->y += sintable[t->ang & 2047] >> 10;
                }
            }
            break;

        case ATOMICHEALTH:
            t->z -= (4 << 8);
            break;
        case CRYSTALAMMO:
            t->shade = (sintable[(totalclock << 4) & 2047] >> 10);
            continue;
        case VIEWSCREEN:
        case VIEWSCREEN2:
            if (camsprite >= 0 && hittype[OW].temp_data[0] == 1) {
                t->picnum = STATIC;
                t->cstat |= (rand() & 12);
                t->xrepeat += 8;
                t->yrepeat += 8;
            }
            break;

        case SHRINKSPARK:
            t->picnum = SHRINKSPARK + ((totalclock >> 4) & 3);
            break;
        case GROWSPARK:
            t->picnum = GROWSPARK + ((totalclock >> 4) & 3);
            break;
        case RPG:
            k = getangle(s->x - x, s->y - y);
            k = (((s->ang + 3072 + 128 - k) & 2047) / 170);
            if (k > 6) {
                k = 12 - k;
                t->cstat |= 4;
            } else
                t->cstat &= ~4;
            t->picnum = RPG + k;
            break;

        case RECON:

            k = getangle(s->x - x, s->y - y);
            /* Both original states use the same view calculation. */
            if (T1 < 4)
                k = (((s->ang + 3072 + 128 - k) & 2047) / 170);
            else
                k = (((s->ang + 3072 + 128 - k) & 2047) / 170);

            if (k > 6) {
                k = 12 - k;
                t->cstat |= 4;
            } else
                t->cstat &= ~4;

            if (klabs(t3) > 64)
                k += 7;
            t->picnum = RECON + k;

            break;

        case APLAYER:

            p = s->yvel;

            if (t->pal == 1)
                t->z -= (18 << 8);

            if (ps[p].over_shoulder_on > 0 && ps[p].newowner < 0) {
                t->cstat |= 2;
                if (screenpeek == myconnectindex && numplayers >= 2) {
                    t->x = omyx + mulscale16((long)(myx - omyx), smoothratio);
                    t->y = omyy + mulscale16((long)(myy - omyy), smoothratio);
                    t->z = omyz + mulscale16((long)(myz - omyz), smoothratio) + (40 << 8);
                    t->ang = omyang + mulscale16((long)(((myang + 1024 - omyang) & 2047) - 1024),
                                                 smoothratio);
                    t->sectnum = mycursectnum;
                }
            }

            if ((display_mirror == 1 || screenpeek != p || s->owner == -1) && multimode > 1 &&
                showweapons && sprite[ps[p].i].extra > 0 && ps[p].curr_weapon > 0) {
                memcpy((spritetype *)&tsprite[spritesortcnt], (spritetype *)t, sizeof(spritetype));

                tsprite[spritesortcnt].statnum = 99;

                tsprite[spritesortcnt].yrepeat = (t->yrepeat >> 3);
                if (t->yrepeat < 4)
                    t->yrepeat = 4;

                tsprite[spritesortcnt].shade = t->shade;
                tsprite[spritesortcnt].cstat = 0;

                /* Separate cases preserve the compiler's shared stores
                 * for update weapon pairs. Keep the copied tile by default. */
                switch (ps[p].curr_weapon) {
#ifdef GAME_UPDATE
                case 4:
                    tsprite[spritesortcnt].picnum = 632;
                    break;
                case 1:
                    tsprite[spritesortcnt].picnum = 630;
                    break;
                case 2:
                    tsprite[spritesortcnt].picnum = 630;
                    break;
                case 5:
                    tsprite[spritesortcnt].picnum = 633;
                    break;
                case 6:
                    tsprite[spritesortcnt].picnum = 633;
                    break;
                case 3:
                    tsprite[spritesortcnt].picnum = 631;
                    break;
                case 7:
                    tsprite[spritesortcnt].picnum = 634;
                    break;
                case 8:
                    tsprite[spritesortcnt].picnum = 634;
                    break;
#else
                case 3:
                    tsprite[spritesortcnt].picnum = 632;
                    break;
                case 1:
                    tsprite[spritesortcnt].picnum = 630;
                    break;
                case 4:
                    tsprite[spritesortcnt].picnum = 633;
                    break;
                case 2:
                    tsprite[spritesortcnt].picnum = 631;
                    break;
                case 5:
                    tsprite[spritesortcnt].picnum = 634;
                    break;
#endif
                }

                if (s->owner >= 0)
                    tsprite[spritesortcnt].z = ps[p].posz - (12 << 8);
                else
                    tsprite[spritesortcnt].z = s->z - (51 << 8);
                if (ps[p].curr_weapon == HANDBOMB_WEAPON) {
                    tsprite[spritesortcnt].xrepeat = 10;
                    tsprite[spritesortcnt].yrepeat = 10;
                } else {
                    tsprite[spritesortcnt].xrepeat = 16;
                    tsprite[spritesortcnt].yrepeat = 16;
                }
                tsprite[spritesortcnt].pal = 0;
                spritesortcnt++;
            }

            if (s->owner == -1) {
                k = (((s->ang + 3072 + 128 - a) & 2047) >> 8) & 7;
                if (k > 4) {
                    k = 8 - k;
                    t->cstat |= 4;
                } else
                    t->cstat &= ~4;

                if (sector[t->sectnum].lotag == 2)
                    k += 1795 - APLAYER;
                else if ((hittype[i].floorz - s->z) > (64 << 8))
                    k += 60;

                t->picnum += k;
                t->pal = ps[p].palookup;

                goto PALONLY;
            }

            if (ps[p].on_crane == -1 && (sector[s->sectnum].lotag & 0x7ff) != 1) {
                l = s->z - hittype[ps[p].i].floorz + (3 << 8);
                if (l > 1024 && s->yrepeat > 32 && s->extra > 0)
                    s->yoffset = (signed char)(l / (s->yrepeat << 2));
                else
                    s->yoffset = 0;
            }

            if (ps[p].newowner > -1) {
                t4 = *(actorscrptr[APLAYER] + 1);
                t3 = 0;
                t1 = *(actorscrptr[APLAYER] + 2);
            }

            if (camerasprite == -1 && ps[p].newowner == -1)
                if (s->owner >= 0 && display_mirror == 0 && ps[p].over_shoulder_on == 0)
                    if (multimode < 2 || (multimode > 1 && p == screenpeek)) {
                        t->owner = -1;
                        t->xrepeat = t->yrepeat = 0;
                        continue;
                    }

        PALONLY:

            if (sector[sect].floorpal)
                t->pal = sector[sect].floorpal;

            if (s->owner == -1)
                continue;

            if (t->z > hittype[i].floorz && t->xrepeat < 32)
                t->z = hittype[i].floorz;

            break;

        case JIBS1:
        case JIBS2:
        case JIBS3:
        case JIBS4:
        case JIBS5:
        case JIBS6:
        case HEADJIB1:
        case LEGJIB1:
        case ARMJIB1:
        case LIZMANHEAD1:
        case LIZMANARM1:
        case LIZMANLEG1:
        case DUKELEG:
        case DUKEGUN:
        case DUKETORSO:
            if (lockout) {
                t->xrepeat = t->yrepeat = 0;
                continue;
            }
            if (t->pal == 6)
                t->shade = -120;

            /* Fall through. */
        case SCRAP1:
        case SCRAP2:
        case SCRAP3:
        case SCRAP4:
        case SCRAP5:
        case SCRAP6:
        case SCRAP6 + 1:
        case SCRAP6 + 2:
        case SCRAP6 + 3:
        case SCRAP6 + 4:
        case SCRAP6 + 5:
        case SCRAP6 + 6:
        case SCRAP6 + 7:

            if (hittype[i].picnum == BLIMP && t->picnum == SCRAP1 && s->yvel >= 0)
                t->picnum = s->yvel;
            else
                t->picnum += T1;
            t->shade -= 6;

            if (sector[sect].floorpal)
                t->pal = sector[sect].floorpal;
            break;

        case WATERBUBBLE:
            if (sector[t->sectnum].floorpicnum == FLOORSLIME) {
                t->pal = 7;
                break;
            }
        default:

            if (sector[sect].floorpal)
                t->pal = sector[sect].floorpal;
            break;
        }

        /* Actor actions provide a frame base and a view count. */
        if (actorscrptr[s->picnum]) {
            if (t4) {
                l = *(long *)(t4 + 8UL);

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
                    k = getangle(s->x - x, s->y - y);
                    k = (((s->ang + 3072 + 128 - k) & 2047) >> 8) & 7;
                    if (k > 4) {
                        k = 8 - k;
                        t->cstat |= 4;
                    } else
                        t->cstat &= ~4;
                    break;
                case 7:
                    k = getangle(s->x - x, s->y - y);
                    k = (((s->ang + 3072 + 128 - k) & 2047) / 170);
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
                    k = 0;
                    break;
                }

                t->picnum += k + (*(long *)t4) + l * t3;

                if (l > 0)
                    while (tilesizx[t->picnum] == 0 && t->picnum > 0)
                        t->picnum -= l;

                if (hittype[i].dispicnum >= 0)
                    hittype[i].dispicnum = t->picnum;
            } else if (display_mirror == 1)
                t->cstat |= 4;
        }

        /* Shadow copies reserve the final two sorted slots. */
        if (s->statnum == 13 || badguy(s) || (s->picnum == APLAYER && s->owner >= 0))
            if (t->statnum != 99 && s->picnum != EXPLOSION2 && s->picnum != HANGLIGHT &&
                s->picnum != DOMELITE)
                if (s->picnum != HOTMEAT) {
                    if (hittype[i].dispicnum < 0) {
                        hittype[i].dispicnum++;
                        continue;
                    } else if (shadows && spritesortcnt < (MAXSPRITESONSCREEN - 2)) {
                        /* Retain the original repeat round trips. */
                        long daz, xrep, yrep;

                        if ((sector[sect].lotag & 0xff) > 2 || s->statnum == 4 || s->statnum == 5 ||
                            s->picnum == DRONE || s->picnum == COMMANDER)
                            daz = sector[sect].floorz;
                        else
                            daz = hittype[i].floorz;

                        if ((s->z - daz) < (8 << 8))
                            if (ps[screenpeek].posz < daz) {
                                memcpy((spritetype *)&tsprite[spritesortcnt], (spritetype *)t,
                                       sizeof(spritetype));

                                tsprite[spritesortcnt].statnum = 99;

                                tsprite[spritesortcnt].yrepeat = (t->yrepeat >> 3);
                                if (t->yrepeat < 4)
                                    t->yrepeat = 4;

                                tsprite[spritesortcnt].shade = 127;
                                tsprite[spritesortcnt].cstat |= 2;

                                tsprite[spritesortcnt].z = daz;
                                xrep = tsprite[spritesortcnt].xrepeat;
                                tsprite[spritesortcnt].xrepeat = xrep;
                                tsprite[spritesortcnt].pal = 4;

                                yrep = tsprite[spritesortcnt].yrepeat;
                                tsprite[spritesortcnt].yrepeat = yrep;
                                spritesortcnt++;
                            }
                    }

                    if (ps[screenpeek].heat_amount > 0 && ps[screenpeek].heat_on) {
                        t->pal = 6;
                        t->shade = 0;
                    }
                }

        switch (s->picnum) {
        case 637:
        case RPG:
            if (t->picnum == EXPLOSION2) {
                ps[screenpeek].visibility = -127;
                lastvisinc = totalclock + 32UL;
                restorepalette = 1;
            }
            t->shade = -127;
            break;
        case FIRE:
        case FIRE2:
        case BURNING:
        case BURNING2:
            if (sprite[s->owner].picnum != TREE1 && sprite[s->owner].picnum != TREE2)
                t->z = sector[t->sectnum].floorz;
            t->shade = -127;
            break;
        case COOLEXPLOSION1:
            t->shade = -127;
            t->picnum += (s->shade >> 1);
            break;
        case PLAYERONWATER:

            k = (((t->ang + 3072 + 128 - a) & 2047) >> 8) & 7;
            if (k > 4) {
                k = 8 - k;
                t->cstat |= 4;
            } else
                t->cstat &= ~4;

            t->picnum = s->picnum + k + ((T1 < 4) * 5);
            t->shade = sprite[s->owner].shade;

            break;

        case WATERSPLASH2:
            t->picnum = WATERSPLASH2 + t1;
            break;
        case REACTOR2:
            t->picnum = s->picnum + T3;
            break;
        case SHELL:
            t->picnum = s->picnum + (T1 & 1);
            /* Fall through. */
        case SHOTGUNSHELL:
            t->cstat |= 12;
            if (T1 > 1)
                t->cstat &= ~4;
            if (T1 > 2)
                t->cstat &= ~12;
            break;
        case FRAMEEFFECT1:
            if (s->owner >= 0 && sprite[s->owner].statnum < MAXSTATUS) {
                if (sprite[s->owner].picnum == APLAYER)
                    if (camerasprite == -1)
                        if (screenpeek == sprite[s->owner].yvel && display_mirror == 0) {
                            t->owner = -1;
                            break;
                        }
                if ((sprite[s->owner].cstat & 32768) == 0) {
                    t->picnum = hittype[s->owner].dispicnum;
                    t->pal = sprite[s->owner].pal;
                    t->shade = sprite[s->owner].shade;
                    t->ang = sprite[s->owner].ang;
                    t->cstat = 2 | sprite[s->owner].cstat;
                }
            }
            break;

        case CAMERA1:
        case RAT:
            k = (((t->ang + 3072 + 128 - a) & 2047) >> 8) & 7;
            if (k > 4) {
                k = 8 - k;
                t->cstat |= 4;
            } else
                t->cstat &= ~4;
            t->picnum = s->picnum + k;
            break;
        }

        hittype[i].dispicnum = t->picnum;
        if (sector[t->sectnum].floorpicnum == MIRROR)
            t->xrepeat = t->yrepeat = 0;
    }
}
