/*
 * Adapted from NBlood/Redneck-Rampage-RE menus2.c, menu dispatcher.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/menus2.c
 */
#include "USERDEFS.H"
#include "PLAYER.H"
#include "MENU.H"

/* Only the signed low word of probe's EAX result is consumed here. */
short menu_probe(int, int, int, int, int);
#pragma aux menu_probe "probe_";

extern int current_menu;
extern int oldtotalclock, lastclock, clockstep, quittimer;
extern short last_zero, last_fifty, numplayers, myconnectindex, connecthead, screenpeek;
extern int previous_menu;
/* The back action reads the low word of previous_menu. */
extern short previous_menu_short;
extern unsigned char gametype, gamequit, ready2send;
extern unsigned char walock_menu, walock_cursor;
extern volatile unsigned char key_y, key_n, key_space;
extern short sintable[2048];
int mouse_buttons(void);
#pragma aux mouse_buttons modify exact [eax]
void get_packets(void);
#pragma aux get_packets modify exact [eax]
void vscrn(void);
#pragma aux vscrn modify exact [eax]
void cmenu(int);
#pragma aux cmenu modify exact [eax]
void menu_text(int, int, int, int, const char *);
#pragma aux menu_text modify exact [eax ebx ecx edx]
void flush_keyboard(void);
#pragma aux flush_keyboard modify exact [eax]
void clear_keys(void);
#pragma aux clear_keys modify exact [eax]
void new_game(char, char, char);
#pragma aux new_game modify exact [eax]
void enter_level(char);
#pragma aux enter_level modify exact [eax]
void bar(int, int, short *, short, char, short, short);
#pragma aux bar modify exact [eax ebx ecx edx]
/* The menu passes the shifted brightness in the full argument register. */
void setbrightness(int, char *);
#pragma aux setbrightness modify exact [eax ebx ecx edx]
int music_volume(void);
#pragma aux music_volume modify exact [eax]
void set_music_volume(int);
#pragma aux set_music_volume modify exact [eax]
int any_key(void);
#pragma aux any_key modify exact [eax]
void trophy_menu(void);
#pragma aux trophy_menu modify exact [eax]
void hunt_menu(int);
#pragma aux hunt_menu modify exact [eax]
void hunt_key(int);
#pragma aux hunt_key modify exact [eax]
void flush_perms(void);
#pragma aux flush_perms modify exact [eax]
void draw_text(int, int, const char *, int);
#pragma aux draw_text modify exact [eax ebx ecx edx]
void send_quit(void);
#pragma aux send_quit modify exact [eax]
void game_exit(const char *);
#pragma aux game_exit modify exact [eax]
extern const char text_2c30[];
extern const char text_2c40[];
extern const char text_2c50[];
extern const char text_2c5c[];
extern const char text_2c68[];
extern const char text_2c70[];
extern const char text_2c78[];
extern const char text_2c88[];
extern const char text_2c90[];
extern const char text_2c9c[];
extern const char text_2cac[];
extern const char text_2cbc[];
extern const char text_2ccc[];
extern const char text_2cdc[];
extern const char text_2cf0[];
extern const char text_2d00[];
extern const char text_2d10[];
extern const char text_2d20[];
extern const char text_2d30[];
extern const char text_2d38[];
extern const char text_2d40[];
extern const char text_2d54[];
extern const char text_2d60[];
extern const char text_2d6c[];
extern const char text_2d78[];
extern const char text_2d8c[];
extern const char text_2da0[];
extern const char text_2da4[];
extern const char text_2dac[];
extern const char text_2dbc[];
extern const char text_2dc4[];
extern const char text_2dc8[];
extern const char text_2dd4[];
extern const char text_2df0[];

int value_ax(int);
#pragma aux value_ax = parm nomemory [eax] value [eax] modify exact [eax];
int value_bx(int);
#pragma aux value_bx = parm nomemory [ebx] value [ebx] modify exact [ebx];
int value_cx(int);
#pragma aux value_cx = parm nomemory [ecx] value [ecx] modify exact [ecx];
int value_dx(int);
#pragma aux value_dx = parm nomemory [edx] value [edx] modify exact [edx];
int value_si(int);
#pragma aux value_si = parm nomemory [esi] value [esi] modify exact [esi];
int value_di(int);
#pragma aux value_di = parm nomemory [edi] value [edi] modify exact [edi];
/* Keep both clock stores ahead of the angle reset in the two menu
 * transitions that clear the clocks through the same register.
 * The compiler barrier and register constraints emit no instructions. */
void menu_barrier(void);
#pragma aux menu_barrier = parm [] modify exact [];

void menus(void)
{
    short center, selection_result;
    short volume;
    if (controller_type == 1 && mouse_present) {
        if (buttonstat && !onbar) {
            selection_result = mouse_buttons() << 3;
            if (selection_result)
                buttonstat = selection_result << 3;
            else
                buttonstat = 0;
        } else
            buttonstat = mouse_buttons();
    } else
        buttonstat = 0;
    if (!(players[myconnectindex].game_mode & 1)) {
        walock_menu = 1;
        return;
    }
    players[myconnectindex].game_mode &= 0xef;
    players[myconnectindex].fta = 0;
    selection_result = 0;
    if (numplayers > 1) {
        get_packets();
        if (players[myconnectindex].game_mode == 4)
            return;
    }
    sh = 4 - (sintable[(totalclock << 4) & 2047] >> 11);
    if (current_menu < 1000 || current_menu > 2999)
        if (!(current_menu >= 300 && current_menu <= 369))
            vscrn();
    switch (current_menu) {
        case 0:
            draw_menu_options();
            center = 160;
            rotate_sprite(center << 16, 32 << 16, 20480, 0, 1682, 0, 0, 10, 0, 0,
                          screen_width - 1, screen_height - 1);
            selection_result = menu_probe(center, 84, 18, 6, 0);
            if (selection_result >= 0) {
                if (ud.multimode > 1 && selection_result == 0 && ud.recstat != 2) {
                    last_zero = selection_result;
                    cmenu(600);
                } else {
                    last_zero = selection_result;
                    switch (selection_result) {
                        case 0:
                            if (gametype == 4 && myconnectindex != connecthead)
                                break;
                            {
                                int zero_ax = value_ax(0), zero_bx = value_bx(0),
                                    zero_dx = value_dx(0), zero_di = value_di(0);
                                menu_actor.state = zero_ax;
                                menu_actor.x = zero_ax;
                                menu_actor.offset = zero_ax;
                                menu_actor.scale_delta = zero_ax;
                                menu_actor.tile = zero_dx;
                                menu_actor.step_clock = zero_di;
                                menu_actor.angle = value_ax(0);
                                menu_actor.dormant_clock = zero_bx;
                            }
                            cmenu(110);
                            break;
                        case 1: {
                            int pick = value_ax(115);
                            int zero_di = value_di(0), zero_bx = value_bx(0),
                                zero_cx = value_cx(0);
                            menu_actor.state = zero_di;
                            menu_actor.x = zero_di;
                            menu_actor.offset = zero_di;
                            menu_actor.scale_delta = zero_di;
                            menu_actor.tile = zero_cx;
                            menu_actor.step_clock = zero_di;
                            menu_actor.dormant_clock = zero_di;
                            menu_actor.angle = value_bx(zero_bx ^ zero_di);
                            cmenu(pick);
                            break;
                        }
                        case 2:
                            if (gametype == 4 && connecthead != myconnectindex)
                                break;
                            {
                                int zero_cx = value_cx(0), zero_ax = value_ax(0),
                                    zero_dx = value_dx(0);
                                menu_actor.state = zero_cx;
                                menu_actor.x = zero_cx;
                                menu_actor.offset = zero_cx;
                                menu_actor.scale_delta = zero_cx;
                                menu_actor.step_clock = zero_cx;
                                menu_actor.dormant_clock = zero_cx;
                                menu_barrier();
                                menu_actor.angle = value_ax(zero_ax ^ zero_cx);
                                menu_actor.tile = value_dx(zero_dx ^ zero_cx);
                            }
                            cmenu(300);
                            break;
                        case 3: {
                            int zero_bx = value_bx(0), zero_dx = value_dx(0);
                            menu_actor.state = zero_bx;
                            menu_actor.x = zero_bx;
                            menu_actor.offset = zero_bx;
                            menu_actor.scale_delta = zero_bx;
                            menu_actor.step_clock = zero_dx;
                            menu_actor.dormant_clock = zero_dx;
                            {
                                int tile_reset = value_bx(0);
                                menu_actor.angle = tile_reset;
                                menu_actor.tile = tile_reset;
                            }
                            cmenu(200);
                            break;
                        }
                        case 4: {
                            int zero_dx = value_dx(0), zero_bx = value_bx(0),
                                zero_ax = value_ax(0);
                            menu_actor.state = zero_dx;
                            menu_actor.x = zero_dx;
                            menu_actor.offset = zero_dx;
                            menu_actor.scale_delta = zero_dx;
                            menu_actor.angle = zero_ax;
                            menu_actor.step_clock = zero_bx;
                            menu_actor.dormant_clock = zero_bx;
                            menu_actor.tile = value_dx(0);
                            cmenu(400);
                            break;
                        }
                        case 5: {
                            int zero_ax = value_ax(0), zero_cx = value_cx(0),
                                zero_di = value_di(0);
                            menu_actor.state = zero_ax;
                            menu_actor.x = zero_ax;
                            menu_actor.offset = zero_ax;
                            menu_actor.scale_delta = zero_ax;
                            menu_actor.tile = zero_di;
                            menu_actor.step_clock = zero_ax;
                            menu_actor.dormant_clock = zero_ax;
                            menu_barrier();
                            menu_actor.angle = value_cx(zero_cx ^ zero_ax);
                            cmenu(500);
                            break;
                        }
                    }
                }
            } else if (selection_result == -1) {
                cmenu(500);
                flush_keyboard();
            }
            menu_text(center, 84, 0, 0, text_2c30);
            menu_text(center, 102, 0, 0, text_2c40);
            menu_text(center, 120, 0, 0, text_2c50);
            menu_text(center, 138, 0, 0, text_2c5c);
            menu_text(center, 156, 0, 0, text_2c68);
            menu_text(center, 174, 0, 0, text_2c70);
            break;
        case 50:
            center = 160;
            selection_result = menu_probe(center, 72, 18, 5, 0);
            switch (selection_result) {
                case 1:
                    last_fifty = 1;
                    cmenu(300);
                    break;
                case 2:
                    last_fifty = 2;
                    flush_keyboard();
                    cmenu(200);
                    break;
                case 3:
                    last_fifty = 3;
                    flush_keyboard();
                    cmenu(400);
                    break;
                case 4:
                    last_fifty = 4;
                    cmenu(501);
                    break;
                case 0:
                case -1:
                    clear_keys();
                    players[myconnectindex].game_mode &= 0xfe;
                    last_fifty = 0;
                    if (value_di(ud.multimode) < 2 && ud.recstat != 2) {
                        ready2send = 1;
                        totalclock = oldtotalclock;
                        lastclock = totalclock;
                        clockstep = value_dx(65536);
                    }
                    walock_cursor = 199;
                    vscrn();
                    break;
            }
            if (ud.level_number < 4) {
                menu_text(center, 72, 0, 0, text_2c78);
                menu_text(center, 90, 0, 0, text_2c50);
                menu_text(center, 108, 0, 0, text_2c5c);
                menu_text(center, 126, 0, 0, text_2c88);
                menu_text(center, 144, 0, 0, text_2c90);
            } else {
                menu_text(center, 72, 0, 0, text_2c9c);
                menu_text(center, 90, 0, 0, text_2cac);
                menu_text(center, 108, 0, 0, text_2c5c);
                menu_text(center, 126, 0, 0, text_2c88);
                menu_text(center, 144, 0, 0, text_2cbc);
            }
            break;
        case 110:
            center = 160;
            {
                short angle;
                int tile, banner;
                /* Only the two angle-16 choices need fixed banner
                 * and angle registers across the common draw calls. */
                switch (probey) {
                    default:
                    case 0:
                        tile = 7098;
                        banner = value_si(7041);
                        angle = value_dx(16);
                        break;
                    case 1:
                        tile = 7099;
                        banner = 7042;
                        angle = 2032;
                        break;
                    case 2:
                        tile = 7100;
                        banner = value_si(7043);
                        angle = value_dx(16);
                        break;
                    case 3:
                        tile = 7101;
                        banner = 7044;
                        angle = 2032;
                        break;
                }
                rotate_sprite(240 << 16, 56 << 16, 24576, angle, tile, 2, 0, 74, 0, 0,
                              screen_width - 1, screen_height - 1);
                rotate_sprite(240 << 16, 42 << 16, 24576, angle, 7104, 2, 0, 10, 0, 0,
                              screen_width - 1, screen_height - 1);
                rotate_sprite(20 << 16, 10 << 16, 32768, 0, banner, -64, 0, 154, 0, 0,
                              screen_width - 1, screen_height - 1);
            }
            selection_result = menu_probe(center, 116, 18, 4, 0);
            if (selection_result >= 0) {
                int stage = value_ax(selection_result);
                int clear = value_bx(0);
                ud.level_number = stage;
                ud.m_respawn_monsters = clear;
                ud.monsters_off = clear;
                ud.m_monsters_off = clear;
                ud.m_respawn_items = clear;
                ud.m_respawn_inventory = clear;
                ud.m_player_skill = 1;
                ud.multimode = 1;
                flush_keyboard();
                previous_menu = value_cx(110);
                cmenu(125);
            } else if (selection_result == -1) {
                cmenu(0);
                flush_keyboard();
            }
            if (selection_result < 0) {
                menu_text(center, 116, 0, 0, text_2ccc);
                menu_text(center, 134, 0, 0, text_2cdc);
                menu_text(center, 152, 0, 0, text_2cf0);
                menu_text(center, 170, 0, 0, text_2d00);
            }
            break;
        case 115:
            center = 160;
            {
                short angle;
                int tile, banner;
                switch (probey) {
                    default:
                    case 0:
                        tile = value_dx(7102);
                        banner = value_di(7045);
                        angle = value_ax(16);
                        break;
                    case 1:
                        tile = value_dx(7103);
                        banner = value_di(7046);
                        angle = value_ax(2032);
                        break;
                }
                rotate_sprite(240 << 16, 56 << 16, 24576, angle, tile, 2, 0, 74, 0, 0,
                              screen_width - 1, screen_height - 1);
                rotate_sprite(240 << 16, 42 << 16, 24576, angle, 7104, 2, 0, 10, 0, 0,
                              screen_width - 1, screen_height - 1);
                rotate_sprite(20 << 16, 10 << 16, 32768, 0, banner, -64, 0, 154, 0, 0,
                              screen_width - 1, screen_height - 1);
            }
            {
                short choice = menu_probe(center, 116, 18, 2, 0);
                if (choice >= 0) {
                    int on = value_cx(1);
                    int stage = value_ax(choice) + 4;
                    ud.m_player_skill = on;
                    ud.m_respawn_monsters = 0;
                    ud.monsters_off = 0;
                    ud.m_monsters_off = 0;
                    ud.m_respawn_items = 0;
                    ud.m_respawn_inventory = 0;
                    ud.multimode = on;
                    ud.level_number = stage;
                    flush_keyboard();
                    previous_menu = value_di(115);
                    cmenu(125);
                } else if (choice == -1) {
                    cmenu(0);
                    flush_keyboard();
                }
                if (choice < 0) {
                    menu_text(center, 116, 0, 0, text_2d10);
                    menu_text(center, 134, 0, 0, text_2d20);
                }
            }
            break;
        case 125:
            center = 160;
            {
                int tile, banner;
                switch (probey) {
                    default:
                    case 0:
                        tile = 7124;
                        banner = 7066;
                        break;
                    case 1:
                        tile = 7125;
                        banner = 7067;
                        break;
                    case 2:
                        tile = 7126;
                        banner = 7068;
                        break;
                    case 3:
                        tile = 7127;
                        banner = 7069;
                        break;
                    case 4:
                        tile = 7128;
                        banner = 7070;
                        break;
                }
                rotate_sprite(240 << 16, 56 << 16, 32768, 0, tile, 2, 0, 74, 0, 0,
                              screen_width - 1, screen_height - 1);
                rotate_sprite(8 << 16, 4 << 16, 32768, 0, banner, -64, 0, 154, 0, 0,
                              screen_width - 1, screen_height - 1);
            }
            selection_result = menu_probe(center, 120, 18, 5, 0);
            if (selection_result >= 0) {
                players[screenpeek].range_weapon = selection_result;
                clear_keys();
                new_game(0, ud.level_number, 1);
                enter_level(4);
            } else if (selection_result == -1) {
                flush_keyboard();
                cmenu(previous_menu_short);
            }
            if (selection_result < 0) {
                menu_text(center, 120, 0, 0, text_2d30);
                menu_text(center, 138, 0, 0, text_2d38);
                menu_text(center, 156, 0, 0, text_2d40);
                menu_text(center, 174, 0, 0, text_2d54);
                menu_text(center, 192, 0, 0, text_2d60);
            }
            break;
        case 200:
            menu_text(160, 15, 0, 0, text_2c5c);
            center = 40;
            onbar = (probey == 0 || probey == 1);
            selection_result = menu_probe(center + 6, 49, 15, 3, 0);
            if (selection_result == -1) {
                if (players[myconnectindex].game_mode & 4) {
                    clear_keys();
                    cmenu(50);
                } else
                    cmenu(0);
            }
            if (!onbar && selection_result == 2 && controller_type == 1)
                ud.mouseflip = 1 - ud.mouseflip;
            menu_text(center, 46, 0, 0, text_2d6c);
            bar(center + 207, 46, (short *)&ud.brightness, 8, selection_result == 0, 0, 0);
            if (selection_result == 0)
                setbrightness(ud.brightness >> 2, players[myconnectindex].palette);
            {
                volume = music_volume() >> 10;
                menu_text(center, 61, 0, 0, text_2d78);
                bar(center + 207, 61, &volume, 4, selection_result == 1, 0, 0);
                set_music_volume(volume << 10);
            }
            menu_text(center, 76, 0, 0, text_2d8c);
            if (ud.mouseflip)
                menu_text(center + 200, 76, 0, 0, text_2da0);
            else
                menu_text(center + 200, 76, 0, 0, text_2da4);
            break;
        case 300:
            if (any_key() || key_space) {
                if (players[myconnectindex].game_mode & 4) {
                    trophy_menu();
                    clear_keys();
                    cmenu(50);
                    return;
                } else {
                    cmenu(0);
                    return;
                }
            }
            if (players[myconnectindex].game_mode & 4) {
                if (ud.level_number < 4) {
                    rotate_sprite(160 << 16, 100 << 16, 65536, 0, 1730, 0, 0, 10, 0, 0,
                                  screen_width - 1, screen_height - 1);
                    hunt_key(0);
                    hunt_menu(0);
                } else
                    hunt_menu(2);
            } else {
                rotate_sprite(160 << 16, 100 << 16, 65536, 0, 1730, 0, 0, 10, 0, 0,
                              screen_width - 1, screen_height - 1);
                hunt_menu(1);
            }
            break;
        case 400:
            rotate_sprite(160 << 16, 100 << 16, 65536, 0, 7040, 0, 0, 74, 0, 0,
                          screen_width - 1, screen_height - 1);
            rotate_sprite(160 << 16, 100 << 16, 65536, 0, 1737, 0, 0, 10, 0, 0,
                          screen_width - 1, screen_height - 1);
            if (any_key() || key_space) {
                if (players[myconnectindex].game_mode & 4) {
                    clear_keys();
                    cmenu(50);
                    return;
                } else {
                    cmenu(0);
                    return;
                }
            }
            flush_perms();
            break;
        case 500:
            draw_text(160, 90, text_2dac, 0);
            draw_text(160, 100, text_2dbc, 0);
            if (key_y) {
                flush_keyboard();
                if (!gamequit && numplayers > 1) {
                    if (players[myconnectindex].game_mode & 4) {
                        gamequit = 1;
                        quittimer = totalclock + 120;
                    } else {
                        send_quit();
                        game_exit(text_2dc4);
                    }
                } else if (numplayers < 2)
                    game_exit(text_2dc4);
                if (totalclock > quittimer && gamequit == 1)
                    game_exit(text_2dc8);
            } else {
                if (menu_probe(186, 124, 0, 0, 0) == -1 || key_n) {
                    key_n = 0;
                    quittimer = 0;
                    cmenu(0);
                }
            }
            break;
        case 501:
            center = 160;
            if (ud.level_number < 4)
                draw_text(160, 90, text_2dd4, 0);
            else
                draw_text(160, 90, text_2df0, 0);
            draw_text(center, 100, text_2dbc, 0);
            if (key_y) {
                flush_keyboard();
                players[myconnectindex].game_mode = 2;
                trophy_menu();
                cmenu(0);
            } else if (menu_probe(186, 124, 0, 0, 0) == -1 || key_n) {
                clear_keys();
                cmenu(50);
            }
            break;
    }
    if ((players[myconnectindex].game_mode & 1) != 1) {
        vscrn();
        lastclock = totalclock;
        clockstep = value_dx(65536);
    }
}
