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

/* GAMEDEF.C token readers, adapted to EPB. */
extern unsigned char _IsTable[];
#define isalnum(c) (_IsTable[(unsigned char)((c) + 1)] & 0xe0)
extern unsigned short line_number;
/* Error messages interpret the wrapping 16-bit line count as signed. */
#define DIAGNOSTIC_LINE ((long)(short)line_number)
extern char ispecial(char), isaltok(char);

/* Both executables scan all 118 slots. The shipped table has a joined
 * spelling at 113 followed by four zero pointers. Preserve the full scan. */
#define NUMKEYWORDS 118
extern char *textptr, *label, tempbuf[], *keyw[];
extern long *scriptptr, labelcnt, *labelcode;
extern unsigned char error;
extern char incfscore_word[];
extern char open_brace_error[], close_brace_error[], line_comment_error[], block_open_error[],
    block_close_error[], keyword_error[], reserved_error[], parameter_error[];
extern int strcmp(const char *, const char *);
extern int printf(const char *, ...);
extern long atol(const char *);
#define isdigit(c) (_IsTable[(unsigned char)((c) + 1)] & 0x20)

void getlabel(void)
{
    long i;

    while (isalnum(*textptr) == 0) {
        if (*textptr == 0x0a)
            line_number++;
        textptr++;
        if (*textptr == 0)
            return;
    }

    i = 0;
    while (ispecial(*textptr) == 0)
        label[(labelcnt << 6) + i++] = *(textptr++);

    label[(labelcnt << 6) + i] = 0;
}

long keyword(void)
{
    long i;
    char *temptextptr;

    temptextptr = textptr;

    while (isaltok(*temptextptr) == 0) {
        temptextptr++;
        if (*temptextptr == 0)
            return 0;
    }

    i = 0;
    while (isaltok(*temptextptr)) {
        tempbuf[i] = *(temptextptr++);
        i++;
    }
    tempbuf[i] = 0;

    for (i = 0; i < NUMKEYWORDS; i++)
        if (strcmp(tempbuf, keyw[i]) == 0)
            return i;

    return -1;
}

long transword(void)
{
    long i, l;

    while (isaltok(*textptr) == 0) {
        if (*textptr == 0x0a)
            line_number++;
        if (*textptr == 0)
            return -1;
        textptr++;
    }

    l = 0;
    while (isaltok(*(textptr + l))) {
        tempbuf[l] = textptr[l];
        l++;
    }
    tempbuf[l] = 0;

    for (i = 0; i < NUMKEYWORDS; i++) {
        if (strcmp(tempbuf, keyw[i]) == 0) {
            *scriptptr = i;
            textptr += l;
            scriptptr++;
            return i;
        }
        /* The original compares addresses. These buffers are distinct. */
        if (tempbuf == incfscore_word)
            return NUMKEYWORDS - 1;
    }

    textptr += l;

    if (tempbuf[0] == '{' && tempbuf[1] != 0)
        printf(open_brace_error, DIAGNOSTIC_LINE, tempbuf + 1);
    else if (tempbuf[0] == '}' && tempbuf[1] != 0)
        printf(close_brace_error, DIAGNOSTIC_LINE, tempbuf + 1);
    else if (tempbuf[0] == '/' && tempbuf[1] == '/' && tempbuf[2] != 0)
        printf(line_comment_error, DIAGNOSTIC_LINE, tempbuf + 2);
    else if (tempbuf[0] == '/' && tempbuf[1] == '*' && tempbuf[2] != 0)
        printf(block_open_error, DIAGNOSTIC_LINE, tempbuf + 2);
    else if (tempbuf[0] == '*' && tempbuf[1] == '/' && tempbuf[2] != 0)
        printf(block_close_error, DIAGNOSTIC_LINE, tempbuf + 2);
    else
        printf(keyword_error, DIAGNOSTIC_LINE, tempbuf);

    error++;
    return -1;
}

void transnum(void)
{
    long i, l;

    while (isaltok(*textptr) == 0) {
        if (*textptr == 0x0a)
            line_number++;
        textptr++;
        if (*textptr == 0)
            return;
    }

    l = 0;
    while (isaltok(*(textptr + l))) {
        tempbuf[l] = textptr[l];
        l++;
    }
    tempbuf[l] = 0;

    /* Check the current label even for a numeric argument. A reserved
     * label advances the input here and continues into value lookup. */
    for (i = 0; i < NUMKEYWORDS; i++)
        if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
            error++;
            printf(reserved_error, DIAGNOSTIC_LINE, label + (labelcnt << 6));
            textptr += l;
        }

    for (i = 0; i < labelcnt; i++) {
        if (strcmp(tempbuf, label + (i << 6)) == 0) {
            *scriptptr = labelcode[i];
            scriptptr++;
            textptr += l;
            return;
        }
    }

    if (isdigit(*textptr) == 0 && *textptr != '-') {
        printf(parameter_error, DIAGNOSTIC_LINE, tempbuf);
        error++;
        textptr += l;
        return;
    }

    *scriptptr = atol(textptr);
    scriptptr++;

    textptr += l;
}
