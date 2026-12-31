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

/* GAMEDEF.C first pass, adapted to EPB. Script positions are 32-bit words.
 * Preserve the original scan limits and writes after diagnostics. This
 * release parser assumes trusted, CR/LF-terminated input. */
#define NUMKEYWORDS 118
#define NUMOFFIRSTTIMEACTIVE 192
#define NUM_SOUNDS 450
extern char *textptr, *label, tempbuf[], *keyw[], *last_used_text;
extern long *scriptptr, labelcnt, *labelcode, *parsing_actor, *actorscrptr[], last_used_size;
extern unsigned short line_number;
/* Error messages interpret the wrapping 16-bit line count as signed. */
#define DIAGNOSTIC_LINE ((long)(short)line_number)
extern short total_lines, brace_depth;
extern unsigned char error, warning, checking_ifelse, parsing_state, loadfromgrouponly, actortype[];
extern char music_fn[][11][13], env_music_fn[][13], betaname[];
extern char level_file_names[][128], level_names[][33], volume_names[][33], skill_names[][33];
extern long partime[], designertime[], gc, running_speed;
extern char fta_quotes[][64], sounds[][14];
extern short soundps[], soundpe[], soundvo[];
extern char soundpr[], soundm[];
extern char isaltok(char);
extern void getlabel(void), transnum(void);
extern long keyword(void), transword(void);
extern int strcmp(const char *, const char *);
extern int printf(const char *, ...), puts(const char *), toupper(int);
extern int kopen4load(const char *, char);
extern long kfilelength(int), kread(int, void *, long);
extern void kclose(int);
extern char unterminated_comment[], state_reserved[], state_unknown[], ends_unknown[], ends_open[],
    ends_close[], define_reserved[], duplicate_define[], move_reserved[], duplicate_move[],
    include_missing[], include_notice[], ai_reserved[], duplicate_ai[], action_reserved[],
    duplicate_action[], actor_in_state[], actor_in_actor[], user_in_state[], user_in_actor[],
    else_without_if[], excess_close[], volume_length[], skill_length[], level_file_length[],
    level_name_length[], quote_count[], quote_length[], sound_count[], sound_length[],
    enda_unknown[], enda_open[], too_many_errors[];

char parsecommand(void)
{
    long i, j, k, *tempscrptr;
    char done, *origtptr, temp_ifelse_check;
    signed char tw;
    short temp_line_number;
    int fp;

    if (error > 12 || (*textptr == '\0') || (*(textptr + 1) == '\0'))
        return 1;
    tw = transword();
    /* The compiler places the -1 case ahead of the 118 command slots. */
    switch (tw) {
    default:
    case -1:
        return 0;

    /* Skip a block comment and report its opening line on EOF. */
    case 39:
        scriptptr--;
        j = (short)line_number;
        do {
            textptr++;
            if (*textptr == 0x0a)
                line_number++;
            if (*textptr == 0) {
                printf(unterminated_comment, j, label + (labelcnt << 6));
                error++;
                return 0;
            }
        } while (*textptr != '*' || *(textptr + 1) != '/');
        textptr += 2;
        return 0;

    /* Define a state outside actors and states, call it inside. */
    case 17:
        if (parsing_actor == 0 && parsing_state == 0) {
            getlabel();
            scriptptr--;
            labelcode[labelcnt] = (long)scriptptr;
            labelcnt++;
            parsing_state = 1;
            return 0;
        }
        getlabel();
        for (i = 0; i < NUMKEYWORDS; i++)
            if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
                error++;
                printf(state_reserved, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                return 0;
            }
        for (j = 0; j < labelcnt; j++) {
            if (strcmp(label + (j << 6), label + (labelcnt << 6)) == 0) {
                *scriptptr = labelcode[j];
                break;
            }
        }
        if (j == labelcnt) {
            printf(state_unknown, DIAGNOSTIC_LINE, label + (labelcnt << 6));
            error++;
        }
        scriptptr++;
        return 0;
    case 15:
    case 92:
    case 87:
    case 89:
    case 93:
        transnum();
        return 0;

    case 18:
        if (parsing_state == 0) {
            printf(ends_unknown, DIAGNOSTIC_LINE);
            error++;
        }
        if (brace_depth > 0) {
            printf(ends_open, DIAGNOSTIC_LINE);
            error++;
        }
        if (brace_depth < 0) {
            printf(ends_close, DIAGNOSTIC_LINE);
            error++;
        }
        parsing_state = 0;
        return 0;

    /* Define a named number. A duplicate keeps its first value. */
    case 19:
        getlabel();
        for (i = 0; i < NUMKEYWORDS; i++)
            if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
                error++;
                printf(define_reserved, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                return 0;
            }
        for (i = 0; i < labelcnt; i++) {
            if (strcmp(label + (labelcnt << 6), label + (i << 6)) == 0) {
                warning++;
                printf(duplicate_define, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                break;
            }
        }
        transnum();
        if (i == labelcnt) {
            labelcode[labelcnt++] = *(scriptptr - 1);
        }
        scriptptr -= 2;
        return 0;

    /* Fill any omitted palette arguments with zero. */
    case 14:
        for (j = 0; j < 4; j++) {
            if (keyword() == -1)
                transnum();
            else
                break;
        }
        while (j < 4) {
            *scriptptr = 0;
            scriptptr++;
            j++;
        }
        return 0;

    /* The move instruction folds its flags into one word. */
    case 32:
        if (parsing_actor || parsing_state) {
            transnum();
            j = 0;
            while (keyword() == -1) {
                transnum();
                scriptptr--;
                j |= *scriptptr;
            }
            *scriptptr = j;
            scriptptr++;
        } else {
            scriptptr--;
            getlabel();
            for (i = 0; i < NUMKEYWORDS; i++)
                if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
                    error++;
                    printf(move_reserved, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    return 0;
                }
            for (i = 0; i < labelcnt; i++)
                if (strcmp(label + (labelcnt << 6), label + (i << 6)) == 0) {
                    warning++;
                    printf(duplicate_move, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    break;
                }
            if (i == labelcnt)
                labelcode[labelcnt++] = (long)scriptptr;
            for (j = 0; j < 2; j++) {
                if (keyword() >= 0)
                    break;
                transnum();
            }
            for (k = j; k < 2; k++) {
                *scriptptr = 0;
                scriptptr++;
            }
        }
        return 0;

    /* The respawn setting consumes its argument without storing it. */
    case 113:
        scriptptr--;
        transnum();
        scriptptr--;
        k = (long)((unsigned long)*scriptptr - 1);
        return 0;

    /* Gravity and running speed use one-based input. */
    case 112:
        scriptptr--;
        transnum();
        scriptptr--;
        k = (long)((unsigned long)*scriptptr - 1);
        gc = k;
        return 0;
    case 60:
        scriptptr--;
        transnum();
        scriptptr--;
        k = (long)((unsigned long)*scriptptr - 1);
        running_speed = k;
        return 0;

    /* Volume zero selects environment filenames. */
    case 54:
        scriptptr--;
        transnum();
        scriptptr--;
        k = (long)((unsigned long)*scriptptr - 1);
        if (k >= 0) {
            i = 0;
            while (keyword() == -1) {
                while (isaltok(*textptr) == 0) {
                    if (*textptr == 0x0a)
                        line_number++;
                    textptr++;
                    if (*textptr == 0)
                        break;
                }
                j = 0;
                while (isaltok(*(textptr + j))) {
                    music_fn[k][i][j] = textptr[j];
                    j++;
                }
                music_fn[k][i][j] = '\0';
                textptr += j;
                if (i > 9)
                    break;
                i++;
            }
        } else {
            i = 0;
            while (keyword() == -1) {
                while (isaltok(*textptr) == 0) {
                    if (*textptr == 0x0a)
                        line_number++;
                    textptr++;
                    if (*textptr == 0)
                        break;
                }
                j = 0;
                while (isaltok(*(textptr + j))) {
                    env_music_fn[i][j] = textptr[j];
                    j++;
                }
                env_music_fn[i][j] = '\0';
                textptr += j;
                if (i > 9)
                    break;
                i++;
            }
        }
        return 0;

    /* Save the outer parser state while reading an include. */
    case 55:
        scriptptr--;
        while (isaltok(*textptr) == 0) {
            if (*textptr == 0x0a)
                line_number++;
            textptr++;
            if (*textptr == 0)
                break;
        }
        j = 0;
        while (isaltok(*textptr)) {
            tempbuf[j] = *(textptr++);
            j++;
        }
        tempbuf[j] = '\0';
        fp = kopen4load(tempbuf, loadfromgrouponly);
        if (fp == 0) {
            error++;
            printf(include_missing, DIAGNOSTIC_LINE, label + (labelcnt << 6));
            return 0;
        }
        j = kfilelength(fp);
        printf(include_notice, tempbuf);
        temp_line_number = line_number;
        line_number = 1;
        temp_ifelse_check = checking_ifelse;
        checking_ifelse = 0;
        origtptr = textptr;
        textptr = last_used_text + last_used_size;
        *(textptr + j) = 0;
        kread(fp, (char *)textptr, j);
        kclose(fp);
        do
            done = parsecommand();
        while (done == 0);
        textptr = origtptr;
        total_lines += line_number;
        line_number = temp_line_number;
        checking_ifelse = temp_ifelse_check;
        return 0;

    /* AI declarations store two words and an optional flag mask. */
    case 24:
        if (parsing_actor || parsing_state)
            transnum();
        else {
            scriptptr--;
            getlabel();
            for (i = 0; i < NUMKEYWORDS; i++)
                if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
                    error++;
                    printf(ai_reserved, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    return 0;
                }
            for (i = 0; i < labelcnt; i++)
                if (strcmp(label + (labelcnt << 6), label + (i << 6)) == 0) {
                    warning++;
                    printf(duplicate_ai, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    break;
                }
            if (i == labelcnt)
                labelcode[labelcnt++] = (long)scriptptr;
            for (j = 0; j < 3; j++) {
                if (keyword() >= 0)
                    break;
                if (j == 2) {
                    k = 0;
                    while (keyword() == -1) {
                        transnum();
                        scriptptr--;
                        k |= *scriptptr;
                    }
                    *scriptptr = k;
                    scriptptr++;
                    return 0;
                } else
                    transnum();
            }
            for (k = j; k < 3; k++) {
                *scriptptr = 0;
                scriptptr++;
            }
        }
        return 0;

    /* An action declaration reserves five words. */
    case 7:
        if (parsing_actor || parsing_state)
            transnum();
        else {
            scriptptr--;
            getlabel();
            for (i = 0; i < NUMKEYWORDS; i++)
                if (strcmp(label + (labelcnt << 6), keyw[i]) == 0) {
                    error++;
                    printf(action_reserved, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    return 0;
                }
            for (i = 0; i < labelcnt; i++)
                if (strcmp(label + (labelcnt << 6), label + (i << 6)) == 0) {
                    warning++;
                    printf(duplicate_action, DIAGNOSTIC_LINE, label + (labelcnt << 6));
                    break;
                }
            if (i == labelcnt)
                labelcode[labelcnt++] = (long)scriptptr;
            for (j = 0; j < 5; j++) {
                if (keyword() >= 0)
                    break;
                transnum();
            }
            for (k = j; k < 5; k++) {
                *scriptptr = 0;
                scriptptr++;
            }
        }
        return 0;

    /* Actor header and optional flags. */
    case 1:
        if (parsing_state) {
            printf(actor_in_state, DIAGNOSTIC_LINE);
            error++;
        }
        if (parsing_actor) {
            printf(actor_in_actor, DIAGNOSTIC_LINE);
            error++;
        }
        brace_depth = 0;
        scriptptr--;
        parsing_actor = scriptptr;
        transnum();
        scriptptr--;
        actorscrptr[*scriptptr] = parsing_actor;
        for (j = 0; j < 4; j++) {
            *(parsing_actor + j) = 0;
            if (j == 3) {
                j = 0;
                while (keyword() == -1) {
                    transnum();
                    scriptptr--;
                    j |= *scriptptr;
                }
                *scriptptr = j;
                scriptptr++;
                break;
            } else {
                if (keyword() >= 0) {
                    scriptptr += (4 - j);
                    break;
                }
                transnum();
                *(parsing_actor + j) = *(scriptptr - 1);
            }
        }
        checking_ifelse = 0;
        return 0;

    /* User actors also provide the actor type. */
    case 98:
        if (parsing_state) {
            printf(user_in_state, DIAGNOSTIC_LINE);
            error++;
        }
        if (parsing_actor) {
            printf(user_in_actor, DIAGNOSTIC_LINE);
            error++;
        }
        brace_depth = 0;
        scriptptr--;
        parsing_actor = scriptptr;
        transnum();
        scriptptr--;
        j = *scriptptr;
        transnum();
        scriptptr--;
        actorscrptr[*scriptptr] = parsing_actor;
        actortype[*scriptptr] = j;
        for (j = 0; j < 4; j++) {
            *(parsing_actor + j) = 0;
            if (j == 3) {
                j = 0;
                while (keyword() == -1) {
                    transnum();
                    scriptptr--;
                    j |= *scriptptr;
                }
                *scriptptr = j;
                scriptptr++;
                break;
            } else {
                if (keyword() >= 0) {
                    scriptptr += (4 - j);
                    break;
                }
                transnum();
                *(parsing_actor + j) = *(scriptptr - 1);
            }
        }
        checking_ifelse = 0;
        return 0;
    case 11:
    case 13:
    case 25:
    case 31:
    case 40:
    case 52:
    case 69:
    case 74:
    case 77:
    case 80:
    case 86:
    case 88:
    case 68:
    case 100:
    case 101:
    case 102:
    case 103:
    case 105:
    case 110:
        transnum();
        return 0;
    case 2:
    case 23:
    case 28:
    case 99:
    case 37:
    case 48:
    case 58:
        transnum();
        transnum();
        break;
    case 50:
        transnum();
        transnum();
        transnum();
        transnum();
        transnum();
        break;

    /* Backpatch the branch after parsing the else command. */
    case 10:
        if (checking_ifelse) {
            checking_ifelse--;
            tempscrptr = scriptptr;
            scriptptr++;
            parsecommand();
            *tempscrptr = (long)scriptptr;
        } else {
            scriptptr--;
            error++;
            printf(else_without_if, DIAGNOSTIC_LINE);
        }
        return 0;

    /* A two-argument condition falls through both operand groups. */
    case 75:
        transnum();
        /* fall through */
    case 3:
    case 8:
    case 9:
    case 21:
    case 33:
    case 34:
    case 35:
    case 41:
    case 46:
    case 53:
    case 56:
    case 59:
    case 62:
    case 72:
    case 73:
    case 78:
    case 85:
    case 94:
    case 111:
        transnum();
        /* fall through */
    case 43:
    case 44:
    case 49:
    case 5:
    case 6:
    case 27:
    case 26:
    case 45:
    case 51:
    case 63:
    case 64:
    case 65:
    case 67:
    case 70:
    case 71:
    case 81:
    case 82:
    case 90:
    case 91:
    case 109:
    case 115:
        if (tw == 51) {
            j = 0;
            do {
                transnum();
                scriptptr--;
                j |= *scriptptr;
            } while (keyword() == -1);
            *scriptptr = j;
            scriptptr++;
        }
        tempscrptr = scriptptr;
        scriptptr++;
        do {
            /* Skip comments between the condition and its command. */
            j = keyword();
            if (j == 20 || j == 39)
                parsecommand();
        } while (j == 20 || j == 39);
        parsecommand();
        *tempscrptr = (long)scriptptr;
        checking_ifelse++;
        return 0;

    /* Parse a block through its matching close. */
    case 29:
        brace_depth++;
        do
            done = parsecommand();
        while (done == 0);
        return 0;
    case 30:
        brace_depth--;
        if (brace_depth < 0) {
            printf(excess_close, DIAGNOSTIC_LINE);
            error++;
        }
        return 1;
    case 76:
        scriptptr--;
        j = 0;
        while (*textptr != 0x0a) {
            betaname[j] = *textptr;
            j++;
            textptr++;
        }
        betaname[j] = 0;
        return 0;
    case 20:
        scriptptr--;
        while (*textptr != 0x0a)
            textptr++;
        return 0;

    /* Volume and skill names replace the final CR with a terminator. */
    case 107:
        scriptptr--;
        transnum();
        scriptptr--;
        j = *scriptptr;
        while (*textptr == ' ')
            textptr++;
        i = 0;
        while (*textptr != 0x0a) {
            volume_names[j][i] = toupper(*textptr);
            textptr++, i++;
            if (i >= 32) {
                printf(volume_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != 0x0a)
                    textptr++;
                break;
            }
        }
        volume_names[j][i - 1] = '\0';
        return 0;
    case 108:
        scriptptr--;
        transnum();
        scriptptr--;
        j = *scriptptr;
        while (*textptr == ' ')
            textptr++;
        i = 0;
        while (*textptr != 0x0a) {
            skill_names[j][i] = toupper(*textptr);
            textptr++, i++;
            if (i >= 32) {
                printf(skill_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != 0x0a)
                    textptr++;
                break;
            }
        }
        skill_names[j][i - 1] = '\0';
        return 0;

    /* Level times are in ticks at 26 Hz. */
    case 0:
        scriptptr--;
        transnum();
        scriptptr--;
        j = *scriptptr;
        transnum();
        scriptptr--;
        k = *scriptptr;
        while (*textptr == ' ')
            textptr++;
        i = 0;
        while (*textptr != ' ' && *textptr != 0x0a) {
            level_file_names[j * 11 + k][i] = *textptr;
            textptr++, i++;
            if (i > 127) {
                printf(level_file_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != ' ')
                    textptr++;
                break;
            }
        }
        /* The filename terminator goes to the level-name table. */
        ((char *)level_names)[(j * 11 + k) * 33 + i - 1] = '\0';
        while (*textptr == ' ')
            textptr++;
        partime[j * 11 + k] = (((*(textptr + 0) - '0') * 10 + (*(textptr + 1) - '0')) * 26 * 60) +
                              (((*(textptr + 3) - '0') * 10 + (*(textptr + 4) - '0')) * 26);
        textptr += 5;
        while (*textptr == ' ')
            textptr++;
        designertime[j * 11 + k] =
            (((*(textptr + 0) - '0') * 10 + (*(textptr + 1) - '0')) * 26 * 60) +
            (((*(textptr + 3) - '0') * 10 + (*(textptr + 4) - '0')) * 26);
        textptr += 5;
        while (*textptr == ' ')
            textptr++;
        i = 0;
        while (*textptr != 0x0a) {
            level_names[j * 11 + k][i] = toupper(*textptr);
            textptr++, i++;
            if (i >= 32) {
                printf(level_name_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != 0x0a)
                    textptr++;
                break;
            }
        }
        level_names[j * 11 + k][i - 1] = '\0';
        return 0;

    /* Quote text keeps the CR. */
    case 79:
        scriptptr--;
        transnum();
        k = *(scriptptr - 1);
        if (k >= NUMOFFIRSTTIMEACTIVE) {
            printf(quote_count, DIAGNOSTIC_LINE, NUMOFFIRSTTIMEACTIVE);
            error++;
        }
        scriptptr--;
        i = 0;
        while (*textptr == ' ')
            textptr++;
        while (*textptr != 0x0a) {
            fta_quotes[k][i] = *textptr;
            textptr++, i++;
            if (i >= 64) {
                printf(quote_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != 0x0a)
                    textptr++;
                break;
            }
        }
        /* A 64-byte quote also clears the next slot's first byte. */
        ((char *)fta_quotes)[k * 64 + i] = '\0';
        return 0;

    /* A filename and five numeric sound attributes. */
    case 57:
        scriptptr--;
        transnum();
        k = *(scriptptr - 1);
        if (k >= NUM_SOUNDS) {
            printf(sound_count, DIAGNOSTIC_LINE, NUM_SOUNDS);
            error++;
        }
        scriptptr--;
        i = 0;
        while (*textptr == ' ')
            textptr++;
        while (*textptr != ' ') {
            sounds[k][i] = *textptr;
            textptr++, i++;
            if (i >= 13) {
                puts(sounds[k]);
                printf(sound_length, DIAGNOSTIC_LINE);
                error++;
                while (*textptr != ' ')
                    textptr++;
                break;
            }
        }
        sounds[k][i] = '\0';
        transnum();
        soundps[k] = *(scriptptr - 1);
        scriptptr--;
        transnum();
        soundpe[k] = *(scriptptr - 1);
        scriptptr--;
        transnum();
        soundpr[k] = *(scriptptr - 1);
        scriptptr--;
        transnum();
        soundm[k] = *(scriptptr - 1);
        scriptptr--;
        transnum();
        soundvo[k] = *(scriptptr - 1);
        scriptptr--;
        return 0;

    case 4:
        if (parsing_actor == 0) {
            printf(enda_unknown, DIAGNOSTIC_LINE);
            error++;
        }
        if (brace_depth > 0) {
            printf(enda_open, DIAGNOSTIC_LINE);
            error++;
        }
        parsing_actor = 0;
        return 0;
    case 12:
    case 16:
    case 84:
    case 22:
    case 36:
    case 38:
    case 42:
    case 47:
    case 61:
    case 66:
    case 83:
    case 95:
    case 96:
    case 97:
    case 104:
    case 106:
    case 114:
    case 116:
    case 117:
        return 0;
    }
    return 0;
}

void passone(void)
{
    while (parsecommand() == 0)
        ;
    if ((error + warning) > 12)
        puts(too_many_errors);
}
