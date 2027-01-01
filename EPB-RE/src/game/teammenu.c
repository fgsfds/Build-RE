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

/* EPB team and equipment menus, followed by the menu helpers
 * adapted from MENUES.C. The team used by the row preview comes
 * from setup_roster_rows. The draw call only consults those rows. */
#include "actabs.h"
#include "player.h"
#include "plyrteam.h"

#define MAXTILES 6144
#define APLAYER 532
#define BYTEVERSION 117

extern short lastprobey;
extern long current_menu;
extern char *menu_label, menu_empty[], save_name[], write_binary[];

struct File;
extern struct File *fopen(const char *, const char *);
extern unsigned fwrite(const void *, unsigned, unsigned, struct File *);
extern int fclose(struct File *);

extern short connecthead, connectpoint2[], myconnectindex, sintable[];
extern long xdim, ydim;
extern int getangle(long, long);
extern void rotatesprite(long, long, long, short, short, signed char, unsigned char, int, long,
                         long, long, long);

extern unsigned char walock[], tempbuf[];
extern long waloff[];
extern short tilesizx[], tilesizy[];
extern long kopen4load(char *, char);
extern void kclose(long);
extern void kdfread(void *, unsigned, unsigned, long);
extern void FTA(short, struct Player *);
extern void allocache(long *, long, unsigned char *);

extern int menutextc(int, int, short, short, char *);
extern void tag_number(int, int, int, int);
extern char no_guns[], gun_exc[], gun_p68[], gun_pgp[], gun_vm68[], surplus_paint[], surplus_air[];
void draw_surplus(int team, int x, int y);

#pragma pack(push, 1)
struct RosterRow {
    int x1, y1, x2, y2;
    struct Member member;
};
#pragma pack(pop)
typedef char row_size[sizeof(struct RosterRow) == 62 ? 1 : -1];
extern struct RosterRow roster_rows[];

void setup_roster_rows(int team, int x, int y)
{
    int i;
    int xpos = x;
    int ypos = y;

    for (i = 0; i < 8; i++) {
        roster_rows[i].member = starting_roster[team].members[i];
        roster_rows[i].x1 = xpos;
        roster_rows[i].y1 = ypos;
        roster_rows[i].x2 = xpos + 300;
        roster_rows[i].y2 = ypos + 10;
        ypos += 15;
        xpos = x; /* Return to the left edge for each row. */
    }
}

void draw_roster_rows(int team, int x, int y)
{
    int i;
    int ypos = y;
    int xpos = x;
    (void)team;

    for (i = 0; i < 4; i++) {
        menutextc(xpos, ypos, 0, 0, roster_rows[i].member.name);
        tag_number(xpos + 55, ypos, roster_rows[i].member.stat0, 0);
        tag_number(xpos + 95, ypos, roster_rows[i].member.stat2, 0);
        tag_number(xpos + 150, ypos, roster_rows[i].member.stat4, 0);
        tag_number(xpos + 208, ypos, roster_rows[i].member.stat3, 0);
        ypos += 8;
    }
}

#define MY_ROSTER (ps[myconnectindex].roster)

void draw_guns(int x, int y)
{
    int i, top = y;

    if (MY_ROSTER->gun_count == 0) {
        menutextc(x, y, 0, 0, no_guns);
        draw_surplus(0, 130, y + 20);
        return;
    }
    for (i = 0; i < MY_ROSTER->gun_count; i++) {
        switch (MY_ROSTER->guns[i].id) {
        case 0:
            menutextc(x, y, 0, 0, gun_exc);
            y += 8;
            break;
        case 1:
            menutextc(x, y, 0, 0, gun_p68);
            y += 8;
            break;
        case 2:
            menutextc(x, y, 0, 0, gun_pgp);
            y += 8;
            break;
        case 3:
            menutextc(x, y, 0, 0, gun_vm68);
            y += 8;
            break;
        }
        if (y >= 180) {
            y = top;
            x += 90;
        }
    }
    draw_surplus(0, 130, y + 10);
}

int draw_roster(int x, int y, int team)
{
    int i;

    for (i = 0; i < 8; i++) {
        menutextc(x, y, 0, 0, starting_roster[team].members[i].name);
        tag_number(x + 55, y, starting_roster[team].members[i].stat0, 0);
        tag_number(x + 95, y, starting_roster[team].members[i].stat2, 0);
        tag_number(x + 150, y, starting_roster[team].members[i].stat4, 0);
        tag_number(x + 208, y, starting_roster[team].members[i].stat3, 0);
        y += 8;
    }
    return 1;
}

int draw_reserves(int x, int y)
{
    int i;

    for (i = 0; i < 4; i++) {
        menutextc(x, y, 0, 0, reserve_members[i].name);
        tag_number(x + 55, y, reserve_members[i].stat0, 0);
        tag_number(x + 95, y, reserve_members[i].stat2, 0);
        tag_number(x + 150, y, reserve_members[i].stat4, 0);
        tag_number(x + 208, y, reserve_members[i].stat3, 0);
        tag_number(x + 255, y, reserve_members[i].stat5, 0);
        y += 8;
    }
    return 1;
}

void draw_surplus(int team, int x, int y)
{
    int ypos = y;

    menutextc(x, ypos, 0, 0, surplus_paint);
    tag_number(x + 50, ypos, starting_roster[team].surplus[0], 0);
    ypos += 8;
    menutextc(x, ypos, 0, 0, surplus_air);
    tag_number(x + 50, ypos, starting_roster[team].surplus[1], 0);
}

/* Although the record has room for ten guns, purchases stop at nine. */
int buy_gun(int gun, int cost)
{
    if ((long)(MY_ROSTER->balance - (unsigned long)cost) < 0)
        return -1;
    if (MY_ROSTER->gun_count >= 9)
        return -2;
    MY_ROSTER->balance -= (unsigned long)cost;
    MY_ROSTER->guns[MY_ROSTER->gun_count].id = gun;
    MY_ROSTER->gun_count++;
    return 1;
}

void reset_stat2(int team)
{
    int i;

    for (i = 0; i < 8; i++)
        starting_roster[team].members[i].stat2 = 100;
}

void reset_stat0(int team)
{
    int i;

    for (i = 0; i < 8; i++)
        starting_roster[team].members[i].stat0 = 100;
}

int adjust_stat2(int team, struct Member *member, int delta)
{
    int i;

    for (i = 0; i < 8; i++)
        if (&starting_roster[team].members[i] == member) {
            starting_roster[team].members[i].stat2 += (unsigned long)delta;
            if (starting_roster[team].members[i].stat2 > 100)
                starting_roster[team].members[i].stat2 = 100;
            return 1;
        }
    return -1;
}

int adjust_stat0(int team, struct Member *member, int delta)
{
    int i;

    for (i = 0; i < 8; i++)
        if (&starting_roster[team].members[i] == member) {
            starting_roster[team].members[i].stat0 += (unsigned long)delta;
            if (starting_roster[team].members[i].stat0 > 100)
                starting_roster[team].members[i].stat0 = 100;
            return 1;
        }
    return -1;
}

/* Like the adjusters, this entry consumes EBX. It just tests
 * membership. The third argument has no observable effect. */
int find_member(int team, struct Member *member, int delta)
{
    int i;
    (void)delta;

    for (i = 0; i < 8; i++)
        if (&starting_roster[team].members[i] == member) {
            return 1;
        }
    return -1;
}

void cmenu(short cm)
{
    lastprobey = -1;
    current_menu = cm;
    menu_label = menu_empty;
}

void savetemp(char *fn, void *data, unsigned size)
{
    struct File *fp;

    fp = fopen(fn, write_binary);
    if (!fp)
        return;
    fwrite(data, size, 1, fp);
    fclose(fp);
}

void getangplayers(short snum)
{
    short i, a;

    for (i = connecthead; i >= 0; i = connectpoint2[i]) {
        if (i != snum) {
            a = ps[snum].ang + getangle(ps[i].posx - (unsigned long)ps[snum].posx,
                                        ps[i].posy - (unsigned long)ps[snum].posy);
            a = a - 1024;
            rotatesprite((320 << 15) + ((unsigned)(sintable[(a + 512) & 2047] >> 7) << 15),
                         (320 << 15) - ((unsigned)(sintable[a & 2047] >> 8) << 15),
                         klabs((unsigned)sintable[((a >> 1) + 768) & 2047] << 2), 0, APLAYER, 0,
                         ps[i].palookup, 0, 0, 0, xdim - 1, ydim - 1);
        }
    }
}

/* The game stores its 160-by-100 preview in the third tile
 * from the end, with the two tile dimensions reversed. */
int loadpheader(char spot, long *vn, long *ln, long *psk, long *nump)
{
    long fil, bv;

    save_name[4] = spot + '0';

    if ((fil = kopen4load(save_name, 0)) == -1)
        return -1;

    walock[MAXTILES - 3] = 255;

    kdfread(&bv, 4, 1, fil);
    if (bv != BYTEVERSION) {
        FTA(114, &ps[myconnectindex]);
        kclose(fil);
        return 1;
    }

    kdfread(nump, sizeof(long), 1, fil);
    kdfread(tempbuf, 19, 1, fil);
    kdfread(vn, sizeof(long), 1, fil);
    kdfread(ln, sizeof(long), 1, fil);
    kdfread(psk, sizeof(long), 1, fil);

    if (waloff[MAXTILES - 3] == 0)
        allocache(&waloff[MAXTILES - 3], 160 * 100, &walock[MAXTILES - 3]);
    tilesizx[MAXTILES - 3] = 100;
    tilesizy[MAXTILES - 3] = 160;
    kdfread((char *)waloff[MAXTILES - 3], 160, 100, fil);

    kclose(fil);

    return 0;
}
