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

/* Adapted from MENUES.C. EPB's large letters begin at tile 1025.
 * The measurement pass uses the semicolon for both punctuation marks.
 * Rendering uses a separate colon glyph. */
#define BIGALPHANUM 1025
#define BIGPERIOD 3002
#define BIGCOMMA 3003
#define BIGX 3004
#define BIGQ 3005
#define BIGSEMI 3006
#define BIGCOLIN 3007
#define BIGAPPOS 3022

extern int xdim, ydim;
extern short tilesizx[];
extern int toupper(int);
extern void rotatesprite(long, long, long, short, short, short,
                         short, unsigned char, long, long, long, long);
int menutext(int x,int y,short s,short p,char *t)
{
    short i, ac, centre;

    y -= 12;

    i = centre = 0;

    if( x == (320 >> 1) )
    {
        while( t[i] )
        {
            if(t[i] == ' ')
            {
                centre += 5;
                i++;
                continue;
            }
            ac = 0;
            if(t[i] >= '0' && t[i] <= '9')
                ac = t[i] - '0' + BIGALPHANUM-10;
            else if(t[i] >= 'a' && t[i] <= 'z')
                ac = toupper(t[i]) - 'A' + BIGALPHANUM;
            else if(t[i] >= 'A' && t[i] <= 'Z')
                ac = t[i] - 'A' + BIGALPHANUM;
            else switch(t[i])
            {
                case '-':
                    ac = BIGALPHANUM-11;
                    break;
                case '.':
                    ac = BIGPERIOD;
                    break;
                case '\'':
                    ac = BIGAPPOS;
                    break;
                case ',':
                    ac = BIGCOMMA;
                    break;
                case '!':
                    ac = BIGX;
                    break;
                case '?':
                    ac = BIGQ;
                    break;
                case ';':
                    ac = BIGSEMI;
                    break;
                case ':':
                    ac = BIGSEMI;
                    break;
                default:
                    centre += 5;
                    i++;
                    continue;
            }

            centre += tilesizx[ac]-1;
            i++;
        }
    }

    if(centre)
        x = (320 - centre - 10) >> 1;

    while(*t)
    {
        if(*t == ' ') {x+=5;t++;continue;}
        ac = 0;
        if(*t >= '0' && *t <= '9')
            ac = *t - '0' + BIGALPHANUM-10;
        else if(*t >= 'a' && *t <= 'z')
            ac = toupper(*t) - 'A' + BIGALPHANUM;
        else if(*t >= 'A' && *t <= 'Z')
            ac = *t - 'A' + BIGALPHANUM;
        else switch(*t)
        {
            case '-':
                ac = BIGALPHANUM-11;
                break;
            case '.':
                ac = BIGPERIOD;
                break;
            case ',':
                ac = BIGCOMMA;
                break;
            case '!':
                ac = BIGX;
                break;
            case '\'':
                ac = BIGAPPOS;
                break;
            case '?':
                ac = BIGQ;
                break;
            case ';':
                ac = BIGSEMI;
                break;
            case ':':
                ac = BIGCOLIN;
                break;
            default:
                x += 5;
                t++;
                continue;
        }

        rotatesprite((unsigned)x << 16, (unsigned)y << 16,65536L, 0,
                     ac, s, p, 10 + 16, 0, 0, xdim - 1, ydim - 1);

        x += tilesizx[ac];
        t++;
    }
    return (x);
}

/* The second renderer always centers. Spaces count as one pixel in
 * the width pass and five on screen. When the current character is
 * not an uppercase letter, the punctuation test in the first pass
 * reads the start of the string. The drawing pass uses each byte. */
#define SMALL_LETTERS 1280
#define SMALL_DASH 1179
#define SMALL_DOLLAR 1320
#ifdef GAME_UPDATE
#define SMALL_COLON 1327
#else
#define SMALL_COLON 1326
#endif

int menutextc(int x, int y, short s, short p, char *t)
{
    short i, ac, centre;

    y -= 12;

    i = centre = 0;

    while (t[i]) {
        if (t[i] == ' ') {
            centre++;
            i++;
            continue;
        }
        ac = 0;
        if (t[i] >= '0' && t[i] <= '9')
            ac = t[i] - '0' + SMALL_LETTERS + 26;

        if (t[i] >= 'A' && t[i] <= 'Z') {
            ac = t[i] - 'A' + SMALL_LETTERS;
        } else {
            switch (*t) {
            case '.':
                ac = BIGPERIOD;
                break;
            case ',':
                ac = BIGCOMMA;
                break;
            case '!':
                ac = BIGX;
                break;
            case '?':
                ac = BIGQ;
                break;
            case ';':
                ac = BIGSEMI;
                break;
            case ':':
                ac = SMALL_COLON;
                break;
            case '$':
                ac = SMALL_DOLLAR;
                break;
            case '-':
                ac = SMALL_DASH;
                break;
            }
        }

        centre += tilesizx[ac] + 1;
        i++;
    }

    x -= centre >> 1;

    while (*t) {
        if (*t == ' ') {
            x += 5;
            t++;
            continue;
        }
        ac = 0;
        if (*t >= '0' && *t <= '9')
            ac = *t - '0' + SMALL_LETTERS + 26;

        if (*t >= 'A' && *t <= 'Z')
            ac = *t - 'A' + SMALL_LETTERS;
        switch (*t) {
        case '.':
            ac = BIGPERIOD;
            break;
        case ',':
            ac = BIGCOMMA;
            break;
        case '!':
            ac = BIGX;
            break;
        case '?':
            ac = BIGQ;
            break;
        case ';':
            ac = BIGSEMI;
            break;
        case ':':
            ac = SMALL_COLON;
            break;
        case '$':
            ac = SMALL_DOLLAR;
            break;
        case '-':
            ac = SMALL_DASH;
            break;
        }

        rotatesprite((unsigned)x << 16, (unsigned)y << 16, 65536L, 0, ac, s, p, 10 + 16, 0, 0,
                     xdim - 1, ydim - 1);

        x += tilesizx[ac] + 1;
        t++;
    }
    return (x);
}

/* A negative step swaps the two directions. The upper endpoint
 * is 64 in this mode, compared with 63 for a positive step. */
#define SLIDEBAR 2489
#define sc_LeftArrow 107
#define sc_RightArrow 108
#define sc_kpad_4 75
#define sc_kpad_6 77
extern volatile unsigned char KB_KeyDown[];
extern short buttonstat;
extern long menu_yaw;

void bar(int x, int y, short *p, short dainc, char damodify, short s, short pa)
{
    short xloc;
    char rev;

    if (dainc < 0) {
        dainc = -dainc;
        rev = 1;
    } else
        rev = 0;
    y -= 2;

    if (damodify) {
        if (rev == 0) {
            if (KB_KeyDown[sc_LeftArrow] || KB_KeyDown[sc_kpad_4] ||
                ((buttonstat & 1) && menu_yaw < -256)) {
                KB_KeyDown[sc_LeftArrow] = 0;
                KB_KeyDown[sc_kpad_4] = 0;

                *p -= dainc;
                if (*p < 0)
                    *p = 0;
            }
            if (KB_KeyDown[sc_RightArrow] || KB_KeyDown[sc_kpad_6] ||
                ((buttonstat & 1) && menu_yaw > 256)) {
                KB_KeyDown[sc_RightArrow] = 0;
                KB_KeyDown[sc_kpad_6] = 0;

                *p += dainc;
                if (*p > 63)
                    *p = 63;
            }
        } else {
            if (KB_KeyDown[sc_RightArrow] || KB_KeyDown[sc_kpad_6] ||
                ((buttonstat & 1) && menu_yaw > 256)) {
                KB_KeyDown[sc_RightArrow] = 0;
                KB_KeyDown[sc_kpad_6] = 0;

                *p -= dainc;
                if (*p < 0)
                    *p = 0;
            }
            if (KB_KeyDown[sc_LeftArrow] || KB_KeyDown[sc_kpad_4] ||
                ((buttonstat & 1) && menu_yaw < -256)) {
                KB_KeyDown[sc_LeftArrow] = 0;
                KB_KeyDown[sc_kpad_4] = 0;

                *p += dainc;
                if (*p > 64)
                    *p = 64;
            }
        }
    }

    xloc = *p;

    rotatesprite(((unsigned)x + 22) << 16, ((unsigned)y - 3) << 16, 65536L, 0, SLIDEBAR, s, pa, 10,
                 0, 0, xdim - 1, ydim - 1);
    if (rev == 0)
        rotatesprite(((unsigned)x + xloc + 1) << 16, ((unsigned)y + 1) << 16, 65536L, 0,
                     SLIDEBAR + 1, s, pa, 10, 0, 0, xdim - 1, ydim - 1);
    else
        rotatesprite(((unsigned)x + (65 - xloc)) << 16, ((unsigned)y + 1) << 16, 65536L, 0,
                     SLIDEBAR + 1, s, pa, 10, 0, 0, xdim - 1, ydim - 1);
}

#define TEXTBOX 2495
#define WINDOWBORDER1 2494
#define WINDOWBORDER2 2496
extern char savegame[10][22];
extern unsigned mini_text(unsigned, unsigned, char *, unsigned char, unsigned char);

void dispnames(void)
{
    short x, c = 224;
    for (x = 0; x <= 108; x += 12)
        rotatesprite((c + 91 - 64) << 16, (x + 56) << 16, 65536L, 0, TEXTBOX, 24, 0, 10, 0, 0,
                     xdim - 1, ydim - 1);

    rotatesprite(22 << 16, 97 << 16, 65536L, 0, WINDOWBORDER2, 24, 0, 10, 0, 0, xdim - 1, ydim - 1);
    rotatesprite(180 << 16, 97 << 16, 65536L, 1024, WINDOWBORDER2, 24, 0, 10, 0, 0, xdim - 1,
                 ydim - 1);
    rotatesprite(99 << 16, 50 << 16, 65536L, 512, WINDOWBORDER1, 24, 0, 10, 0, 0, xdim - 1,
                 ydim - 1);
    rotatesprite(103 << 16, 144 << 16, 65536L, 1024 + 512, WINDOWBORDER1, 24, 0, 10, 0, 0, xdim - 1,
                 ydim - 1);

    mini_text(c, 48, savegame[0], 2, 10 + 16);
    mini_text(c, 60, savegame[1], 2, 10 + 16);
    mini_text(c, 72, savegame[2], 2, 10 + 16);
    mini_text(c, 84, savegame[3], 2, 10 + 16);
    mini_text(c, 96, savegame[4], 2, 10 + 16);
    mini_text(c, 108, savegame[5], 2, 10 + 16);
    mini_text(c, 120, savegame[6], 2, 10 + 16);
    mini_text(c, 132, savegame[7], 2, 10 + 16);
    mini_text(c, 144, savegame[8], 2, 10 + 16);
    mini_text(c, 156, savegame[9], 2, 10 + 16);
}

/* Only the attribute at byte 21 and name at byte 30 are read from
 * this search record. Its local stack allocation occupies 288 bytes.
 * DOS 8.3 names fit in the first sixteen bytes of each menu entry.
 * Byte 16 records whether the filter requested directories. */
#define _A_SUBDIR 16
#define _A_NORMAL 0
struct find_t {
    unsigned char reserved[21], attrib, stamp_and_size[8];
    char name[256];
};
extern char subdir_filter[], all_files[];
extern unsigned char menunamecnt;
extern char menuname[256][17];
extern int strcmp(const char *, const char *);
extern char *strcpy(char *, const char *);
extern unsigned _dos_findfirst(const char *, unsigned int, struct find_t *);
extern unsigned _dos_findnext(struct find_t *);
extern void *memcpy(void *, const void *, unsigned);

int getfilenames(char kind[6])
{
    short type;
    struct find_t fileinfo;

    if (strcmp(kind, subdir_filter) == 0) {
        strcpy(kind, all_files);
        if (_dos_findfirst(kind, _A_SUBDIR, &fileinfo) != 0)
            return -1;
        type = 1;
    } else {
        if (_dos_findfirst(kind, _A_NORMAL, &fileinfo) != 0)
            return -1;
        type = 0;
    }
    do {
        if ((type == 0) || ((fileinfo.attrib & _A_SUBDIR) > 0))
            if ((fileinfo.name[0] != '.') || (fileinfo.name[1] != 0)) {
                strcpy(menuname[menunamecnt], fileinfo.name);
                menuname[menunamecnt][16] = type;
                menunamecnt++;
            }
    } while (_dos_findnext(&fileinfo) == 0);

    return 0;
}

/* All seventeen bytes move together, including the directory flag. */
void sortfilenames(void)
{
    char sortbuffer[17];
    long i, j, k;

    for (i = 1; i < menunamecnt; i++)
        for (j = 0; j < i; j++) {
            k = 0;
            while ((menuname[i][k] == menuname[j][k]) && (menuname[i][k] != 0) &&
                   (menuname[j][k] != 0))
                k++;
            if (menuname[i][k] < menuname[j][k]) {
                memcpy(&sortbuffer[0], &menuname[i][0], sizeof(menuname[0]));
                memcpy(&menuname[i][0], &menuname[j][0], sizeof(menuname[0]));
                memcpy(&menuname[j][0], &sortbuffer[0], sizeof(menuname[0]));
            }
        }
}
