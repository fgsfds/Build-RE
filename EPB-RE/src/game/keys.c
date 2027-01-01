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

#include "player.h"
#include "printchr.h"
#include "fx_man.h"

#define MODE_MENU 1
#define MODE_TYPE 16
#define NUMPAGES 1
#define gamefunc_AutoRun 8
#define gamefunc_SendMessage 37
#define gamefunc_Map 38
#define gamefunc_Show_Opponents_Weapon 43
#define gamefunc_See_Coop_View 45
#define gamefunc_Toggle_Crosshair 47
#define BUTTON(b) ((control_buttons[(b) >> 5] >> ((b) & 31)) & 1)
#define SHIFTS_IS_PRESSED (KB_KeyDown[54] || KB_KeyDown[42])
#define ALT_IS_PRESSED (KB_KeyDown[101] || KB_KeyDown[56])

typedef struct {
    long dx, dy, dz, dyaw, dpitch, droll;
} ControlInfo;
extern unsigned long control_buttons[2];
extern volatile unsigned char KB_KeyDown[];
extern short myconnectindex, screenpeek, connectpoint2[], connecthead, inputloc;
extern long recstat, coop, multimode, crosshair, lockout, SoundToggle, VoiceToggle;
extern volatile long totalclock;
extern long ototalclock, auto_run, brightness;
extern unsigned char restorepalette, showweapons, music_select, status_changed, text_changed;
extern unsigned char rtsplaying, ready2send, overhead_on, last_overhead, scrollmode;
extern char capture_template[], playing_label[], selected_track[];
extern char score_text[], fta_quotes[][64], music_fn[][13], ridecule[][40], typebuf[], *rtsptr;
extern char *strcpy(char *, const char *), *strcat(char *, const char *);
extern unsigned wrap_strlen(const char *);
extern void CONTROL_GetInput(ControlInfo *), CONTROL_ClearButton(int);
extern void KB_FlushKeyboardQueue(void);
extern void screencapture(char *, char), FTA(short, struct Player *), playmusic(char *),
    adduserquote(char *);
extern void sendpacket(long, char *, long);
extern void *RTS_GetSound(long);
extern int RTS_NumSounds(void);
extern void cmenu(short), clearsoundlocks(void), vscrn(void), setbrightness(long, unsigned char *);

void nonsharedkeys(void)
{
    short i, ch;

    if (recstat == 2) {
        ControlInfo noshareinfo;
        CONTROL_GetInput(&noshareinfo);
    }

    /* F12 still works in menus and chat. */
    if (KB_KeyDown[88]) {
        KB_KeyDown[88] = 0;
        screencapture(capture_template, 0);
        FTA(103, &ps[myconnectindex]);
    }

    if (ps[myconnectindex].cheat_phase == 1 || ps[myconnectindex].gm & (MODE_MENU | MODE_TYPE))
        return;
    if (BUTTON(gamefunc_See_Coop_View) && (coop == 1 || recstat == 2)) {
        CONTROL_ClearButton(gamefunc_See_Coop_View);
        screenpeek = connectpoint2[screenpeek];
        if (screenpeek == -1)
            screenpeek = connecthead;
        restorepalette = 1;
    }
    if (multimode > 1 && BUTTON(gamefunc_Show_Opponents_Weapon)) {
        CONTROL_ClearButton(gamefunc_Show_Opponents_Weapon);
        showweapons = 1 - showweapons;
        FTA(82 - showweapons, &ps[screenpeek]);
    }
    if (BUTTON(gamefunc_Toggle_Crosshair)) {
        CONTROL_ClearButton(gamefunc_Toggle_Crosshair);
        crosshair = 1u - crosshair;
        FTA(21 - crosshair, &ps[screenpeek]);
    }

    /* The last pressed function key wins. Shift selects text and
     * music commands, Alt selects a sound. */
    if (SHIFTS_IS_PRESSED || ALT_IS_PRESSED) {
        i = 0;
        if (KB_KeyDown[59]) {
            KB_KeyDown[59] = 0;
            i = 1;
        }
        if (KB_KeyDown[60]) {
            KB_KeyDown[60] = 0;
            i = 2;
        }
        if (KB_KeyDown[61]) {
            KB_KeyDown[61] = 0;
            i = 3;
        }
        if (KB_KeyDown[62]) {
            KB_KeyDown[62] = 0;
            i = 4;
        }
        if (KB_KeyDown[63]) {
            KB_KeyDown[63] = 0;
            i = 5;
        }
        if (KB_KeyDown[64]) {
            KB_KeyDown[64] = 0;
            i = 6;
        }
        if (KB_KeyDown[65]) {
            KB_KeyDown[65] = 0;
            i = 7;
        }
        if (KB_KeyDown[66]) {
            KB_KeyDown[66] = 0;
            i = 8;
        }
        if (KB_KeyDown[67]) {
            KB_KeyDown[67] = 0;
            i = 9;
        }
        if (KB_KeyDown[68]) {
            KB_KeyDown[68] = 0;
            i = 10;
        }
        if (i) {
            if (SHIFTS_IS_PRESSED) {
                if (i == 5 && ps[myconnectindex].fta > 0 && ps[myconnectindex].ftq == 26) {
                    music_select++;
                    if (music_select == 44)
                        music_select = 0;
                    strcpy(&score_text[0], playing_label);
                    strcat(&score_text[0], music_fn[music_select]);
                    /* The label cycles through 44 entries, but the
                     * playback argument always points to the same name. */
                    playmusic(selected_track);
                    strcpy(&fta_quotes[26][0], &score_text[0]);
                    FTA(26, &ps[myconnectindex]);
                    return;
                }
                adduserquote(ridecule[i - 1]);
                ch = 0;
                score_text[ch] = 4;
                score_text[ch + 1] = 0;
                strcat(score_text + 1, ridecule[i - 1]);
                i = 1 + wrap_strlen(ridecule[i - 1]);
                if (multimode > 1)
                    for (ch = connecthead; ch >= 0; ch = connectpoint2[ch])
                        if (ch != myconnectindex)
                            sendpacket(ch, score_text, i);
                status_changed = NUMPAGES;
                text_changed = NUMPAGES;
                return;
            }
            if (lockout == 0)
                if (SoundToggle && ALT_IS_PRESSED && (RTS_NumSounds() > 0) && rtsplaying == 0 &&
                    VoiceToggle) {
                    rtsptr = (char *)RTS_GetSound(i - 1);
                    if (*rtsptr == 'C')
                        FX_PlayVOC3D(rtsptr, 0, 0, 0, 255, -i);
                    else
                        FX_PlayWAV3D(rtsptr, 0, 0, 0, 255, -i);
                    rtsplaying = 7;
                    if (multimode > 1) {
                        score_text[0] = 7;
                        score_text[1] = i;
                        for (ch = connecthead; ch >= 0; ch = connectpoint2[ch])
                            if (ch != myconnectindex)
                                sendpacket(ch, score_text, 2);
                    }
                    status_changed = NUMPAGES;
                    text_changed = NUMPAGES;
                    return;
                }
        }
    }

    if (!ALT_IS_PRESSED && !SHIFTS_IS_PRESSED) {
        if (multimode > 1 && BUTTON(gamefunc_SendMessage)) {
            KB_FlushKeyboardQueue();
            CONTROL_ClearButton(gamefunc_SendMessage);
            ps[myconnectindex].gm |= MODE_TYPE;
            typebuf[0] = 0;
            inputloc = 0;
        }
        /* F10 opens the quit menu. */
        if (KB_KeyDown[68]) {
            KB_KeyDown[68] = 0;
            cmenu(500);
            FX_StopAllSounds();
            clearsoundlocks();
            ps[myconnectindex].gm |= MODE_MENU;
            if (multimode < 2 && recstat != 2) {
                ready2send = 0;
                totalclock = ototalclock;
            }
        }
    }

    if (KB_KeyDown[1] && overhead_on && ps[myconnectindex].newowner == -1) {
        KB_KeyDown[1] = 0;
        last_overhead = overhead_on;
        overhead_on = 0;
        scrollmode = 0;
        vscrn();
    }
    if (BUTTON(gamefunc_AutoRun)) {
        CONTROL_ClearButton(gamefunc_AutoRun);
        auto_run = 1u - auto_run;
        FTA(85 + auto_run, &ps[myconnectindex]);
    }
    if (BUTTON(gamefunc_Map)) {
        CONTROL_ClearButton(gamefunc_Map);
        if (last_overhead != overhead_on && last_overhead) {
            overhead_on = last_overhead;
            last_overhead = 0;
        } else {
            overhead_on++;
            if (overhead_on == 3)
                overhead_on = 0;
            last_overhead = overhead_on;
        }
        restorepalette = 1;
        vscrn();
    }

    /* F11 cycles the brightness in either direction. */
    if (KB_KeyDown[87]) {
        KB_KeyDown[87] = 0;
        if (SHIFTS_IS_PRESSED)
            brightness -= 4u;
        else
            brightness += 4u;
        if (brightness > (7 << 2))
            brightness = 0;
        else if (brightness < 0)
            brightness = (7 << 2);
        setbrightness(brightness >> 2, &ps[myconnectindex].palette[0]);
        if (brightness < 20)
            FTA(29 + (brightness >> 2), &ps[myconnectindex]);
        else if (brightness < 40)
            FTA(96 + (brightness >> 2) - 5, &ps[myconnectindex]);
    }
}

extern int printf(const char *, ...), puts(const char *);
extern char option_usage[], option_help[], option_level[], option_volume[], option_skill[],
    option_record[], option_demo[], option_monsters[], option_sound[], option_music[],
    option_respawn[], option_mode[], option_players[], option_ai[], option_network[],
    option_interval[], option_group[], option_script[], option_order[], option_slot[],
    option_memory[], option_map[], option_name[], option_net[];

void comlinehelp(char **argv)
{
    printf(option_usage, argv[0]);
    puts(option_help);
    puts(option_level);
    puts(option_volume);
    puts(option_skill);
    puts(option_record);
    puts(option_demo);
    puts(option_monsters);
    puts(option_sound);
    puts(option_music);
    puts(option_respawn);
    puts(option_mode);
    puts(option_players);
    puts(option_ai);
    puts(option_network);
    puts(option_interval);
    puts(option_group);
    puts(option_script);
    puts(option_order);
    puts(option_slot);
    puts(option_memory);
    puts(option_map);
    puts(option_name);
    printf(option_net);
}

/* The DOS launcher supplies writable arguments with space for .dmo and
 * .grp, script and demo filenames that fit their destination buffers,
 * and at most seventeen preferences. Options /1 through /5 return immediately. */
extern long fta_on, m_respawn_items, m_respawn_monsters, m_respawn_inventory;
extern long m_player_skill, player_skill, playerai, groupfile, no_sound, no_music, m_coop;
extern long m_monsters_off, coords_enabled, m_marker, marker, respawn_monsters;
extern long respawn_items, respawn_inventory, m_recstat, m_level_number, level_number;
extern long m_volume_number, volume_number, match_level, wchoice[][17];
extern unsigned char god, warp_on, cashman, mute_network_music, networkmode, skip_memory_check,
    movesperpacket;
extern char confilename[], firstdemofile[], mode_spawn[], mode_coop[], mode_no_spawn[];
extern char version_label[], level_label[], order_default[], con_missing[], con_use[],
    group_extension[], group_missing[], group_use[], ai_on[], sound_off[], music_off[],
    network_mode[], respawn_on[], msg_monsters_off[], fake_multi[], record_mode[], demo_extension[],
    play_demo[], order_preferred[];
extern void exit_program(int), setpackettimeout(long, long);
extern int SafeFileExists(const char *), initgroupfile(char *);
extern char *strchr(const char *, int);
extern long atol(const char *);

void checkcommandline(int argc, char **argv)
{
    short i, j;
    char *c;

    i = 1;

    fta_on = 1;
    god = 0;
    m_respawn_items = 0;
    m_respawn_monsters = 0;
    m_respawn_inventory = 0;
    warp_on = 0;
    cashman = 0;
    m_player_skill = player_skill = 2;

    if (argc > 1) {
        while (i < argc) {
            c = argv[i];
            if (*c == '-') {
                if (*(c + 1) == '8')
                    mute_network_music = 1;
                i++;
                continue;
            }

            if (*c == '?') {
                comlinehelp(argv);
                exit_program(-1);
            }

            if (*c == '/') {
                c++;
                switch (*c) {
                default:

                case '?':
                    comlinehelp(argv);
                    exit_program(0);
                case 'x':
                case 'X':
                    c++;
                    if (*c) {
                        strcpy(confilename, c);
                        if (SafeFileExists(c) == 0) {
                            printf(con_missing, confilename);
                            exit_program(-1);
                        } else
                            printf(con_use, confilename);
                    }
                    break;
                case 'g':
                case 'G':
                    c++;
                    if (*c) {
                        if (strchr(c, '.') == 0)
                            strcat(c, group_extension);

                        j = initgroupfile(c);
                        if (j == -1)
                            printf(group_missing, c);
                        else {
                            groupfile = j;
                            printf(group_use, c);
                        }
                    }

                    break;
                case 'a':
                case 'A':
                    playerai = 1;
                    puts(ai_on);
                    break;
                case 'n':
                case 'N':
                    c++;
                    if (*c == 's' || *c == 'S') {
                        no_sound = 2;
                        puts(sound_off);
                    } else if (*c == 'm' || *c == 'M') {
                        no_music = 1;
                        puts(music_off);
                    } else {
                        comlinehelp(argv);
                        exit_program(-1);
                    }
                    break;
                case 'i':
                case 'I':
                    c++;
                    if (*c == '0')
                        networkmode = 0;
                    if (*c == '1')
                        networkmode = 1;
                    printf(network_mode, networkmode);
                    break;
                case 'c':
                case 'C':
                    c++;
                    if (*c == '1' || *c == '2' || *c == '3')
                        m_coop = *c - '0' - 1;
                    else
                        m_coop = 0;

                    switch (m_coop) {
                    case 0:
                        puts(mode_spawn);
                        break;
                    case 1:
                        puts(mode_coop);
                        break;
                    case 2:
                        puts(mode_no_spawn);
                        break;
                    }
                    break;
                case 'z':
                case 'Z':
                    skip_memory_check = 1;
                    break;
                case 'f':
                case 'F':
                    c++;
                    if (*c == '1')
                        movesperpacket = 1;
                    if (*c == '2')
                        movesperpacket = 2;
                    if (*c == '4') {
                        movesperpacket = 4;
                        setpackettimeout(0x3fffffff, 0x3fffffff);
                    }
                    break;
                case 't':
                case 'T':
                    c++;
                    if (*c == '1')
                        m_respawn_monsters = 1;
                    else if (*c == '2')
                        m_respawn_items = 1;
                    else if (*c == '3')
                        m_respawn_inventory = 1;
                    else {
                        m_respawn_monsters = 1;
                        m_respawn_items = 1;
                        m_respawn_inventory = 1;
                    }
                    puts(respawn_on);
                    break;
                case 'm':
                case 'M':
                    if (*(c + 1) != 'a' && *(c + 1) != 'A') {
                        m_monsters_off = 1;
                        m_player_skill = player_skill = 0;
                        puts(msg_monsters_off);
                    }
                    break;
                case 'w':
                case 'W':
                    coords_enabled = 1;
                    break;
                case 'q':
                case 'Q':
                    puts(fake_multi);
                    if (*(++c) == 0)
                        multimode = 1;
                    else
                        multimode = atol(c) % 17;
                    m_coop = coop = 0;
                    m_marker = marker = 1;
                    m_respawn_monsters = respawn_monsters = 1;
                    m_respawn_items = respawn_items = 1;
                    m_respawn_inventory = respawn_inventory = 1;

                    break;
                case 'r':
                case 'R':
                    m_recstat = 1;
                    puts(record_mode);
                    break;
                case 'd':
                case 'D':
                    c++;
                    if (strchr(c, '.') == 0)
                        strcat(c, demo_extension);
                    printf(play_demo, c);
                    strcpy(firstdemofile, c);
                    break;
                case 'l':
                case 'L':
                    warp_on = 1;
                    c++;
                    m_level_number = level_number = (long)(atol(c) - 1UL) % 11;
                    break;
                case 'j':
                case 'J':
                    printf(version_label);
                    exit_program(0);

                case 'v':
                case 'V':
                    c++;
                    warp_on = 1;
                    m_volume_number = volume_number = atol(c) - 1UL;
                    break;
                case 's':
                case 'S':
                    c++;
                    m_player_skill = player_skill = (atol(c) % 5);
                    if (m_player_skill == 4)
                        m_respawn_monsters = respawn_monsters = 1;
                    break;
                case '1':
                    match_level = 0;
                    puts(level_label);
                    return;
                case '2':
                    match_level = 1;
                    return;
                case '3':
                    match_level = 2;
                    return;
                case '4':
                    match_level = 3;
                    return;
                case '5':
                    match_level = 4;
                    return;
                case '6':
                case '7':
                case '8':
                case '9':
                    warp_on = 2 + (*c) - '0';
                    break;
                case 'u':
                case 'U':
                    c++;
                    j = 0;
                    if (*c) {
                        puts(order_preferred);
                        while (*c) {
                            wchoice[0][j] = *c - '0';
                            c++;
                            j++;
                        }
                        while (j < 10) {
                            if (j == 9)
                                wchoice[0][9] = 1;
                            else
                                wchoice[0][j] = 2;

                            j++;
                        }
                    } else {
                        puts(order_default);
                        wchoice[0][0] = 3;
                        wchoice[0][1] = 4;
                        wchoice[0][2] = 5;
                        wchoice[0][3] = 7;
                        wchoice[0][4] = 8;
                        wchoice[0][5] = 6;
                        wchoice[0][6] = 0;
                        wchoice[0][7] = 2;
                        wchoice[0][8] = 9;
                        wchoice[0][9] = 1;
                    }
                    break;
                }
            }
            i++;
        }
    }
}

/* Write a zero-terminated DOS text line at the supplied screen coordinates. */
void printstr(short x, short y, char string[81], unsigned char attribute)
{
    unsigned char character;
    short i, pos;

    pos = (y * 80 + x) * 2;
    i = 0;
    while (string[i] != 0) {
        character = string[i];
        printchrasm(0xb8000 + (long)pos, 1L, ((long)attribute << 8) + character);
        i++;
        pos += 2;
    }
}
