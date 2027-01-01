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

/* EPB multiplayer chat assumes a name of at most 31 characters and
 * a typed message of at most 30 characters. */
#include "player.h"

#define MODE_SENDTOWHOM 64
#define MODE_TYPE 16
#define NUMPAGES 1

extern short connecthead, connectpoint2[], myconnectindex;
extern long multimode, quotebot, quotebotgoal, screen_size;
extern char movesperpacket;
extern volatile unsigned char KB_KeyDown[];
extern long sendmessagecommand;
extern char score_text[], recbuf[], player_names[][32], typebuf[], buf[];
extern unsigned char text_changed;
extern char name_separator[], send_prompt[], all_players[], player_number[], abort_text[];
extern char *strcat(char *, const char *);
extern unsigned wrap_strlen(const char *);
extern void sendpacket(long, char *, long), adduserquote(char *);
extern unsigned game_text(unsigned, unsigned, char *, unsigned char, short);
extern unsigned mini_text(unsigned, unsigned, char *, unsigned char, unsigned char);
extern unsigned mini_text_shaded(unsigned, unsigned, char *, unsigned char, unsigned char,
                                 unsigned char);
extern int sprintf(char *, const char *, ...);
extern short strget(short, short, char *, short, short);
extern long KB_KeyWaiting(void);

/* The keyboard routine returns AL with the rest of EAX clear.
 * This caller reads AX, unlike the text entry routine. */
extern int read_chat_key(void);
#pragma aux read_chat_key "KB_Getch_"

void typemode(void)
{
    short ch, hitstate, i, j;

    if (ps[myconnectindex].gm & MODE_SENDTOWHOM) {
        if (sendmessagecommand != -1 || multimode < 3 || movesperpacket == 4) {
            score_text[0] = 4;
            score_text[1] = 0;
            recbuf[0] = 0;
            if (multimode < 3)
                sendmessagecommand = 2;
            strcat(recbuf, player_names[myconnectindex]);
            strcat(recbuf, name_separator);
            strcat(recbuf, typebuf);
            j = wrap_strlen(recbuf);
            recbuf[j] = 0;
            strcat(score_text + 1, recbuf);
            if (sendmessagecommand >= multimode || movesperpacket == 4) {
                for (ch = connecthead; ch >= 0; ch = connectpoint2[ch])
                    if (ch != myconnectindex)
                        sendpacket(ch, score_text, j + 1);
                adduserquote(recbuf);
                quotebot += 8u;
                quotebotgoal = quotebot;
            } else if (sendmessagecommand >= 0)
                sendpacket(sendmessagecommand, score_text, j + 1);
            sendmessagecommand = -1;
            ps[myconnectindex].gm &= ~(MODE_TYPE | MODE_SENDTOWHOM);
        } else if (sendmessagecommand == -1) {
            j = 50;
            game_text(320 >> 1, j, send_prompt, 0, 2 + 8 + 16);
            j += 8;
            for (i = connecthead; i >= 0; i = connectpoint2[i]) {
                if (i == myconnectindex) {
                    mini_text_shaded((320 >> 1) - 40 + 1, j + 1, all_players, 26, 0, 2 + 8 + 16);
                    mini_text((320 >> 1) - 40, (int)j, all_players, 0, 2 + 8 + 16);
                    j += 7;
                } else {
                    sprintf(buf, player_number, (long)i + 1, player_names[i]);
                    mini_text_shaded((320 >> 1) - 40 - 6 + 1, j + 1, buf, 26, 0, 2 + 8 + 16);
                    mini_text((320 >> 1) - 40 - 6, (int)j, buf, 0, 2 + 8 + 16);
                    j += 7;
                }
            }
            mini_text_shaded((320 >> 1) - 40 - 4 + 1, j + 1, abort_text, 26, 0, 2 + 8 + 16);
            mini_text((320 >> 1) - 40 - 4, (int)j, abort_text, 0, 2 + 8 + 16);
            j += 7;
            if (screen_size > 0)
                j = 200 - 45;
            else
                j = 200 - 8;
            game_text(320 >> 1, j, typebuf, 0, 2 + 8 + 16);
            if (KB_KeyWaiting()) {
                i = read_chat_key();
                if (i == 'A' || i == 'a' || i == 13)
                    sendmessagecommand = multimode;
                /* EPB uses OR here, including for the escape key. */
                else if (i >= '1' || i <= (multimode + '1'))
                    sendmessagecommand = i - '1';
                else {
                    sendmessagecommand = multimode;
                    if (i == 27) {
                        ps[myconnectindex].gm &= ~(MODE_TYPE | MODE_SENDTOWHOM);
                        sendmessagecommand = -1;
                    } else
                        typebuf[0] = 0;
                }
                KB_KeyDown[2] = 0;
                KB_KeyDown[3] = 0;
                KB_KeyDown[4] = 0;
                KB_KeyDown[5] = 0;
                KB_KeyDown[6] = 0;
                KB_KeyDown[7] = 0;
                KB_KeyDown[8] = 0;
                KB_KeyDown[9] = 0;
                KB_KeyDown[30] = 0;
                KB_KeyDown[1] = 0;
                KB_KeyDown[28] = 0;
            }
        }
    } else {
        if (screen_size > 0)
            j = 200 - 45;
        else
            j = 200 - 8;
        hitstate = strget(320 >> 1, j, typebuf, 30, 1);
        if (hitstate == 1) {
            KB_KeyDown[28] = 0;
            ps[myconnectindex].gm |= MODE_SENDTOWHOM;
        } else if (hitstate == -1)
            ps[myconnectindex].gm &= ~(MODE_TYPE | MODE_SENDTOWHOM);
        else
            text_changed = NUMPAGES;
    }
}
