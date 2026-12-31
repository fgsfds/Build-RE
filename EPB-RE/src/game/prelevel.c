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

/* EPB's level and new game setup. Adapted from Duke's PREMAP.C. */
#include "actors.h"
#include "mapclear.h"
#include "starts.h"

#define MAXPLAYERS 16
#define MAX_WEAPONS 17
#define APLAYER 532
#define MODE_EOL 8
#ifdef GAME_UPDATE
#define START_WEAPON 12
#define HANDREMOTE_WEAPON 18
#else
#define START_WEAPON 9
#define HANDREMOTE_WEAPON 15
#endif

#define MAXCYCLERS 256
#define MAXANIMWALLS 512
#define MAXSPRITES 4096
#define MAXSTATUS 1024
#define SECTOREFFECTOR 1
#define CYCLER 7
#define GPSPEED 10
#define CLOUDYSKIES 79
#define CITY_SKY 88
#define TECHLIGHT2 120
#define TECHLIGHT4 122
#define ACCESSSWITCH 130
#define SLOTDOOR 132
#define LIGHTSWITCH 134
#define SPACEDOORSWITCH 136
#define SPACELIGHTSWITCH 138
#define FRANKENSTINESWITCH 140
#define DIPSWITCH 162
#define DIPSWITCH2 164
#define BIGFORCE 230
#define SCREENBREAK1 263
#define SCREENBREAK2 264
#define SCREENBREAK3 265
#define SCREENBREAK4 266
#define SCREENBREAK5 267
#define SCREENBREAK6 268
#define SCREENBREAK9 271
#define SCREENBREAK10 272
#define SCREENBREAK11 273
#define SCREENBREAK12 274
#define SCREENBREAK13 275
#define SCREENBREAK14 4120
#define SCREENBREAK15 4123
#define SCREENBREAK16 4127
#define SCREENBREAK17 4128
#define SCREENBREAK18 4129
#define SCREENBREAK19 4125
#define W_TECHWALL1 293
#define W_TECHWALL2 297
#define W_TECHWALL3 301
#define W_TECHWALL4 305
#define WATERTILE2 336
#define FANSPRITE 407
#define FANSHADOW 412
#define MIRROR 560
#define W_FORCEFIELD 663
#define LIGHTSWITCH2 712
#define POWERSWITCH1 860
#define LOCKSWITCH1 862
#define POWERSWITCH2 864
#define HANDSWITCH 1111
#define PULLSWITCH 1122
#define FEMPIC1 1280
#define FEMPIC2 1289
#define BLANKSCREEN 1293
#define FEMPIC3 1298

#pragma pack(push, 1)
struct AnimatedWall {
    short wallnum;
    long tag;
};
#pragma pack(pop)
typedef char animwall_size[sizeof(struct AnimatedWall) == 6 ? 1 : -1];

extern struct AnimatedWall animwall[];
extern unsigned char show2dsector[128], show2dwall[1024], show2dsprite[512];
extern short numsectors, numwalls, numclouds, numcyclers, numanimwalls, mirrorcnt;
extern short clouds[], mirrorsector[], mirrorwall[], cyclers[][6];
extern long waloff[], lockout;
extern char too_many_cyclers[], too_many_switches[], too_many_mirrors[], too_many_walls[];
extern void resetprestat(short, char);
extern void tloadtile(short);
extern void setupbackdrop(short);
extern void gameexit(char *);

#pragma pack(push, 1)
/* A co-op transition saves just the weapons and inventory fields of
 * this packed status display record. Keep its original 116-byte stride. */
struct SavedStatus {
    short frag[MAXPLAYERS], got_access, last_extra, shield_amount, curr_weapon;
    short ammo_amount[MAX_WEAPONS], holoduke_on;
    char gotweapon[MAX_WEAPONS], inven_icon, jetpack_on, heat_on;
    short firstaid_amount, steroids_amount, holoduke_amount, jetpack_amount;
    short heat_amount, scuba_amount, boot_amount;
    short last_weapon, weapon_pos, kickback_pic;
};
#pragma pack(pop)
typedef char status_size[sizeof(struct SavedStatus) == 116 ? 1 : -1];

extern short globalskillsound, last_level, secretlevel, from_bonus, lastsavedpos;
extern short connecthead, connectpoint2[], numplayers, myconnectindex;
extern short which_palookup, max_player_health, frags[MAXPLAYERS][MAXPLAYERS];
extern unsigned char ready2send, display_mirror, playerreadyflag[];
extern char intro_music[], clip_a[], clip_b[], clip_c[], too_many_players[], lookup_file[],
    lookup_missing[];
extern char packbuf[], tempbuf[];
extern unsigned char palette[], waterpal[], slimepal[], titlepal[], drealms[], endingpal[];
extern long recstat, m_recstat, coop, m_coop, multimode, level_number, volume_number, player_skill;
extern long show_shareware, parallaxyscale, xdim, ydim;
extern long vel, svel, angvel, horiz, cloudtotalclock, ototalclock, lockclock;
extern volatile long totalclock;
extern void waitforeverybody(void), dobonus(char), playmusic(char *);
extern void flushperms(void), setview(long, long, long, long), clearview(long), nextpage(void);
extern void playanm(char *, char);
extern void FX_StopAllSounds(void), resetplayerstats(short);
extern void *memcpy(void *, const void *, unsigned);
extern void updatesector(long, long, short *);
extern long kopen4load(char *, char), kread(long, void *, long);
extern void kclose(long);
extern void makepalookup(long, char *, signed char, signed char, signed char, char);
extern void sendpacket(long, char *, long), getpackets(void);

void prelevel(char g)
{
    short i, nexti, j, startwall, endwall, lotaglist;
    short lotags[65];

    clearbufbyte(show2dsector, sizeof(show2dsector), 0L);
    clearbufbyte(show2dwall, sizeof(show2dwall), 0L);
    clearbufbyte(show2dsprite, sizeof(show2dsprite), 0L);

    resetprestat(0, g);
    numclouds = 0;

    /* A tagged door skips the remaining sky and exit checks. */
    for (i = 0; i < numsectors; i++) {
        sector[i].extra = 256;

        switch (sector[i].lotag) {
        case 20:
        case 22:
            if (sector[i].floorz > sector[i].ceilingz)
                sector[i].lotag |= 32768;
            continue;
        }

        if (sector[i].ceilingstat & 1) {
            if (waloff[sector[i].ceilingpicnum] == 0) {
                if (sector[i].ceilingpicnum == CITY_SKY)
                    for (j = 0; j < 5; j++)
                        if (waloff[sector[i].ceilingpicnum + j] == 0)
                            tloadtile(sector[i].ceilingpicnum + j);
            }
            setupbackdrop(sector[i].ceilingpicnum);

            if (sector[i].ceilingpicnum == CLOUDYSKIES && numclouds < 127)
                clouds[numclouds++] = i;

            if (ps[0].one_parallax_sectnum == -1)
                ps[0].one_parallax_sectnum = i;
        }

        if (sector[i].lotag == 32767) {
            ps[0].max_secret_rooms++;
            continue;
        }

        if (sector[i].lotag == -1) {
            ps[0].exitx = wall[sector[i].wallptr].x;
            ps[0].exity = wall[sector[i].wallptr].y;
            continue;
        }
    }

    i = headspritestat[0];
    while (i >= 0) {
        /* Either marker can be deleted from the current list. */
        nexti = nextspritestat[i];

        if (sprite[i].lotag == -1 && (sprite[i].cstat & 16)) {
            ps[0].exitx = sprite[i].x;
            ps[0].exity = sprite[i].y;
        } else {
            switch (sprite[i].picnum) {
            case GPSPEED:
                sector[sprite[i].sectnum].extra = sprite[i].lotag;
                deletesprite(i);
                break;

            case CYCLER:
                if (numcyclers >= MAXCYCLERS)
                    gameexit(too_many_cyclers);
                cyclers[numcyclers][0] = sprite[i].sectnum;
                cyclers[numcyclers][1] = sprite[i].lotag;
                cyclers[numcyclers][2] = sprite[i].shade;
                cyclers[numcyclers][3] = sector[sprite[i].sectnum].floorshade;
                cyclers[numcyclers][4] = sprite[i].hitag;
                cyclers[numcyclers][5] = (sprite[i].ang == 1536);
                numcyclers++;
                deletesprite(i);
                break;
            }
        }
        i = nexti;
    }

    /* Effectors with tag 14 need the other sprites already in place. */
    for (i = 0; i < MAXSPRITES; i++) {
        if (sprite[i].statnum < MAXSTATUS) {
            if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 14)
                continue;
            spawn(-1, i);
        }
    }

    for (i = 0; i < MAXSPRITES; i++)
        if (sprite[i].statnum < MAXSTATUS) {
            if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 14)
                spawn(-1, i);
        }

    /* Apply each active switch tag to matching effectors just once. */
    lotaglist = 0;

    i = headspritestat[0];
    while (i >= 0) {
        switch (sprite[i].picnum) {
        case DIPSWITCH:
        case DIPSWITCH2:
        case ACCESSSWITCH:
        case PULLSWITCH:
        case HANDSWITCH:
        case SLOTDOOR:
        case LIGHTSWITCH:
        case SPACELIGHTSWITCH:
        case SPACEDOORSWITCH:
        case FRANKENSTINESWITCH:
        case LIGHTSWITCH2:
        case POWERSWITCH1:
        case LOCKSWITCH1:
        case POWERSWITCH2:
            break;
        case DIPSWITCH + 1:
        case DIPSWITCH2 + 1:
        case PULLSWITCH + 1:
        case HANDSWITCH + 1:
        case SLOTDOOR + 1:
        case LIGHTSWITCH + 1:
        case SPACELIGHTSWITCH + 1:
        case SPACEDOORSWITCH + 1:
        case FRANKENSTINESWITCH + 1:
        case LIGHTSWITCH2 + 1:
        case POWERSWITCH1 + 1:
        case LOCKSWITCH1 + 1:
        case POWERSWITCH2 + 1:
            for (j = 0; j < lotaglist; j++)
                if (sprite[i].lotag == lotags[j])
                    break;

            if (j == lotaglist) {
                lotags[lotaglist] = sprite[i].lotag;
                lotaglist++;
                if (lotaglist > 64)
                    gameexit(too_many_switches);

                j = headspritestat[3];
                while (j >= 0) {
                    if (sprite[j].lotag == 12 && sprite[j].hitag == sprite[i].lotag)
                        hittype[j].temp_data[0] = 1;
                    j = nextspritestat[j];
                }
            }
            break;
        }
        i = nextspritestat[i];
    }

    mirrorcnt = 0;

    for (i = 0; i < numwalls; i++) {
        walltype *wal;
        wal = &wall[i];

        if (wal->overpicnum == MIRROR && (wal->cstat & 32) != 0) {
            j = wal->nextsector;

            if (mirrorcnt > 63)
                gameexit(too_many_mirrors);
            if ((j >= 0) && sector[j].ceilingpicnum != MIRROR) {
                sector[j].ceilingpicnum = MIRROR;
                sector[j].floorpicnum = MIRROR;
                mirrorwall[mirrorcnt] = i;
                mirrorsector[mirrorcnt] = j;
                mirrorcnt++;
                continue;
            }
        }

        if (numanimwalls >= MAXANIMWALLS)
            gameexit(too_many_walls);

        animwall[numanimwalls].tag = 0;
        animwall[numanimwalls].wallnum = 0;

        switch (wal->overpicnum) {
        case FANSHADOW:
        case FANSPRITE:
            /* Both releases set these flags on the first wall. */
            wall[0].cstat |= 65;
            animwall[numanimwalls].wallnum = i;
            numanimwalls++;
            break;

        case W_FORCEFIELD:
            if (waloff[W_FORCEFIELD] == 0)
                for (j = 0; j < 3; j++)
                    tloadtile(W_FORCEFIELD + j);
            /* fall through */
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
            if (wal->shade > 31)
                wal->cstat = 0;
            else
                wal->cstat |= 85 + 256;

            if (wal->lotag && wal->nextwall >= 0)
                wall[wal->nextwall].lotag = wal->lotag;

            /* fall through */
        case BIGFORCE:
            animwall[numanimwalls].wallnum = i;
            numanimwalls++;

            continue;
        }

        wal->extra = -1;

        switch (wal->picnum) {
        case WATERTILE2:
            for (j = 0; j < 3; j++)
                if (waloff[wal->picnum + j] == 0)
                    tloadtile(wal->picnum + j);
            break;

        /* The tech and broken-screen groups do nothing in EPB. */
        case TECHLIGHT2:
        case TECHLIGHT4:
        case W_TECHWALL1:
        case W_TECHWALL2:
        case W_TECHWALL3:
        case W_TECHWALL4:
            break;
        case FEMPIC1:
        case FEMPIC2:
        case FEMPIC3:
            wal->extra = wal->picnum;
            animwall[numanimwalls].tag = -1;
            if (lockout) {
                if (wal->picnum == FEMPIC1)
                    wal->picnum = BLANKSCREEN;
                else
                    wal->picnum = SCREENBREAK6;
            }

            animwall[numanimwalls].wallnum = i;
            animwall[numanimwalls].tag = wal->picnum;
            numanimwalls++;
            break;

        case SCREENBREAK1:
        case SCREENBREAK2:
        case SCREENBREAK3:
        case SCREENBREAK4:
        case SCREENBREAK5:
        case SCREENBREAK9:
        case SCREENBREAK10:
        case SCREENBREAK11:
        case SCREENBREAK12:
        case SCREENBREAK13:
        case SCREENBREAK14:
        case SCREENBREAK15:
        case SCREENBREAK16:
        case SCREENBREAK17:
        case SCREENBREAK18:
        case SCREENBREAK19:
            break;
        }
    }

    /* Hide the original textures behind each mirror. */
    for (i = 0; i < mirrorcnt; i++) {
        startwall = sector[mirrorsector[i]].wallptr;
        endwall = startwall + sector[mirrorsector[i]].wallnum;
        for (j = startwall; j < endwall; j++) {
            wall[j].picnum = MIRROR;
            wall[j].overpicnum = MIRROR;
        }
    }
}

void newgame(char vn, char ln, char sk)
{
    struct Player *p = &ps[0];
    short i;

    /* The sound driver releases the sample lock asynchronously. */
    if (globalskillsound >= 0) {
        while (*(volatile unsigned char *)&sample_state[globalskillsound].lock >= 200) {
        }
    }
    globalskillsound = -1;

    waitforeverybody();
    ready2send = 0;

    if (m_recstat != 2 && last_level >= 0 && multimode > 1 && coop != 1)
        dobonus(1);

    if (ln == 0 && vn == 3 && multimode < 2 && lockout == 0) {
        playmusic(intro_music);

        flushperms();
        setview(0, 0, xdim - 1, ydim - 1);
        clearview(0L);
        nextpage();

        playanm(clip_a, 6);
        clearview(0L);
        nextpage();

        playanm(clip_b, 7);
        playanm(clip_c, 9);
        clearview(0L);
        nextpage();

        FX_StopAllSounds();
    }

    show_shareware = 26 * 34;

    level_number = ln;
    volume_number = vn;
    player_skill = sk;
    secretlevel = 0;
    from_bonus = 0;
    parallaxyscale = 0;

    last_level = -1;
    lastsavedpos = -1;
    p->zoom = 768;
    p->gm = 0;

    /* The initial slot and amount here differ from resetweapons.
     * The update also clears the first byte of the palette pointer. */
    if (m_coop != 1) {
        p->curr_weapon = START_WEAPON;
        p->gotweapon[START_WEAPON] = 1;
        p->gotweapon[0] = 0;
        p->ammo_amount[START_WEAPON] = 32000;
        p->gotweapon[HANDREMOTE_WEAPON] = 0;
        p->last_weapon = -1;
    }

    display_mirror = 0;

    if (multimode > 1) {
        if (numplayers < 2) {
            connecthead = 0;
            for (i = 0; i < MAXPLAYERS; i++)
                connectpoint2[i] = i + 1;
            connectpoint2[multimode - 1] = -1;
        }
    } else {
        connecthead = 0;
        connectpoint2[0] = -1;
    }
}

void resetpspritevars(char g)
{
    short i, j, nexti;
    spritetype *s;
    unsigned char aimmode[MAXPLAYERS];
    struct SavedStatus saved[MAXPLAYERS];

    EGS(ps[0].cursectnum, ps[0].posx, ps[0].posy, ps[0].posz, APLAYER, 0, 0, 0, ps[0].ang, 0, 0, 0,
        10);

    if (recstat != 2)
        for (i = 0; i < MAXPLAYERS; i++) {
            aimmode[i] = ps[i].aim_mode;
            if (multimode > 1 && coop == 1 && last_level >= 0) {
                for (j = 0; j < MAX_WEAPONS; j++) {
                    saved[i].ammo_amount[j] = ps[i].ammo_amount[j];
                    saved[i].gotweapon[j] = ps[i].gotweapon[j];
                }

                saved[i].shield_amount = ps[i].shield_amount;
                saved[i].curr_weapon = ps[i].curr_weapon;
                saved[i].inven_icon = ps[i].inven_icon;

                saved[i].firstaid_amount = ps[i].firstaid_amount;
                saved[i].steroids_amount = ps[i].steroids_amount;
                saved[i].holoduke_amount = ps[i].holoduke_amount;
                saved[i].jetpack_amount = ps[i].jetpack_amount;
                saved[i].heat_amount = ps[i].heat_amount;
                saved[i].scuba_amount = ps[i].scuba_amount;
                saved[i].boot_amount = ps[i].boot_amount;
            }
        }

    /* Reset the first player, then use that record as the template. */
    resetplayerstats(0);

    for (i = 1; i < MAXPLAYERS; i++)
        memcpy(&ps[i], &ps[0], sizeof(ps[0]));

    if (recstat != 2)
        for (i = 0; i < MAXPLAYERS; i++) {
            ps[i].aim_mode = aimmode[i];
            if (multimode > 1 && coop == 1 && last_level >= 0) {
                for (j = 0; j < MAX_WEAPONS; j++) {
                    ps[i].ammo_amount[j] = saved[i].ammo_amount[j];
                    ps[i].gotweapon[j] = saved[i].gotweapon[j];
                }
                ps[i].shield_amount = saved[i].shield_amount;
                ps[i].curr_weapon = saved[i].curr_weapon;
                ps[i].inven_icon = saved[i].inven_icon;

                ps[i].firstaid_amount = saved[i].firstaid_amount;
                ps[i].steroids_amount = saved[i].steroids_amount;
                ps[i].holoduke_amount = saved[i].holoduke_amount;
                ps[i].jetpack_amount = saved[i].jetpack_amount;
                ps[i].heat_amount = saved[i].heat_amount;
                ps[i].scuba_amount = saved[i].scuba_amount;
                ps[i].boot_amount = saved[i].boot_amount;
            }
        }

    /* Record every player start before removing unoccupied sprites. */
    numplayersprites = 0;

    which_palookup = 9;
    j = connecthead;
    i = headspritestat[10];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprite[i];

        if (numplayersprites == MAXPLAYERS)
            gameexit(too_many_players);

        po[numplayersprites].ox = s->x;
        po[numplayersprites].oy = s->y;
        po[numplayersprites].oz = s->z;
        po[numplayersprites].oa = s->ang;
        po[numplayersprites].os = s->sectnum;

        numplayersprites++;
        if (j >= 0) {
            s->owner = i;
            s->shade = 0;
            s->xrepeat = 42;
            s->yrepeat = 36;
            s->cstat = 1 + 256;
            s->xoffset = 0;
            s->clipdist = 64;

            if ((g & MODE_EOL) != MODE_EOL || ps[j].last_extra == 0) {
                ps[j].last_extra = max_player_health;
                s->extra = max_player_health;
            } else
                s->extra = ps[j].last_extra;

            s->yvel = j;

            if (s->pal == 0) {
                s->pal = ps[j].palookup = which_palookup;
                which_palookup++;
                if (which_palookup >= 17)
                    which_palookup = 9;
            } else
                ps[j].palookup = s->pal;

            ps[j].i = i;
            ps[j].frag_ps = j;
            hittype[i].owner = i;

            hittype[i].bposx = ps[j].bobposx = ps[j].oposx = ps[j].posx = s->x;
            hittype[i].bposy = ps[j].bobposy = ps[j].oposy = ps[j].posy = s->y;
            hittype[i].bposz = ps[j].oposz = ps[j].posz = s->z;
            ps[j].oang = ps[j].ang = s->ang;

            updatesector(s->x, s->y, &ps[j].cursectnum);

            j = connectpoint2[j];
        } else
            deletesprite(i);
        i = nexti;
    }
}

void clearfrags(void)
{
    short i;

    for (i = 0; i < MAXPLAYERS; i++)
        ps[i].frag = ps[i].fraggedself = 0;
    clearbufbyte(&frags[0][0], (MAXPLAYERS * MAXPLAYERS) << 1, 0L);
}

void resettimevars(void)
{
    vel = svel = angvel = horiz = 0;

    totalclock = 0L;
    cloudtotalclock = 0L;
    ototalclock = 0L;
    lockclock = 0L;
    ready2send = 1;
}

void genspriteremaps(void)
{
    long j, fp;
    signed char look_pos;
    unsigned char count;

    fp = kopen4load(lookup_file, 0);
    if (fp != -1)
        kread(fp, &count, 1);
    else
        gameexit(lookup_missing);

    /* Only the table count is unsigned. Slots use signed byte indices. */
    for (j = 0; j < count; j++) {
        kread(fp, &look_pos, 1);
        kread(fp, tempbuf, 256);
        makepalookup((long)look_pos, tempbuf, 0, 0, 0, 1);
    }

    kread(fp, &waterpal[0], 768);
    kread(fp, &slimepal[0], 768);
    kread(fp, &titlepal[0], 768);
    kread(fp, &drealms[0], 768);
    kread(fp, &endingpal[0], 768);

    palette[765] = palette[766] = palette[767] = 0;
    slimepal[765] = slimepal[766] = slimepal[767] = 0;
    waterpal[765] = waterpal[766] = waterpal[767] = 0;

    kclose(fp);
}

void waitforeverybody(void)
{
    long i;

    if (numplayers < 2)
        return;

    /* Tell peers first. The receive loop can advance their byte counters. */
    packbuf[0] = 250;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i != myconnectindex)
            sendpacket(i, packbuf, 1);

    playerreadyflag[myconnectindex]++;
    do {
        getpackets();
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (playerreadyflag[i] < playerreadyflag[myconnectindex])
                break;
    } while (i >= 0);
}
