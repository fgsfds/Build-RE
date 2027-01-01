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

#include "actors.h"

#define MODE_MENU 1
#define MODE_TYPE 16
#define MODE_EOL 8
#define MODE_RESTART 32
#define MAXSECTORS 1024
#define MAXWALLS 8192
#define NUMCHEATCODES 26
#define MAX_WEAPONS 17
#ifdef GAME_UPDATE
#define PISTOL_WEAPON 9
#define GROW_WEAPON 19
#else
#define PISTOL_WEAPON 6
#define GROW_WEAPON 16
#endif

extern short myconnectindex, numplayers, connecthead, connectpoint2[], screenpeek, numsectors;

/* The fixed table permits at most nine alphanumeric characters
 * in a match. Unmatched prefixes immediately leave entry mode. */
extern char cheatbuf[10], cheatbuflen, cheatquotes[NUMCHEATCODES][14];
extern char score_text[], cashman;
extern unsigned char debug_on, clipping, god, eog, actor_tog, showallmap;
extern unsigned char show2dsector[128], show2dwall[1024], status_changed, text_changed;
extern long max_ammo[], max_player_health;
extern long coords_enabled, tickrate, cameraclock, cameradist, recstat;
extern long player_skill, volume_number, level_number, m_player_skill, m_volume_number,
    m_level_number;
extern long m_monsters_off, m_respawn_monsters, m_respawn_items, m_respawn_inventory, m_coop,
    m_marker, m_ffire;
extern volatile long totalclock;
extern volatile unsigned char KB_KeyDown[];
extern long KB_KeyWaiting(void);
extern char KB_Getch(void);
extern int tolower(int);
extern void KB_FlushKeyboardQueue(void);
extern void FTA(short, struct Player *), addammo(short, struct Player *, short);
extern void sendpacket(long, char *, long);
extern void operatesectors(short, short), operateforcefields(short, short);

void cheats(void)
{
    short ch, i, j, k, weapon;

    if ((ps[myconnectindex].gm & MODE_TYPE) || (ps[myconnectindex].gm & MODE_MENU))
        return;

    if (ps[myconnectindex].cheat_phase == 1) {
        while (KB_KeyWaiting()) {
            ch = KB_Getch();
            ch = tolower(ch);
            if (!((ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9'))) {
                ps[myconnectindex].cheat_phase = 0;
                return;
            }
            cheatbuf[cheatbuflen++] = ch;
            cheatbuf[cheatbuflen] = 0;
            if (cheatbuflen > 11) {
                ps[myconnectindex].cheat_phase = 0;
                return;
            }
            for (k = 0; k < NUMCHEATCODES; k++) {
                for (j = 0; j < cheatbuflen; j++) {
                    if (cheatbuf[j] == cheatquotes[k][j] ||
                        (cheatquotes[k][j] == '#' && ch >= '0' && ch <= '9')) {
                        if (cheatquotes[k][j + 1] == 0)
                            goto FOUNDCHEAT;
                        if (j == cheatbuflen - 1)
                            return;
                    } else
                        break;
                }
            }
            ps[myconnectindex].cheat_phase = 0;
            return;

        FOUNDCHEAT:
            switch (k) {
            case 21:
                j = 0;
                for (weapon = PISTOL_WEAPON; weapon < MAX_WEAPONS - j; weapon++) {
                    addammo(weapon, &ps[myconnectindex], max_ammo[weapon]);
                    ps[myconnectindex].gotweapon[weapon] = 1;
                }
                KB_FlushKeyboardQueue();
                ps[myconnectindex].cheat_phase = 0;
                FTA(119, &ps[myconnectindex]);
                return;

            case 22:
                KB_FlushKeyboardQueue();
                ps[myconnectindex].cheat_phase = 0;
                ps[myconnectindex].steroids_amount = 400;
                ps[myconnectindex].heat_amount = 1200;
                ps[myconnectindex].boot_amount = 200;
                ps[myconnectindex].shield_amount = 100;
                ps[myconnectindex].scuba_amount = 6400;
                ps[myconnectindex].holoduke_amount = 2400;
                ps[myconnectindex].jetpack_amount = 1600;
                ps[myconnectindex].firstaid_amount = max_player_health;
                FTA(120, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                return;

            case 23:
                ps[myconnectindex].got_access = 7;
                KB_FlushKeyboardQueue();
                ps[myconnectindex].cheat_phase = 0;
                FTA(121, &ps[myconnectindex]);
                return;

            case 24:
                debug_on = 1 - debug_on;
                KB_FlushKeyboardQueue();
                ps[myconnectindex].cheat_phase = 0;
                break;

            case 20:
                clipping = 1 - clipping;
                KB_FlushKeyboardQueue();
                ps[myconnectindex].cheat_phase = 0;
                FTA(112 + clipping, &ps[myconnectindex]);
                return;

            case 15:
                ps[myconnectindex].gm = MODE_EOL;
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 19:
                FTA(79, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_KeyDown[49] = 0;
                return;

            case 0:
            case 18:
                god = 1 - god;
                if (god) {
                    status_changed = 1;
                    text_changed = 1;
                    sprite[ps[myconnectindex].i].cstat = 257;
                    hittype[ps[myconnectindex].i].temp_data[0] = 0;
                    hittype[ps[myconnectindex].i].temp_data[1] = 0;
                    hittype[ps[myconnectindex].i].temp_data[2] = 0;
                    hittype[ps[myconnectindex].i].temp_data[3] = 0;
                    hittype[ps[myconnectindex].i].temp_data[4] = 0;
                    hittype[ps[myconnectindex].i].temp_data[5] = 0;
                    sprite[ps[myconnectindex].i].hitag = 0;
                    sprite[ps[myconnectindex].i].lotag = 0;
                    sprite[ps[myconnectindex].i].pal = ps[myconnectindex].palookup;
                    FTA(17, &ps[myconnectindex]);
                } else {
                    god = 0;
                    sprite[ps[myconnectindex].i].extra = max_player_health;
                    hittype[ps[myconnectindex].i].extra = -1;
                    ps[myconnectindex].last_extra = max_player_health;
                    FTA(18, &ps[myconnectindex]);
                }
                sprite[ps[myconnectindex].i].extra = max_player_health;
                hittype[ps[myconnectindex].i].extra = 0;
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 1:
                j = 0;
                for (weapon = PISTOL_WEAPON; weapon < MAX_WEAPONS - j; weapon++)
                    ps[myconnectindex].gotweapon[weapon] = 1;
                for (weapon = PISTOL_WEAPON; weapon < (MAX_WEAPONS - j); weapon++)
                    addammo(weapon, &ps[myconnectindex], max_ammo[weapon]);
                /* The update writes the overlapping upper slot. */
                ps[myconnectindex].ammo_amount[GROW_WEAPON] = 50;
                ps[myconnectindex].steroids_amount = 400;
                ps[myconnectindex].heat_amount = 1200;
                ps[myconnectindex].boot_amount = 200;
                ps[myconnectindex].shield_amount = 100;
                ps[myconnectindex].scuba_amount = 6400;
                ps[myconnectindex].holoduke_amount = 2400;
                ps[myconnectindex].jetpack_amount = 1600;
                ps[myconnectindex].firstaid_amount = max_player_health;
                ps[myconnectindex].got_access = 7;
                FTA(5, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                ps[myconnectindex].inven_icon = 1;
                return;

            case 2:
            case 10:
                if (k == 2) {
                    short volnume, levnume;
                    volnume = cheatbuf[6] - '0';
                    levnume = (cheatbuf[7] - '0') * 10 + (cheatbuf[8] - '0');
                    volnume--;
                    levnume--;
                    if (volnume > 4) {
                        ps[myconnectindex].cheat_phase = 0;
                        KB_FlushKeyboardQueue();
                        return;
                    } else if (volnume == 0) {
                        if (levnume > 5) {
                            ps[myconnectindex].cheat_phase = 0;
                            KB_FlushKeyboardQueue();
                            return;
                        }
                    } else {
                        if (levnume >= 11) {
                            ps[myconnectindex].cheat_phase = 0;
                            KB_FlushKeyboardQueue();
                            return;
                        }
                    }
                    m_volume_number = volume_number = volnume;
                    m_level_number = level_number = levnume;
                } else
                    m_player_skill = player_skill = cheatbuf[5] - '1';
                if (numplayers > 1 && myconnectindex == connecthead) {
                    score_text[0] = 5;
                    score_text[1] = m_level_number;
                    score_text[2] = m_volume_number;
                    score_text[3] = m_player_skill;
                    score_text[4] = m_monsters_off;
                    score_text[5] = m_respawn_monsters;
                    score_text[6] = m_respawn_items;
                    score_text[7] = m_respawn_inventory;
                    score_text[8] = m_coop;
                    score_text[9] = m_marker;
                    score_text[10] = m_ffire;
                    for (i = connecthead; i >= 0; i = connectpoint2[i])
                        sendpacket(i, score_text, 11);
                } else
                    ps[myconnectindex].gm |= MODE_RESTART;
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 3:
                ps[myconnectindex].cheat_phase = 0;
                coords_enabled = 1u - coords_enabled;
                KB_FlushKeyboardQueue();
                return;

            case 4:
                if (ps[myconnectindex].over_shoulder_on)
                    ps[myconnectindex].over_shoulder_on = 0;
                else {
                    ps[myconnectindex].over_shoulder_on = 1;
                    cameradist = 0;
                    cameraclock = totalclock;
                }
                FTA(22, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 5:
                FTA(21, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 6:
                for (i = numsectors - 1; i >= 0; i--) {
                    j = sector[i].lotag;
                    if (j == -1 || j == 32767)
                        continue;
                    if ((j & 0x7fff) > 2) {
                        if (j & (0xffff - 16384))
                            sector[i].lotag &= (0xffff - 16384);
                        operatesectors(i, ps[myconnectindex].i);
                    }
                }
                operateforcefields(ps[myconnectindex].i, -1);
                FTA(100, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 7:
                cashman = 1 - cashman;
                KB_KeyDown[49] = 0;
                ps[myconnectindex].cheat_phase = 0;
                return;

            case 8:
                ps[myconnectindex].steroids_amount = 400;
                ps[myconnectindex].heat_amount = 1200;
                ps[myconnectindex].boot_amount = 200;
                ps[myconnectindex].shield_amount = 100;
                ps[myconnectindex].scuba_amount = 6400;
                ps[myconnectindex].holoduke_amount = 2400;
                ps[myconnectindex].jetpack_amount = 1600;
                ps[myconnectindex].firstaid_amount = max_player_health;
                ps[myconnectindex].got_access = 7;
                FTA(5, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 17:
                showallmap = 1 - showallmap;
                if (showallmap) {
                    for (i = 0; i < (MAXSECTORS >> 3); i++)
                        show2dsector[i] = 255;
                    for (i = 0; i < (MAXWALLS >> 3); i++)
                        show2dwall[i] = 255;
                    FTA(111, &ps[myconnectindex]);
                } else {
                    for (i = 0; i < (MAXSECTORS >> 3); i++)
                        show2dsector[i] = 0;
                    for (i = 0; i < (MAXWALLS >> 3); i++)
                        show2dwall[i] = 0;
                    FTA(1, &ps[myconnectindex]);
                }
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 16:
                FTA(99, &ps[myconnectindex]);
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 9:
                tickrate = !tickrate;
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 11:
                FTA(105, &ps[myconnectindex]);
                KB_KeyDown[35] = 0;
                ps[myconnectindex].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 12:
                ps[myconnectindex].steroids_amount = 399;
                ps[myconnectindex].heat_amount = 1200;
                ps[myconnectindex].cheat_phase = 0;
                FTA(37, &ps[myconnectindex]);
                KB_FlushKeyboardQueue();
                return;

            case 13:
                if (actor_tog == 3)
                    actor_tog = 0;
                actor_tog++;
                ps[screenpeek].cheat_phase = 0;
                KB_FlushKeyboardQueue();
                return;

            case 14:
            case 25:
                eog = 1;
                ps[myconnectindex].gm |= MODE_EOL;
                KB_FlushKeyboardQueue();
                return;
            }
        }
    } else {
        /* D arms the reader and N moves to the quote table. */
        if (KB_KeyDown[32]) {
            if (ps[myconnectindex].cheat_phase >= 0 && numplayers < 2 && recstat == 0)
                ps[myconnectindex].cheat_phase = -1;
        }
        if (KB_KeyDown[49]) {
            if (ps[myconnectindex].cheat_phase == -1) {
                if (player_skill == 4) {
                    FTA(22, &ps[myconnectindex]);
                    ps[myconnectindex].cheat_phase = 0;
                } else {
                    ps[myconnectindex].cheat_phase = 1;
                    cheatbuflen = 0;
                }
                KB_FlushKeyboardQueue();
            } else if (ps[myconnectindex].cheat_phase != 0) {
                ps[myconnectindex].cheat_phase = 0;
                KB_KeyDown[32] = 0;
                KB_KeyDown[49] = 0;
            }
        }
    }
}
