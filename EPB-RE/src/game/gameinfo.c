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

/* Adapted from Enhanced Duke GAME.C. EPB sends three messages and
 * retains the original DOS media tests. */
#include "player.h"
extern short myconnectindex, numplayers, connecthead, connectpoint2[];
extern char local_name[], player_names[][32], buf[];
extern long wchoice[][17];
extern char media_message[], debug_mode[], debug_file[], debug_format[];
extern unsigned char media_missing;
extern void waitforeverybody(void), getpackets(void), trigger_handler(const char *);
extern void sendpacket(long, char *, long);
extern int toupper(int);
struct File;
extern struct File *fopen(const char *, const char *);
extern int fclose(struct File *), fprintf(struct File *, const char *, ...);

/* The DOS name fits 31 characters. The connected list is valid and
 * the local player table starts cleared. The three packet types carry
 * the uppercase name and version, weapon preferences and aiming mode. */
void getnames(void)
{
    short i, j;

    for (i = 0; local_name[i]; i++) {
        player_names[myconnectindex][i] = toupper(local_name[i]);
        buf[i + 2] = toupper(local_name[i]);
    }
    if (numplayers > 1) {
        buf[0] = 6;
        buf[1] = 117;
        buf[i + 2] = 0;
        i += 3;
        for (j = connecthead; j >= 0; j = connectpoint2[j])
            if (j != myconnectindex)
                sendpacket(j, buf, i);
        i = 1;
        buf[0] = 9;
        for (j = 0; j < 10; j++) {
            wchoice[myconnectindex][j] = wchoice[0][j];
            buf[i++] = wchoice[0][j];
        }
        waitforeverybody();
        for (j = connecthead; j >= 0; j = connectpoint2[j])
            if (j != myconnectindex)
                sendpacket(j, buf, 11);
        buf[0] = 10;
        buf[1] = ps[0].aim_mode;
        ps[myconnectindex].aim_mode = ps[0].aim_mode;
        for (j = connecthead; j >= 0; j = connectpoint2[j])
            if (j != myconnectindex)
                sendpacket(j, buf, 2);
        getpackets();
    }
    if (media_missing == 1 && numplayers < 2)
        trigger_handler(media_message);
}

/* The diagnostic stream is already present and writable. */
void writestring(long x, long y, long z, short ang, long vx, long vy, long vz)
{
    struct File *fp = fopen(debug_file, debug_mode);
    fprintf(fp, debug_format, x, y, z, (long)ang, vx, vy, vz);
    fclose(fp);
}

/* Only the fields used by the three MSCDEX calls are named here.
 * The 32-bit interrupt service supplies the low result words on return. */
struct Registers {
    unsigned short ax, ax_hi, bx, bx_hi, cx, cx_hi;
    unsigned long other[4];
};

struct Segments {
    unsigned short es, cs, ss, ds, fs, gs;
};
extern int int386(int, struct Registers *, struct Registers *);
extern int int386x(int, struct Registers *, struct Registers *, struct Segments *);
extern int open(const char *, int, ...), close(int), fscanf(struct File *, const char *, ...);
extern long filelength(int);
extern char *strcat(char *, const char *);
extern char media_ini[], media_read[], media_drive[], media_name[];
extern unsigned short FP_SEG(const void __far *);
#pragma aux FP_SEG = parm caller [eax dx] value [dx];

/* Retain all original drive, media and file length checks. */
char testcd(char *filename)
{
    short drive;
    int file;
    long length;
    struct Registers in, out;
    struct Segments seg;
    drive = toupper(*filename) - 'A';
    in.ax = 0x1500;
    in.bx = 0;
    int386(0x2f, &in, &out);
    if (!out.bx)
        return 1;
    in.ax = 0x150b;
    in.bx = 0;
    in.cx = drive;
    int386(0x2f, &in, &out);
    if (!out.ax || out.bx != 0xadad)
        return 1;
    in.ax = 0x1502;
    in.bx = (unsigned short)(unsigned long)buf;
    seg.es = FP_SEG(buf);
    in.cx = drive;
    int386x(0x2f, &in, &out, &seg);
    if ((unsigned char)out.ax == 0 || (unsigned char)out.ax == 30)
        return 1;
    file = open(filename, 0, 0x100);
    if (file < 0)
        return 1;
    length = filelength(file);
    close(file);
    return length != 0x1c9c0004L;
}

/* If the INI opens, DOS installation supplies one nonempty drive
 * token with space for the filename and terminator in the buffer. */
void copyprotect(void)
{
    struct File *fp;
    char filename[256];
    media_missing = 0;
    fp = fopen(media_ini, media_read);
    if (!fp) {
        media_missing = 1;
        return;
    }
    fscanf(fp, media_drive, filename);
    fclose(fp);
    strcat(filename, media_name);
    if (testcd(filename))
        media_missing = 1;
}
