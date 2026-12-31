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

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* GAMEDEF.C script loading, adapted to EPB. The clearbuf register
 * contract below follows Build's PRAGMAS.H, as in mapcopy.h. */
#include "actors.h"
#include "mapclear.h"

extern void clearbuf(void *, long, long);
#pragma aux clearbuf = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx];

#define NUM_DEFAULT_CONS 3
typedef struct stream FILE;
extern char *defaultcons[], con_write_mode[];
extern int kopen4load(const char *, char);
extern long kfilelength(int), kread(int, void *, long);
extern void kclose(int);
extern FILE *fopen(const char *, const char *);
extern int fclose(FILE *);
extern unsigned fwrite(const void *, unsigned, unsigned, FILE *);

#define MAXSPRITES 4096
extern int SafeFileExists(const char *);
extern void passone(void), gameexit(char *);
extern void KB_FlushKeyboardQueue(void);
extern long KB_KeyWaiting(void);
extern char KB_Getch(void);
extern int puts(const char *), printf(const char *, ...), sprintf(char *, const char *, ...);
extern char buf[], *last_used_text, *textptr;
extern long groupfile, *actorscrptr[], *scriptptr, script[], last_used_size, labelcnt;
extern unsigned char actortype[], warning, error, loadfromgrouponly;
extern unsigned short line_number;
extern short total_lines;
extern char missing_external[], copy_question[], yes[], missing_con[], compiling[], found_errors[],
    backup_warning[], warning_question[], warning_defaults[], con_error[], backup_error[],
    error_question[], error_defaults[], quit_text[], code_size[];

/* Keep the original order, -1 stream test and asymmetric cleanup.
 * The three output names come from EPB's default script table. */
void copydefaultcons(void)
{
    long i, fs, fpi;
    FILE *fpo;

    for (i = 0; i < NUM_DEFAULT_CONS; i++) {
        fpi = kopen4load(defaultcons[i], 1);
        fpo = fopen(defaultcons[i], con_write_mode);
        if (fpi == 0) {
            if (fpo == (FILE *)-1)
                fclose(fpo);
            continue;
        }
        if (fpo == (FILE *)-1) {
            if (fpi == 0)
                kclose(fpi);
            continue;
        }
        fs = kfilelength(fpi);
        kread(fpi, &hittype[0], fs);
        fwrite(&hittype[0], fs, 1, fpo);
        kclose(fpi);
        fclose(fpo);
    }
}

void loadefs(char *filenam, char *mptr)
{
    int i;
    long fs, fp;

    if (!SafeFileExists(filenam) && loadfromgrouponly == 0) {
        puts(missing_external);
        puts(copy_question);
        KB_FlushKeyboardQueue();
        while (KB_KeyWaiting())
            ;
        i = KB_Getch();
        if (i == 'y' || i == 'Y') {
            puts(yes);
            copydefaultcons();
        }
    }
    fp = kopen4load(filenam, loadfromgrouponly);
    if (fp == 0) {
        if (loadfromgrouponly == 1) {
            gameexit(missing_con);
        }
        loadfromgrouponly = 1;
        return;
    } else {
        printf(compiling, filenam);
        fs = kfilelength(fp);
        last_used_text = textptr = (char *)mptr;
        last_used_size = fs;
        kread(fp, (char *)textptr, fs);
        kclose(fp);
    }

    /* The compiler expects the final CR/LF and cuts off both bytes. */
    textptr[fs - 2] = 0;
    clearbuf(actorscrptr, MAXSPRITES, 0L);
    clearbufbyte(actortype, MAXSPRITES, 0L);
    labelcnt = 0;
    scriptptr = script + 1;
    warning = 0;
    error = 0;
    line_number = 1;
    total_lines = 0;
    passone();
    *script = (long)scriptptr;
    if (warning | error)
        printf(found_errors, warning, error);

    if (error == 0 && warning != 0) {
        if (groupfile != -1 && loadfromgrouponly == 0) {
            printf(backup_warning, filenam);
            puts(warning_question);
            puts(warning_defaults);
            KB_FlushKeyboardQueue();
            while (KB_KeyWaiting())
                ;
            i = KB_Getch();
            if (i == 'y' || i == 'Y') {
                loadfromgrouponly = 1;
                puts(yes);
                return;
            }
        }
    }

    if (error) {
        if (loadfromgrouponly) {
            /* Only retail exits here. The update leaves the formatted text. */
            sprintf(buf, con_error, filenam);
#ifndef GAME_UPDATE
            gameexit(buf);
#endif
        } else {
            if (groupfile != -1 && loadfromgrouponly == 0) {
                printf(backup_error, filenam);
                puts(error_question);
                puts(error_defaults);
                KB_FlushKeyboardQueue();
                /* Unlike the warning prompt this one waits for input. */
                while (!KB_KeyWaiting())
                    ;
                i = KB_Getch();
                if (i == 'y' || i == 'Y') {
                    puts(yes);
                    loadfromgrouponly = 1;
                    return;
                } else
                    gameexit(quit_text);
            }
        }
    } else {
        total_lines += line_number;
        printf(code_size, (long)((scriptptr - script) << 2) - 4, labelcnt);
    }
}
