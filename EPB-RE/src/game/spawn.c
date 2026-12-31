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

/* EPB adaptation of GAME.C sprite initialization. The names of inherited
 * cases identify the original dispatch paths. */
#include "actors.h"
#include "actabs.h"

#define SUBWAY 75
#define PHEIGHT (38 << 8)
#define MAXSPRITES 4096
#define MAXSTATUS 1024
#define CLIPMASK0 0x10001
#define TRAND krand()

/* The map-spawned WATERDRIP path can inspect the record before
 * sprite[0]. Compute its flat DOS address before accessing a field. */
#define SOURCE(index) ((spritetype *)((unsigned long)sprite + (index) * 44L))

/* Shorthand for the current slot and its six actor-script variables. */
#define PN sprite[slot].picnum
#define SECT sprite[slot].sectnum
#define SS sprite[slot].shade
#define OW sprite[slot].owner
#define CS sprite[slot].cstat
#define SH sprite[slot].extra
#define SLT sprite[slot].lotag
#define SHT sprite[slot].hitag
#define SX sprite[slot].x
#define SY sprite[slot].y
#define SZ sprite[slot].z
#define T1 hittype[slot].temp_data[0]
#define T2 hittype[slot].temp_data[1]
#define T3 hittype[slot].temp_data[2]
#define T4 hittype[slot].temp_data[3]
#define T5 hittype[slot].temp_data[4]
#define T6 hittype[slot].temp_data[5]

extern long *actorscrptr[], impact_damage, tempwallptr, recstat, multimode, coop, monsters_off,
    player_skill;
extern unsigned char actortype[], camerashitable, lasermode;
extern short myconnectindex, connecthead, numplayers;
extern char lonely_effector[], moving_overflow[], missing_subway[], tempbuf[];
extern void gameexit(char *);
extern int sprintf(char *, const char *, ...);
extern char wallswitchcheck(short);
extern long FindDistance2D(long, long);
extern short badguy(spritetype *), callsound(short, short);
extern int changespritestat(short, short);
extern void check_fta_sounds(short), getglobalz(short), insertspriteq(short);
extern long getflorzofslope(short, long, long), getceilzofslope(short, long, long);
extern int nextsectorneighborz(int, long, int, int);
extern void setinterpolation(long *), setsectinterpolate(short), updatesector(long, long, short *);
extern long labs(long);

#define SECTOREFFECTOR 1
#define ACTIVATOR 2
#define TOUCHPLATE 3
#define ACTIVATORLOCKED 4
#define MUSICANDSFX 5
#define LOCATORS 6
#define MASTERSWITCH 8
#define RESPAWN 9
#define FIRSTGUNSPRITE 21
#define CHAINGUNSPRITE 22
#define RPGSPRITE 23
#define FREEZESPRITE 24
#define SHRINKERSPRITE 25
#define HEAVYHBOMB 26
#define TRIPBOMBSPRITE 27
#define SHOTGUNSPRITE 28
#define DEVISTATORSPRITE 29
#define FREEZEAMMO 37
#define AMMO 40
#define BATTERYAMMO 41
#define DEVISTATORAMMO 42
#define RPGAMMO 44
#define GROWAMMO 45
#define CRYSTALAMMO 46
#define HBOMBAMMO 47
#define AMMOLOTS 48
#define SHOTGUNAMMO 49
#define COLA 51
#define SIXPAK 52
#define FIRSTAID 53
#define SHIELD 54
#define STEROIDS 55
#define AIRTANK 56
#define JETPACK 57
#define HEATSENSOR 59
#define ACCESSCARD 60
#define BOOTS 61
#define ATOMICHEALTH 100
#define ACCESSSWITCH 130
#define NUKEBUTTON 142
#define DOORSHOCK 160
#define ACCESSSWITCH2 170
#define FLOORSLIME 200
#define MASKWALL9 255
#define MASKWALL1 285
#define PANNEL1 342
#define PANNEL2 343
#define MASKWALL10 387
#define MASKWALL11 391
#define FANSPRITE 407
#define VIEWSCREEN2 499
#define VIEWSCREEN 502
#define MASKWALL5 514
#define SATELITE 516
#define FUELPOD 517
#define APLAYER 532
#define CRACK1 546
#define CRACK2 547
#define CRACK3 548
#define CRACK4 549
#define FOOTPRINTS 550
#define DOMELITE 551
#define CAMERAPOLE 554
#define CHAIR1 556
#define CHAIR2 557
#define WATERFOUNTAIN 563
#define FEMMAG1 568
#define FEMMAG2 577
#define REACTOR2 578
#define GRATE1 595
#define SOLARPANNEL 602
#define NAKED1 603
#define ANTENNA 607
#define MASKWALL12 609
#define PIPE2 616
#define PIPE3 618
#define PIPE1 619
#define CAMERA1 621
#define BOLT1 634
#define WATERDRIP 660
#define WATERBUBBLE 661
#define WATERBUBBLEMAKER 662
#define VACUUM 669
#define FOOTPRINTS2 672
#define FOOTPRINTS3 673
#define FOOTPRINTS4 674
#define EGG 675
#define SCALE 678
#define CHAIR3 680
#define CAMERALIGHT 685
#define MOVIECAMERA 686
#define IVUNIT 689
#define POT1 694
#define POT2 695
#define POT3 697
#define WAITTOBESEATED 716
#define STATUE 753
#define MIKE 762
#define VASE 765
#define SUSHIPLATE1 768
#define SUSHIPLATE2 769
#define SUSHIPLATE3 774
#define SUSHIPLATE4 779
#define SUSHIPLATE5 792
#define MASKWALL13 830
#define STRIPEBALL 901
#define QUEBALL 902
#define TREE1 908
#define TREE2 910
#define CACTUS 911
#define MASKWALL2 913
#define MASKWALL3 914
#define MASKWALL4 915
#define TOILETWATER 921
#define NEON1 925
#define NEON2 926
#define CACTUSBROKE 939
#define BOUNCEMINE 940
#define BOX 951
#define BULLETHOLE 952
#define BOTTLE1 954
#define BOTTLE2 955
#define BOTTLE3 956
#define BOTTLE4 957
#define OCEANSPRITE1 971
#define OCEANSPRITE2 972
#define OCEANSPRITE3 973
#define OCEANSPRITE4 974
#define OCEANSPRITE5 975
#define GENERICPOLE 977
#define CONE 978
#define HANGLIGHT 979
#define HYDRENT 981
#define MASKWALL14 988
#define TIRE 990
#define PIPE5 994
#define PIPE6 995
#define PIPE4 996
#define NEON3 1007
#define NEON4 1008
#define NEON5 1009
#define BOTTLE5 1012
#define BOTTLE6 1013
#define BOTTLE8 1014
#define SPOTLITE 1020
#define MASKWALL15 1024
#define BOTTLE7 1025
#define NEON6 1046
#define MASKWALL6 1059
#define PLUG 1069
#define REACTOR 1088
#define MASKWALL8 1124
#define BOTTLE10 1157
#define BOTTLE11 1158
#define BOTTLE12 1159
#define BOTTLE13 1160
#define BOTTLE14 1161
#define BOTTLE15 1162
#define BOTTLE16 1163
#define BOTTLE17 1164
#define BOTTLE18 1165
#define BOTTLE19 1166
#define MASKWALL7 1174
#define CRANEPOLE 1221
#define CRANE 1222
#define BLOODPOOL 1226
#define MONEY 1233
#define TRANSPORTERBEAM 1261
#define RAT 1267
#define TRASH 1272
#define PODFEM1 1294
#define FEM1 1312
#define FEM2 1317
#define FEM3 1321
#define FEM5 1323
#define BLOODYPOLE 1324
#define FEM4 1325
#define FEM6 1334
#define FEM8 1336
#define HELECOPT 1346
#define HOLODUKE 1348
#define MONK 1352
#define SPACEMARINE 1353
#define LUKE 1354
#define INDY 1355
#define FETUS 1358
#define FETUSBROKE 1359
#define COOLEXPLOSION1 1360
#define WATERSPLASH2 1380
#define FEM7 1395
#define PLAYERONWATER 1420
#define DUKELYINGDEAD 1518
#define DUKETORSO 1520
#define DUKEGUN 1528
#define DUKELEG 1536
#define SHARK 1550
#define BLOOD 1620
#define TRANSPORTERSTAR 1630
#define TONGUE 1647
#define SHRINKEREXPLOSION 1656
#define LIZTROOP 1680
#define LIZTROOPRUNNING 1681
#define LIZTROOPSTAYPUT 1682
#define LIZTROOPSHOOT 1715
#define LIZTROOPJETPACK 1725
#define LIZTROOPONTOILET 1741
#define LIZTROOPJUSTSIT 1742
#define LIZTROOPDUCKING 1744
#define HEADJIB1 1768
#define ARMJIB1 1772
#define LEGJIB1 1776
#define OCTABRAIN 1820
#define OCTABRAINSTAYPUT 1821
#define DRONE 1880
#define COMMANDER 1920
#define COMMANDERSTAYPUT 1921
#define RECON 1960
#define PIGCOP 2000
#define PIGCOPSTAYPUT 2001
#define PIGCOPDIVE 2045
#define LIZMAN 2120
#define LIZMANSTAYPUT 2121
#define LIZMANSPITTING 2150
#define LIZMANFEEDING 2160
#define LIZMANJUMP 2165
#define FECES 2200
#define LIZMANHEAD1 2201
#define LIZMANARM1 2205
#define LIZMANLEG1 2209
#define EXPLOSION2BOT 2219
#define JIBS1 2245
#define JIBS2 2250
#define JIBS3 2255
#define JIBS4 2260
#define JIBS5 2265
#define BURNING 2270
#define JIBS6 2286
#define BLOODSPLAT1 2296
#define BLOODSPLAT3 2297
#define BLOODSPLAT2 2298
#define BLOODSPLAT4 2299
#define OOZ 2300
#define OOZ2 2309
#define BURNING2 2310
#define SMALLSMOKE 2329
#define FLOORFLAME 2333
#define ROTATEGUN 2360
#define GREENSLIME 2370
#define WATERDRIPSPLASH 2380
#define ORGANTIC 2420
#define DUKECAR 2491
#define SHELL 2533
#define SHOTGUNSHELL 2535
#define LASERLINE 2567
#define FORCESPHERE 2590
#define BOSS1 2630
#define BOSS1STAYPUT 2631
#define BOSS2 2710
#define BOSS3 2760
#define RESPAWNMARKERRED 3190
#define BLIMP 3400
#define FEM9 3450
#define FRAMEEFFECT1 4095
#define TARGET 4359
#define DUCK 4361
#define PUKE 4389
#define SPEAKER 4397
#define MAIL 4410
#define TRIPODCAMERA 4444
#define PAPER 4460
#define LETTER 4502
#define SIDEBOLT1 4525
#define BOSS4 4740
#define BOSS4STAYPUT 4741
#define FEM10 4864
#define TOUGHGAL 4866
#define NATURALLIGHTNING 4890
#define WEATHERWARN 4893
#define DUKETAG 4900
#define SIGN1 4909
#define SIGN2 4912
#define JURYGUY 4943

/* For a map sprite pn is the slot itself. A nonnegative source j means
 * pn is the child tile and EGS allocates the slot before this dispatch. */
short spawn(short j, short pn)
{
    short slot, s, startwall, endwall, sect, closest;
    long x, y, d;
    spritetype *sp;

    if (j >= 0) {
        slot = EGS(sprite[j].sectnum, sprite[j].x, sprite[j].y, sprite[j].z, pn, 0, 0, 0, 0, 0, 0,
                   j, 0);
        hittype[slot].picnum = sprite[j].picnum;
    } else {
        slot = pn;

        hittype[slot].picnum = PN;
        hittype[slot].timetosleep = 0;
        hittype[slot].extra = -1;

        hittype[slot].bposx = SX;
        hittype[slot].bposy = SY;
        hittype[slot].bposz = SZ;

        OW = hittype[slot].owner = slot;
        hittype[slot].cgg = 0;
        hittype[slot].movflag = 0;
        hittype[slot].tempang = 0;
        hittype[slot].dispicnum = 0;
        hittype[slot].floorz = sector[SECT].floorz;
        hittype[slot].ceilingz = sector[SECT].ceilingz;

        hittype[slot].lastvx = 0;
        hittype[slot].lastvy = 0;
        hittype[slot].actorstayput = -1;

        T1 = T2 = T3 = T4 = T5 = T6 = 0;

        /* Wall switches and tagged breakables can finish before the
         * actor script and the tile dispatch below. */
        if (PN != SPEAKER && PN != LETTER && PN != DUCK && PN != TARGET && PN != TRIPBOMB &&
            PN != VIEWSCREEN && PN != VIEWSCREEN2 && (CS & 48))
            if (!(PN >= CRACK1 && PN <= CRACK4)) {
                if (SS == 127)
                    return slot;
                if (wallswitchcheck(slot) == 1 && (CS & 16)) {
                    if (PN != ACCESSSWITCH && PN != ACCESSSWITCH2 && sprite[slot].pal) {
                        if ((multimode < 2) || (multimode > 1 && coop == 1)) {
                            sprite[slot].xrepeat = sprite[slot].yrepeat = 0;
                            sprite[slot].cstat = SLT = SHT = 0;
                            return slot;
                        }
                    }
                    CS |= 257;
                    if (sprite[slot].pal && PN != ACCESSSWITCH && PN != ACCESSSWITCH2)
                        sprite[slot].pal = 0;
                    return slot;
                }

                if (SHT) {
                    changespritestat(slot, 12);
                    CS |= 257;
                    SH = impact_damage;
                    return slot;
                }
            }

        s = PN;

        if (CS & 1)
            CS |= 256;

        if (actorscrptr[s]) {
            SH = *(actorscrptr[s]);
            T5 = *(actorscrptr[s] + 1);
            T2 = *(actorscrptr[s] + 2);
            if (*(actorscrptr[s] + 3) && SHT == 0)
                SHT = *(actorscrptr[s] + 3);
        } else
            T2 = T5 = 0;
    }

    sp = &sprite[slot];
    sect = sp->sectnum;

    switch (sp->picnum) {
    default:

        if (actorscrptr[sp->picnum]) {
            if (j == -1 && sp->lotag > player_skill) {

                sp->xrepeat = sp->yrepeat = 0;
                changespritestat(slot, 5);
                break;
            }

            if (sp->xrepeat == 0 || sp->yrepeat == 0)
                sp->xrepeat = sp->yrepeat = 1;

            if (actortype[sp->picnum] & 3) {
                if (monsters_off == 1) {
                    sp->xrepeat = sp->yrepeat = 0;
                    changespritestat(slot, 5);
                    break;
                }

                makeitfall(slot);

                if (actortype[sp->picnum] & 2)
                    hittype[slot].actorstayput = sp->sectnum;

                ps[myconnectindex].max_actors_killed++;
                sp->clipdist = 80;
                if (j >= 0) {
                    if (sprite[j].picnum == RESPAWN)
                        hittype[slot].tempang = sprite[slot].pal = sprite[j].pal;
                    changespritestat(slot, 1);
                } else
                    changespritestat(slot, 2);
            } else {
                sp->clipdist = 40;
                sp->owner = slot;
                changespritestat(slot, 1);
            }

            hittype[slot].timetosleep = 0;

            if (j >= 0)
                sp->ang = sprite[j].ang;
        }
        break;

    case WATERSPLASH2:
        if (j >= 0) {
            setsprite(slot, sprite[j].x, sprite[j].y, sprite[j].z);
            sp->xrepeat = sp->yrepeat = 8 + (TRAND & 7);
        } else
            sp->xrepeat = sp->yrepeat = 16 + (TRAND & 15);

        sp->shade = -16;
        sp->cstat |= 128;
        if (j >= 0) {
            if (sector[sprite[j].sectnum].lotag == 2) {
                sp->z = getceilzofslope(SECT, SX, SY) + (16ul << 8);
                sp->cstat |= 8;
            } else if (sector[sprite[j].sectnum].lotag == 1)
                sp->z = getflorzofslope(SECT, SX, SY);
        }

        if (sector[sect].floorpicnum == FLOORSLIME || sector[sect].ceilingpicnum == FLOORSLIME)
            sp->pal = 7;
    /* The splash, lights and buttons all use the debris list below. */
    case NEON1:
    case NEON2:
    case NEON3:
    case NEON4:
    case NEON5:
    case NEON6:
    case DOMELITE:
        if (sp->picnum != WATERSPLASH2)
            sp->cstat |= 257;
    case NUKEBUTTON:
        if (sp->picnum == DOMELITE)
            sp->cstat |= 257;
    case JIBS1:
    case JIBS2:
    case JIBS3:
    case JIBS4:
    case JIBS5:
    case JIBS6:
    case HEADJIB1:
    case ARMJIB1:
    case LEGJIB1:
    case LIZMANHEAD1:
    case LIZMANARM1:
    case LIZMANLEG1:
    case DUKETORSO:
    case DUKEGUN:
    case DUKELEG:
        changespritestat(slot, 5);
        break;
    case TONGUE:
        if (j >= 0)
            sp->ang = sprite[j].ang;
        sp->z -= 38ul << 8;
        sp->zvel = 256 - (TRAND & 511);
        sp->xvel = 64 - (TRAND & 127);
        changespritestat(slot, 4);
        break;
    case NATURALLIGHTNING:
        sp->cstat &= ~257;
        sp->cstat |= 32768;
        break;
    case TRANSPORTERSTAR:
    case TRANSPORTERBEAM:
        if (j == -1)
            break;
        if (sp->picnum == TRANSPORTERBEAM) {
            sp->xrepeat = 31;
            sp->yrepeat = 1;
            sp->z = sector[sprite[j].sectnum].floorz - (40ul << 8);
        } else {
            if (sprite[j].statnum == 4) {
                sp->xrepeat = 8;
                sp->yrepeat = 8;
            } else {
                sp->xrepeat = 48;
                sp->yrepeat = 64;
                if (sprite[j].statnum == 10 || badguy(&sprite[j]))
                    sp->z -= (32ul << 8);
            }
        }

        sp->shade = -127;
        sp->cstat = 128 | 2;
        sp->ang = sprite[j].ang;

        sp->xvel = 128;
        changespritestat(slot, 5);
        ssp(slot, CLIPMASK0);
        setsprite(slot, sp->x, sp->y, sp->z);
        break;

    case FRAMEEFFECT1:
        if (j >= 0) {
            sp->xrepeat = sprite[j].xrepeat;
            sp->yrepeat = sprite[j].yrepeat;
            T2 = sprite[j].picnum;
        } else
            sp->xrepeat = sp->yrepeat = 0;

        changespritestat(slot, 5);

        break;

    case LASERLINE:
        sp->yrepeat = 6;
        sp->xrepeat = 32;

        if (lasermode == 1)
            sp->cstat = 16 + 2;
        else if (lasermode == 0 || lasermode == 2)
            sp->cstat = 16;
        else {
            sp->xrepeat = 0;
            sp->yrepeat = 0;
        }

        if (j >= 0)
            sp->ang = hittype[j].temp_data[5] + 512;
        changespritestat(slot, 5);
        break;

    case FORCESPHERE:
        if (j == -1) {
            sp->cstat = (short)32768;
            changespritestat(slot, 2);
        } else {
            sp->xrepeat = sp->yrepeat = 1;
            changespritestat(slot, 5);
        }
        break;

    case BLOOD:
        sp->xrepeat = sp->yrepeat = 16;
        sp->z -= (26ul << 8);
        if (j >= 0 && sprite[j].pal == 6)
            sp->pal = 6;
        changespritestat(slot, 5);
        break;
    case BLOODPOOL:
    case PUKE: {
        short s1;
        s1 = sp->sectnum;

        updatesector(sp->x + 108ul, sp->y + 108ul, &s1);
        if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
            updatesector(sp->x - 108ul, sp->y - 108ul, &s1);
            if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
                updatesector(sp->x + 108ul, sp->y - 108ul, &s1);
                if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
                    updatesector(sp->x - 108ul, sp->y + 108ul, &s1);
                    if (s1 >= 0 && sector[s1].floorz != sector[sp->sectnum].floorz) {
                        sp->xrepeat = sp->yrepeat = 0;
                        changespritestat(slot, 5);
                        break;
                    }
                } else {
                    sp->xrepeat = sp->yrepeat = 0;
                    changespritestat(slot, 5);
                    break;
                }
            } else {
                sp->xrepeat = sp->yrepeat = 0;
                changespritestat(slot, 5);
                break;
            }
        } else {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }
    }

        if (sector[SECT].lotag == 1) {
            changespritestat(slot, 5);
            break;
        }

        if (j >= 0 && sp->picnum != PUKE) {
            if (sprite[j].pal == 1)
                sp->pal = 1;
            else if (sprite[j].pal != 6 && sprite[j].picnum != NUKEBARREL &&
                     sprite[j].picnum != TIRE) {
                if (sprite[j].picnum == FECES)
                    sp->pal = 7;
                else
                    sp->pal = 2;
            } else
                sp->pal = 0;

            if (sprite[j].picnum == TIRE)
                sp->shade = 127;
        }
        sp->cstat |= 32;
    case FECES:
        if (j >= 0)
            sp->xrepeat = sp->yrepeat = 1;
        changespritestat(slot, 5);
        break;

    case BLOODSPLAT1:
    case BLOODSPLAT2:
    case BLOODSPLAT3:
    case BLOODSPLAT4:
        sp->cstat |= 16;
        sp->xrepeat = 7 + (TRAND & 7);
        sp->yrepeat = 7 + (TRAND & 7);
        sp->z -= (16ul << 8);
        if (j >= 0 && sprite[j].pal == 6)
            sp->pal = 6;
        insertspriteq(slot);
        changespritestat(slot, 5);
        break;

    case TRIPBOMB:
        if (sp->lotag > player_skill) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }

        sp->xrepeat = 4;
        sp->yrepeat = 5;

        sp->owner = slot;
        sp->hitag = slot;

        sp->xvel = 16;
        ssp(slot, CLIPMASK0);
        hittype[slot].temp_data[0] = 17;
        hittype[slot].temp_data[2] = 0;
        hittype[slot].temp_data[5] = sp->ang;

    case SPACEMARINE:
        if (sp->picnum == SPACEMARINE) {
            sp->extra = 20;
            sp->cstat |= 257;
        }
        changespritestat(slot, 2);
        break;

    case HYDRENT:
    case PANNEL1:
    case PANNEL2:
    case SATELITE:
    case FUELPOD:
    case SOLARPANNEL:
    case ANTENNA:
    case GRATE1:
    case CHAIR1:
    case CHAIR2:
    case CHAIR3:
    case BOTTLE1:
    case BOTTLE2:
    case BOTTLE3:
    case BOTTLE4:
    case BOTTLE5:
    case BOTTLE6:
    case BOTTLE7:
    case BOTTLE8:
    case BOTTLE10:
    case BOTTLE11:
    case BOTTLE12:
    case BOTTLE13:
    case BOTTLE14:
    case BOTTLE15:
    case BOTTLE16:
    case BOTTLE17:
    case BOTTLE18:
    case BOTTLE19:
    case OCEANSPRITE1:
    case OCEANSPRITE2:
    case OCEANSPRITE3:
    case OCEANSPRITE5:
    case MONK:
    case INDY:
    case LUKE:
    case JURYGUY:
    case SCALE:
    case VACUUM:
    case FANSPRITE:
    case CACTUS:
    case CACTUSBROKE:
    case HANGLIGHT:
    case FETUS:
    case FETUSBROKE:
    case CAMERALIGHT:
    case MOVIECAMERA:
    case IVUNIT:
    case POT1:
    case POT2:
    case POT3:
    case TRIPODCAMERA:
    case SUSHIPLATE1:
    case SUSHIPLATE2:
    case SUSHIPLATE3:
    case SUSHIPLATE4:
    case SUSHIPLATE5:
    case WAITTOBESEATED:
    case VASE:
    case PIPE1:
    case PIPE2:
    case PIPE3:
    case PIPE4:
    case PIPE5:
    case PIPE6:
        sp->clipdist = 32;
        sp->cstat |= 257;
    case OCEANSPRITE4:
        changespritestat(slot, 0);
        break;
    case FEMMAG1:
    case FEMMAG2:
        sp->cstat &= ~257;
        changespritestat(slot, 0);
        break;
    case DUKETAG:
    case SIGN1:
    case SIGN2:
        if (multimode < 2 && sp->pal) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
        } else
            sp->pal = 0;
        break;
    case MASKWALL1:
    case MASKWALL2:
    case MASKWALL3:
    case MASKWALL4:
    case MASKWALL5:
    case MASKWALL6:
    case MASKWALL7:
    case MASKWALL8:
    case MASKWALL9:
    case MASKWALL10:
    case MASKWALL11:
    case MASKWALL12:
    case MASKWALL13:
    case MASKWALL14:
    case MASKWALL15:
        j = sp->cstat & 60;
        sp->cstat = j | 1;
        changespritestat(slot, 0);
        break;
    case FOOTPRINTS:
    case FOOTPRINTS2:
    case FOOTPRINTS3:
    case FOOTPRINTS4:
        if (j >= 0) {
            short s1;
            s1 = sp->sectnum;

            updatesector(sp->x + 84ul, sp->y + 84ul, &s1);
            if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
                updatesector(sp->x - 84ul, sp->y - 84ul, &s1);
                if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
                    updatesector(sp->x + 84ul, sp->y - 84ul, &s1);
                    if (s1 >= 0 && sector[s1].floorz == sector[sp->sectnum].floorz) {
                        updatesector(sp->x - 84ul, sp->y + 84ul, &s1);
                        if (s1 >= 0 && sector[s1].floorz != sector[sp->sectnum].floorz) {
                            sp->xrepeat = sp->yrepeat = 0;
                            changespritestat(slot, 5);
                            break;
                        }
                    } else {
                        sp->xrepeat = sp->yrepeat = 0;
                        break;
                    }
                } else {
                    sp->xrepeat = sp->yrepeat = 0;
                    break;
                }
            } else {
                sp->xrepeat = sp->yrepeat = 0;
                break;
            }

            sp->cstat = 32 + ((ps[sprite[j].yvel].footprintcount & 1) << 2);
            sp->ang = sprite[j].ang;
        }

        sp->z = sector[sect].floorz;
        if (sector[sect].lotag != 1 && sector[sect].lotag != 2)
            sp->xrepeat = sp->yrepeat = 32;

        insertspriteq(slot);
        changespritestat(slot, 5);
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
    case PODFEM1:
    case NAKED1:
    case STATUE:
    case TOUGHGAL:
        sp->yvel = sp->hitag;
        sp->hitag = -1;
        if (sp->picnum == PODFEM1)
            sp->extra = (unsigned short)sp->extra << 1;
    case BLOODYPOLE:
    case QUEBALL:
    case STRIPEBALL:
        if (sp->picnum == QUEBALL || sp->picnum == STRIPEBALL) {
            sp->cstat = 256;
            sp->clipdist = 8;
        } else {
            sp->cstat |= 257;
            sp->clipdist = 32;
        }

        changespritestat(slot, 2);
        break;

    case DUKELYINGDEAD:
        if (j >= 0 && sprite[j].picnum == APLAYER) {
            sp->xrepeat = sprite[j].xrepeat;
            sp->yrepeat = sprite[j].yrepeat;
            sp->shade = sprite[j].shade;
            sp->pal = ps[sprite[j].yvel].palookup;
        }
    case DUKECAR:
    case HELECOPT:
        sp->cstat = 0;
        sp->extra = 1;
        sp->xvel = 292;
        sp->zvel = 360;
    case RESPAWNMARKERRED:
    case BLIMP:
        if (sp->picnum == RESPAWNMARKERRED) {
            sp->xrepeat = sp->yrepeat = 24;
            if (j >= 0)
                sp->z = hittype[j].floorz;
        } else {
            sp->cstat |= 257;
            sp->clipdist = 128;
        }
    case MIKE:
        if (sp->picnum == MIKE)
            sp->yvel = sp->hitag;
    case WEATHERWARN:
        changespritestat(slot, 1);
        break;

    case SPOTLITE:
        T1 = sp->x;
        T2 = sp->y;
        break;
    case BULLETHOLE:
        sp->xrepeat = sp->yrepeat = 3;
        sp->cstat = 16 + (krand() & 12);
        insertspriteq(slot);
    case MONEY:
    case MAIL:
    case PAPER:
        if (sp->picnum == MONEY || sp->picnum == MAIL || sp->picnum == PAPER) {
            hittype[slot].temp_data[0] = TRAND & 2047;
            sp->cstat = TRAND & 12;
            sp->xrepeat = sp->yrepeat = 8;
            sp->ang = TRAND & 2047;
        }
        changespritestat(slot, 5);
        break;

    case VIEWSCREEN:
    case VIEWSCREEN2:
        sp->owner = slot;
        sp->lotag = 1;
        sp->extra = 1;
        changespritestat(slot, 6);
        break;

    case SHELL:
    case SHOTGUNSHELL:
        if (j >= 0) {
            short snum, a;

            if (sprite[j].picnum == APLAYER) {
                snum = sprite[j].yvel;
                a = ps[snum].ang - (TRAND & 63) + 8;

                T1 = TRAND & 1;
                if (sp->picnum == SHOTGUNSHELL)
                    sp->z = (6 << 8) + (unsigned long)ps[snum].pyoff + ps[snum].posz -
                            ((ps[snum].horizoff + (unsigned long)ps[snum].horiz - 100) << 4);
                else
                    sp->z = (3 << 8) + (unsigned long)ps[snum].pyoff + ps[snum].posz -
                            ((ps[snum].horizoff + (unsigned long)ps[snum].horiz - 100) << 4);
                sp->zvel = -(TRAND & 255);
            } else {
                a = sp->ang;
                sp->z = sprite[j].z - (unsigned long)PHEIGHT + (3 << 8);
            }

            sp->x = (unsigned long)sprite[j].x + (sintable[(a + 512) & 2047] >> 7);
            sp->y = (unsigned long)sprite[j].y + (sintable[a & 2047] >> 7);

            sp->shade = -8;

            sp->ang = a - 512;
            sp->xvel = 20;

            sp->xrepeat = sp->yrepeat = 4;

            changespritestat(slot, 5);
        }
        break;

    case RESPAWN:
        sp->extra = 66 - 13;
    case MUSICANDSFX:
        if (multimode < 2 && sp->pal == 1) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }
        sp->cstat = (short)32768;
        changespritestat(slot, 11);
        break;

    case EXPLOSION2:
    case EXPLOSION2BOT:
    case BURNING:
    case BURNING2:
    case SMALLSMOKE:
    case SHRINKEREXPLOSION:
    case COOLEXPLOSION1:
        if (j >= 0) {
            sp->ang = sprite[j].ang;
            sp->shade = -64;
            sp->cstat = 128 | (TRAND & 4);
        }

        if (sp->picnum == EXPLOSION2 || sp->picnum == EXPLOSION2BOT) {
            sp->xrepeat = 48;
            sp->yrepeat = 48;
            sp->shade = -127;
            sp->cstat |= 128;
        } else if (sp->picnum == SHRINKEREXPLOSION) {
            sp->xrepeat = 32;
            sp->yrepeat = 32;
        } else if (sp->picnum == SMALLSMOKE) {

            sp->xrepeat = 24;
            sp->yrepeat = 24;
        } else if (sp->picnum == BURNING || sp->picnum == BURNING2) {
            sp->xrepeat = 4;
            sp->yrepeat = 4;
        }

        if (j >= 0) {
            x = getflorzofslope(sp->sectnum, sp->x, sp->y);
            if (sp->z > (long)(x - (12ul << 8)))
                sp->z = (long)(x - (12ul << 8));
        }

        changespritestat(slot, 5);

        break;

    case PLAYERONWATER:
        if (j >= 0) {
            sp->xrepeat = sprite[j].xrepeat;
            sp->yrepeat = sprite[j].yrepeat;
            sp->zvel = 128;
            if (sector[sp->sectnum].lotag != 2)
                sp->cstat |= 32768;
        }
        changespritestat(slot, 13);
        break;

    case APLAYER:
        sp->xrepeat = sp->yrepeat = 0;
        j = coop;
        if (j == 2)
            j = 0;

        if (multimode < 2 || (multimode > 1 && j != sp->lotag))
            changespritestat(slot, 5);
        else
            changespritestat(slot, 10);
        break;
    case WATERBUBBLE:
        if (j >= 0 && sprite[j].picnum == APLAYER)
            sp->z -= (16ul << 8);
        if (sp->picnum == WATERBUBBLE) {
            if (j >= 0)
                sp->ang = sprite[j].ang;
            sp->xrepeat = sp->yrepeat = 4;
        } else
            sp->xrepeat = sp->yrepeat = 32;

        changespritestat(slot, 5);
        break;

    /* Store the crane, pole and vertical origin in three consecutive
     * moving-wall slots. The pole search follows the status-0 list. */
    case CRANE:
        sp->cstat |= 64 | 257;

        sp->picnum += 2;
        sp->z = sector[sect].ceilingz + (48ul << 8);
        T5 = tempwallptr;

        msx[tempwallptr] = sp->x;
        msy[tempwallptr] = sp->y;
        msx[tempwallptr + 2] = sp->z;

        s = headspritestat[0];
        while (s >= 0) {
            if (sprite[s].picnum == CRANEPOLE && SHT == (sprite[s].hitag)) {
                msy[tempwallptr + 2] = s;

                T2 = sprite[s].sectnum;

                sprite[s].xrepeat = 48;
                sprite[s].yrepeat = 128;

                msx[tempwallptr + 1] = sprite[s].x;
                msy[tempwallptr + 1] = sprite[s].y;

                sprite[s].x = sp->x;
                sprite[s].y = sp->y;
                sprite[s].z = sp->z;
                sprite[s].shade = sp->shade;

                setsprite(s, sprite[s].x, sprite[s].y, sprite[s].z);
                break;
            }
            s = nextspritestat[s];
        }

        tempwallptr += 3;
        sp->owner = -1;
        sp->extra = 8;
        changespritestat(slot, 6);
        break;

    case WATERDRIP:
        /* Only the status-10 test is guarded by j >= 0. */
        if ((j >= 0 && SOURCE(j)->statnum == 10) || SOURCE(j)->statnum == 1) {
            sp->shade = 32;
            if (SOURCE(j)->pal != 1) {
                sp->pal = 2;
                sp->z -= (18ul << 8);
            } else
                sp->z -= (13ul << 8);
            sp->ang = getangle(ps[connecthead].posx - (unsigned long)sp->x,
                               ps[connecthead].posy - (unsigned long)sp->y);
            sp->xvel = 48 - (TRAND & 31);
            ssp(slot, CLIPMASK0);
        } else if (j == -1) {
            sp->z += (4ul << 8);
            T1 = sp->z;
            T2 = TRAND & 127;
        }
    case TRASH:
        if (sp->picnum != WATERDRIP)
            sp->ang = TRAND & 2047;

    case WATERDRIPSPLASH:
        sp->xrepeat = 24;
        sp->yrepeat = 24;

        changespritestat(slot, 6);
        break;

    case PLUG:
        sp->lotag = 9999;
        changespritestat(slot, 6);
        break;
    case TOUCHPLATE:
        T3 = sector[sect].floorz;
        if (sector[sect].lotag != 1 && sector[sect].lotag != 2)
            sector[sect].floorz = sp->z;
        if (sp->pal && multimode > 1) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }
    case WATERBUBBLEMAKER:
        sp->cstat |= 32768;
        changespritestat(slot, 6);
        break;
    /* Bolts save their original dimensions before continuing into
     * the common master-switch setup. */
    case BOLT1:
    case BOLT1 + 1:
    case BOLT1 + 2:
    case BOLT1 + 3:
    case SIDEBOLT1:
    case SIDEBOLT1 + 1:
    case SIDEBOLT1 + 2:
    case SIDEBOLT1 + 3:
        T1 = sp->xrepeat;
        T2 = sp->yrepeat;
    case MASTERSWITCH:
        if (sp->picnum == MASTERSWITCH)
            sp->cstat |= 32768;
        sp->yvel = 0;
        changespritestat(slot, 6);
        break;
    case TARGET:
    case DUCK:
    case LETTER:
        sp->extra = 1;
        sp->cstat |= 257;
        changespritestat(slot, 1);
        break;
    /* Stay-put variants remember their sector before joining the
     * common actor initialization below. */
    case OCTABRAINSTAYPUT:
    case LIZTROOPSTAYPUT:
    case PIGCOPSTAYPUT:
    case LIZMANSTAYPUT:
    case BOSS1STAYPUT:
    case PIGCOPDIVE:
    case COMMANDERSTAYPUT:
    case BOSS4STAYPUT:
        hittype[slot].actorstayput = sp->sectnum;
    case BOSS1:
    case BOSS2:
    case BOSS3:
    case BOSS4:
    case ROTATEGUN:
    case GREENSLIME:
        if (sp->picnum == GREENSLIME)
            sp->extra = 1;
    case DRONE:
    case LIZTROOPONTOILET:
    case LIZTROOPJUSTSIT:
    case LIZTROOPSHOOT:
    case LIZTROOPJETPACK:
    case LIZTROOPDUCKING:
    case LIZTROOPRUNNING:
    case LIZTROOP:
    case OCTABRAIN:
    case COMMANDER:
    case PIGCOP:
    case LIZMAN:
    case LIZMANSPITTING:
    case LIZMANFEEDING:
    case LIZMANJUMP:
    case ORGANTIC:
    /* Four EPB tiles join the enemy initialization path. */
    case 570:
    case 572:
    case 826:
    case 828:
    case RAT:
    case SHARK:
        if (sp->pal == 0) {
            switch (sp->picnum) {
            case LIZTROOPONTOILET:
            case LIZTROOPSHOOT:
            case LIZTROOPJETPACK:
            case LIZTROOPDUCKING:
            case LIZTROOPRUNNING:
            case LIZTROOPSTAYPUT:
            case LIZTROOPJUSTSIT:
            case LIZTROOP:
                sp->pal = 22;
                break;
            }
        }

        if (sp->picnum == BOSS4STAYPUT || sp->picnum == BOSS1 || sp->picnum == BOSS2 ||
            sp->picnum == BOSS1STAYPUT || sp->picnum == BOSS3 || sp->picnum == BOSS4) {
            if (j >= 0 && sprite[j].picnum == RESPAWN)
                sp->pal = sprite[j].pal;
            if (sp->pal) {
                sp->clipdist = 80;
                sp->xrepeat = 40;
                sp->yrepeat = 40;
            } else {
                sp->xrepeat = 80;
                sp->yrepeat = 80;
                sp->clipdist = 164;
            }
        } else {
            if (sp->picnum != SHARK) {
                sp->xrepeat = 40;
                sp->yrepeat = 40;
                sp->clipdist = 80;
            } else {
                sp->xrepeat = 60;
                sp->yrepeat = 60;
                sp->clipdist = 40;
            }
        }

        if (j >= 0)
            sp->lotag = 0;

        if ((sp->lotag > player_skill) || monsters_off == 1) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        } else {
            makeitfall(slot);

            if (sp->picnum == RAT) {
                sp->ang = TRAND & 2047;
                sp->xrepeat = sp->yrepeat = 48;
                sp->cstat = 0;
            } else {
                sp->cstat |= 257;

                if (sp->picnum != SHARK)
                    ps[myconnectindex].max_actors_killed++;
            }

            if (sp->picnum == ORGANTIC)
                sp->cstat |= 128;

            if (j >= 0) {
                hittype[slot].timetosleep = 0;
                check_fta_sounds(slot);
                changespritestat(slot, 1);
            } else
                changespritestat(slot, 2);
        }

        if (sp->picnum == ROTATEGUN)
            sp->zvel = 0;

        break;

    case LOCATORS:
        sp->cstat |= 32768;
        changespritestat(slot, 7);
        break;

    case ACTIVATORLOCKED:
    case ACTIVATOR:
        sp->cstat = (short)32768;
        if (sp->picnum == ACTIVATORLOCKED)
            sector[sp->sectnum].lotag |= 16384;
        changespritestat(slot, 8);
        break;

    case DOORSHOCK:
        sp->cstat |= 1 + 256;
        sp->shade = -12;
        changespritestat(slot, 6);
        break;

    case OOZ:
    case OOZ2:
        sp->shade = -12;

        if (j >= 0) {
            if (sprite[j].picnum == NUKEBARREL)
                sp->pal = 8;
            insertspriteq(slot);
        }

        changespritestat(slot, 1);

        getglobalz(slot);

        j = ((long)(hittype[slot].floorz - (unsigned long)hittype[slot].ceilingz)) >> 9;

        sp->yrepeat = j;
        sp->xrepeat = 25 - (j >> 1);
        sp->cstat |= (TRAND & 4);

        break;

    case HEAVYHBOMB:
        if (j >= 0)
            sp->owner = j;
        else
            sp->owner = slot;
        sp->xrepeat = sp->yrepeat = 9;
        sp->yvel = 4;
    case REACTOR2:
    case REACTOR:
    case RECON:
        if (sp->picnum == RECON) {
            if (sp->lotag > player_skill) {
                sp->xrepeat = sp->yrepeat = 0;
                changespritestat(slot, 5);
                return slot;
            }
            ps[myconnectindex].max_actors_killed++;
            hittype[slot].temp_data[5] = 0;
            if (monsters_off == 1) {
                sp->xrepeat = sp->yrepeat = 0;
                changespritestat(slot, 5);
                break;
            }
            sp->extra = 130;
        }

        if (sp->picnum == REACTOR || sp->picnum == REACTOR2)
            sp->extra = impact_damage;

        CS |= 257;

        if (multimode < 2 && sp->pal != 0) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }
        sp->pal = 0;
        SS = -17;

        changespritestat(slot, 2);
        break;

    case ATOMICHEALTH:
    case STEROIDS:
    case HEATSENSOR:
    case SHIELD:
    case AIRTANK:
    case TRIPBOMBSPRITE:
    case JETPACK:
    case HOLODUKE:
    /* Two additional EPB pickup tiles. */
    case 3744:
    case 3747:
    case FIRSTGUNSPRITE:
    case CHAINGUNSPRITE:
    case SHOTGUNSPRITE:
    case RPGSPRITE:
    case SHRINKERSPRITE:
    case FREEZESPRITE:
    case DEVISTATORSPRITE:
    case SHOTGUNAMMO:
    case FREEZEAMMO:
    case HBOMBAMMO:
    case CRYSTALAMMO:
    case GROWAMMO:
    case BATTERYAMMO:
    case DEVISTATORAMMO:
    case RPGAMMO:
    case BOOTS:
    case AMMO:
    case AMMOLOTS:
    case COLA:
    case FIRSTAID:
    case SIXPAK:
        if (j >= 0) {
            sp->lotag = 0;
            sp->z -= (32ul << 8);
            sp->zvel = -1024;
            ssp(slot, CLIPMASK0);
            sp->cstat = TRAND & 4;
        } else {
            sp->owner = slot;
            sp->cstat = 0;
        }

        if ((multimode < 2 && sp->pal != 0) || (sp->lotag > player_skill)) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }

        sp->pal = 0;

    case ACCESSCARD:
        if (sp->picnum == ATOMICHEALTH)
            sp->cstat |= 128;

        if (multimode > 1 && coop != 1 && sp->picnum == ACCESSCARD) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        } else {
            if (sp->picnum == AMMO)
                sp->xrepeat = sp->yrepeat = 16;
            else
                sp->xrepeat = sp->yrepeat = 32;
        }

        sp->shade = -17;

        if (j >= 0)
            changespritestat(slot, 1);
        else {
            changespritestat(slot, 2);
            makeitfall(slot);
        }
        break;

    case WATERFOUNTAIN:
        SLT = 1;
        /* Fall through to the blocking prop setup. */
    case TREE1:
    case TREE2:
    case TIRE:
    case CONE:
    case BOX:
        CS = 257;
        sprite[slot].extra = 1;
        changespritestat(slot, 6);
        break;

    case FLOORFLAME:
        sp->shade = -127;
        changespritestat(slot, 6);
        break;

    case BOUNCEMINE:
        sp->owner = slot;
        sp->cstat |= 1 + 256;
        sp->xrepeat = sp->yrepeat = 24;
        sp->shade = -127;
        sp->extra = (unsigned long)impact_damage << 2;
        changespritestat(slot, 2);
        break;

    case CAMERA1:
    case CAMERA1 + 1:
    case CAMERA1 + 2:
    case CAMERA1 + 3:
    case CAMERA1 + 4:
    case CAMERAPOLE:
        sp->extra = 1;

        if (camerashitable)
            sp->cstat = 257;
        else
            sp->cstat = 0;

    case GENERICPOLE:
        if (multimode < 2 && sp->pal != 0) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        } else
            sp->pal = 0;
        if (sp->picnum == CAMERAPOLE || sp->picnum == GENERICPOLE)
            break;
        sp->picnum = CAMERA1;
        changespritestat(slot, 1);
        break;
    case STEAM:
        if (j >= 0) {
            sp->ang = sprite[j].ang;
            sp->cstat = 16 + 128 + 2;
            sp->xrepeat = sp->yrepeat = 1;
            sp->xvel = -8;
            ssp(slot, CLIPMASK0);
        }
    case CEILINGSTEAM:
        changespritestat(slot, 6);
        break;

    case SECTOREFFECTOR:
        /* The sector tags select setup, interpolation and status separately. */
        sp->yvel = sector[sect].extra;
        sp->cstat |= 32768;
        sp->xrepeat = sp->yrepeat = 0;

        switch (sp->lotag) {
        case 28:
            T6 = 65;
            break;
        case 7:
        case 23:
            if (sp->lotag != 23) {
                for (j = 0; j < MAXSPRITES; j++)
                    if (sprite[j].statnum < MAXSTATUS && sprite[j].picnum == SECTOREFFECTOR &&
                        (sprite[j].lotag == 7 || sprite[j].lotag == 23) && slot != j &&
                        sprite[j].hitag == SHT) {
                        OW = j;
                        break;
                    }
            } else
                OW = slot;

            T5 = sector[sect].floorz == SZ;
            sp->cstat = 0;
            changespritestat(slot, 9);
            return slot;
        case 1:
            sp->owner = -1;
            T1 = 1;
            break;
        case 18:
            if (sp->ang == 512) {
                T2 = sector[sect].ceilingz;
                if (sp->pal)
                    sector[sect].ceilingz = sp->z;
            } else {
                T2 = sector[sect].floorz;
                if (sp->pal)
                    sector[sect].floorz = sp->z;
            }

            sp->hitag = (unsigned short)sp->hitag << 2;
            break;

        case 19:
            sp->owner = -1;
            break;
        case 25:
            T4 = sector[sect].ceilingz;
            T5 = 1;
            sector[sect].ceilingz = sp->z;
            setinterpolation(&sector[sect].ceilingz);
            break;
        case 35:
            sector[sect].ceilingz = sp->z;
            break;
        case 27:
            if (recstat == 1) {
                sp->xrepeat = sp->yrepeat = 64;
                sp->cstat &= 32767;
            }
            break;
        case 12:
            T2 = sector[sect].floorshade;
            T3 = sector[sect].ceilingshade;
            break;

        case 13:
            T1 = sector[sect].ceilingz;
            T2 = sector[sect].floorz;

            if (klabs(T1 - (unsigned long)sp->z) < klabs(T2 - (unsigned long)sp->z))
                sp->owner = 1;
            else
                sp->owner = 0;

            if (sp->ang == 512) {
                if (sp->owner)
                    sector[sect].ceilingz = sp->z;
                else
                    sector[sect].floorz = sp->z;
            } else
                sector[sect].ceilingz = sector[sect].floorz = sp->z;

            if (sector[sect].ceilingstat & 1) {
                sector[sect].ceilingstat ^= 1;
                T4 = 1;

                if (!sp->owner && sp->ang == 512) {
                    sector[sect].ceilingstat ^= 1;
                    T4 = 0;
                }

                sector[sect].ceilingshade = sector[sect].floorshade;

                if (sp->ang == 512) {
                    startwall = sector[sect].wallptr;
                    endwall = startwall + sector[sect].wallnum;
                    for (j = startwall; j < endwall; j++) {
                        x = wall[j].nextsector;
                        if (x >= 0)
                            if (!(sector[x].ceilingstat & 1)) {
                                sector[sect].ceilingpicnum = sector[x].ceilingpicnum;
                                sector[sect].ceilingshade = sector[x].ceilingshade;
                                break;
                            }
                    }
                }
            }

            break;

        case 17:
            T3 = sector[sect].floorz;

            j = nextsectorneighborz(sect, sector[sect].floorz, -1, -1);
            T4 = sector[j].ceilingz;

            j = nextsectorneighborz(sect, sector[sect].ceilingz, 1, 1);
            T5 = sector[j].floorz;

            if (numplayers < 2) {
                setinterpolation(&sector[sect].floorz);
                setinterpolation(&sector[sect].ceilingz);
            }

            break;

        case 24:
            sp->yvel = (unsigned short)sp->yvel << 1;
        case 36:
            break;

        case 20: {
            long q;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            q = 0x7fffffff;

            for (s = startwall; s < endwall; s++) {
                x = wall[s].x;
                y = wall[s].y;

                d = FindDistance2D(sp->x - (unsigned long)x, sp->y - (unsigned long)y);
                if (d < q) {
                    q = d;
                    closest = s;
                }
            }

            T2 = closest;

            q = 0x7fffffff;

            for (s = startwall; s < endwall; s++) {
                x = wall[s].x;
                y = wall[s].y;

                d = FindDistance2D(sp->x - (unsigned long)x, sp->y - (unsigned long)y);
                if (d < q && s != T2) {
                    q = d;
                    closest = s;
                }
            }

            T3 = closest;
        }

        break;

        case 3:
            T4 = sector[sect].floorshade;

            sector[sect].floorshade = sp->shade;
            sector[sect].ceilingshade = sp->shade;

            sp->owner = sector[sect].ceilingpal << 8;
            sp->owner |= sector[sect].floorpal;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            for (s = startwall; s < endwall; s++) {
                if (!(wall[s].hitag & 1))
                    wall[s].shade = sp->shade;
                if ((wall[s].cstat & 2) && wall[s].nextwall >= 0)
                    wall[wall[s].nextwall].shade = sp->shade;
            }
            break;

        case 31:
            T2 = sector[sect].floorz;

            if (sp->ang != 1536)
                sector[sect].floorz = sp->z;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            for (s = startwall; s < endwall; s++)
                if (wall[s].hitag == 0)
                    wall[s].hitag = 9999;

            setinterpolation(&sector[sect].floorz);

            break;
        case 32:
            T2 = sector[sect].ceilingz;
            T3 = sp->hitag;
            if (sp->ang != 1536)
                sector[sect].ceilingz = sp->z;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            for (s = startwall; s < endwall; s++)
                if (wall[s].hitag == 0)
                    wall[s].hitag = 9999;

            setinterpolation(&sector[sect].ceilingz);

            break;

        case 4:
            T3 = sector[sect].floorshade;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            sp->owner = sector[sect].ceilingpal << 8;
            sp->owner |= sector[sect].floorpal;

            for (s = startwall; s < endwall; s++)
                if (wall[s].shade > T4)
                    T4 = wall[s].shade;

            break;

        case 9:
            if (sector[sect].lotag && labs(sector[sect].ceilingz - (unsigned long)sp->z) > 1024)
                sector[sect].lotag |= 32768;
        case 8:
            T1 = sector[sect].floorshade;
            T2 = sector[sect].ceilingshade;

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            for (s = startwall; s < endwall; s++)
                if (wall[s].shade > T3)
                    T3 = wall[s].shade;

            T4 = 1;

            break;

        case 11:
            if (sp->ang > 1024)
                T4 = 2;
            else
                T4 = -2;
        case 0:
        case 2:
        case 5:
        case 6:
        case 14:
        case 15:
        case 16:
        case 26:
        case 30:
            if (sp->lotag == 0) {
                if (sector[sect].lotag == 30) {
                    if (sp->pal)
                        sprite[slot].clipdist = 1;
                    else
                        sprite[slot].clipdist = 0;
                    T4 = sector[sect].floorz;
                    sector[sect].hitag = slot;
                }

                for (j = 0; j < MAXSPRITES; j++) {
                    if (sprite[j].statnum < MAXSTATUS)
                        if (sprite[j].picnum == SECTOREFFECTOR && sprite[j].lotag == 1 &&
                            sprite[j].hitag == sp->hitag) {
                            if (sp->ang == 512) {
                                sp->x = sprite[j].x;
                                sp->y = sprite[j].y;
                            }
                            break;
                        }
                }
                if (j == MAXSPRITES) {
                    sprintf(tempbuf, lonely_effector, sp->x, sp->y);
                    gameexit(tempbuf);
                }
                sp->owner = j;
            }

            startwall = sector[sect].wallptr;
            endwall = startwall + sector[sect].wallnum;

            T2 = tempwallptr;
            /* Offsets are relative to the effector. The original tests the
             * limit after writing each pair and incrementing the count. */
            for (s = startwall; s < endwall; s++) {
                msx[tempwallptr] = wall[s].x - (unsigned long)sp->x;
                msy[tempwallptr] = wall[s].y - (unsigned long)sp->y;
                tempwallptr++;
                if (tempwallptr > 2047) {
                    sprintf(tempbuf, moving_overflow, wall[s].x, wall[s].y);
                    gameexit(tempbuf);
                }
            }
            if (sp->lotag == 30 || sp->lotag == 6 || sp->lotag == 14 || sp->lotag == 5) {

                startwall = sector[sect].wallptr;
                endwall = startwall + sector[sect].wallnum;

                if (sector[sect].hitag == -1)
                    sp->extra = 0;
                else
                    sp->extra = 1;

                sector[sect].hitag = slot;

                j = 0;

                for (s = startwall; s < endwall; s++) {
                    if (wall[s].nextsector >= 0 && sector[wall[s].nextsector].hitag == 0 &&
                        sector[wall[s].nextsector].lotag < 3) {
                        s = wall[s].nextsector;
                        j = 1;
                        break;
                    }
                }

                if (j == 0) {
                    sprintf(tempbuf, missing_subway, sp->x, sp->y);
                    gameexit(tempbuf);
                }

                sp->owner = -1;
                T1 = s;

                if (sp->lotag != 30)
                    T4 = sp->hitag;
            } else if (sp->lotag == 16)
                T4 = sector[sect].ceilingz;

            else if (sp->lotag == 26) {
                T4 = sp->x;
                T5 = sp->y;
                if (sp->shade == sector[sect].floorshade)
                    sp->zvel = -256;
                else
                    sp->zvel = 256;

                sp->shade = 0;
            } else if (sp->lotag == 2) {
                T6 = sector[sp->sectnum].floorheinum;
                sector[sp->sectnum].floorheinum = 0;
            }
        }

        switch (sp->lotag) {
        case 6:
        case 14:
            j = callsound(sect, slot);
            if (j == -1)
                j = SUBWAY;
            hittype[slot].lastvx = j;
        case 30:
            if (numplayers > 1)
                break;
        case 0:
        case 1:
        case 5:
        case 11:
        case 15:
        case 16:
        case 26:
            setsectinterpolate(slot);
            break;
        }

        /* This status list omits 42 even though se40code accepts it. */
        switch (sprite[slot].lotag) {
        case 40:
        case 41:
        case 43:
        case 44:
        case 45:
            changespritestat(slot, 15);
            break;
        default:
            changespritestat(slot, 3);
            break;
        }

        break;

    case SEENINE:
    case OOZFILTER:
        sp->shade = -16;
        if (sp->xrepeat <= 8) {
            sp->cstat = (short)32768;
            sp->xrepeat = sp->yrepeat = 0;
        } else
            sp->cstat = 1 + 256;
        sp->extra = (unsigned long)impact_damage << 2;
        sp->owner = slot;

        changespritestat(slot, 6);
        break;

    case CRACK1:
    case CRACK2:
    case CRACK3:
    case CRACK4:
    case FIREEXT:
        if (sp->picnum == FIREEXT) {
            sp->cstat = 257;
            sp->extra = (unsigned long)impact_damage << 2;
        } else {
            sp->cstat |= 17;
            sp->extra = 1;
        }

        if (multimode < 2 && sp->pal != 0) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
            break;
        }

        sp->pal = 0;
        sp->owner = slot;
        changespritestat(slot, 6);
        sp->xvel = 8;
        ssp(slot, CLIPMASK0);
        break;

    case CANWITHSOMETHING:
    case CANWITHSOMETHING2:
    case CANWITHSOMETHING3:
    case CANWITHSOMETHING4:
    case RUBBERCAN:
        sp->extra = 0;
    case EXPLODINGBARREL:
    case HORSEONSIDE:
    case FIREBARREL:
    case NUKEBARREL:
    case FIREVASE:
    case NUKEBARRELDENTED:
    case NUKEBARRELLEAKED:
    case WOODENHORSE:
        if (j >= 0)
            sp->xrepeat = sp->yrepeat = 32;
        sp->clipdist = 72;
        makeitfall(slot);
        if (j >= 0)
            sp->owner = j;
        else
            sp->owner = slot;
    case EGG:
        if (monsters_off == 1 && sp->picnum == EGG) {
            sp->xrepeat = sp->yrepeat = 0;
            changespritestat(slot, 5);
        } else {
            if (sp->picnum == EGG)
                sp->clipdist = 24;
            sp->cstat = 257 | (TRAND & 4);
            changespritestat(slot, 2);
        }
        break;
    case TOILETWATER:
        sp->shade = -16;
        changespritestat(slot, 6);
        break;
    }
    return slot;
}
