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

/* Adapted from MENUES.C. EPB keeps the four-argument probe
 * interface. Mouse coordinates select the on-screen help text
 * and the left button confirms the last matching rectangle. */
extern long CONTROL_GetMouseSensitivity(void);
extern void MOUSE_GetPosition(long *, long *);
extern long ControllerType, CONTROL_MousePresent, menu_x, menu_y, menu_yaw, menu_dz;
extern int menutextc(int, int, short, short, char *);
extern void KB_FlushKeyboardQueue(void);
extern long current_menu;
extern short buttonstat;
extern volatile unsigned char escape_pressed;
extern char menu_empty[];
extern char label_store[], label_quick_start[], label_tournament_start[], label_practice[],
    label_quit[], label_roster[], label_guns[], label_paint[], label_air[], label_road[],
    label_surplus[], label_return_store[], label_back_roster[], label_tournament_setup[],
    label_previous_page[], label_next_page[], label_back_store[], label_buy_gun[], label_increase[],
    label_decrease[], label_buy_amount[], label_refill_team[];

#define HIT(x1, y1, x2, y2) (menu_x >= (x1) && menu_x <= (x2) && menu_y >= (y1) && menu_y <= (y2))

/* The two supplies pages use the same controls. Refill and
 * buy have distinct help strings but return the same selection. */
#define SUPPLY_BUTTONS()                                                                           \
    do {                                                                                           \
        if (HIT(95, 115, 105, 135)) {                                                              \
            label = label_increase;                                                                \
            choice = 1;                                                                            \
        }                                                                                          \
        if (HIT(190, 115, 200, 135)) {                                                             \
            label = label_decrease;                                                                \
            choice = 2;                                                                            \
        }                                                                                          \
        if (HIT(110, 115, 185, 135)) {                                                             \
            label = label_buy_amount;                                                              \
            choice = 3;                                                                            \
        }                                                                                          \
        if (HIT(110, 160, 185, 170)) {                                                             \
            label = label_refill_team;                                                             \
            choice = 3;                                                                            \
        }                                                                                          \
    } while (0)

int probe(int x, int y, int spacing, int count)
{
    char *label = menu_empty;
    int choice = 100;

    (void)x;
    (void)y;
    (void)spacing;
    (void)count;
    /* EPB retains the sensitivity query and discards its result. */
    CONTROL_GetMouseSensitivity();
    if (ControllerType == 1 && CONTROL_MousePresent)
        MOUSE_GetPosition(&menu_x, &menu_y);
    else
        menu_dz = menu_yaw = 0;

    if (current_menu == 0) {
        if (HIT(75, 100, 100, 150)) {
            label = label_store;
            choice = 0;
        }
        if (HIT(5, 165, 70, 200)) {
            label = label_quick_start;
            choice = 1;
        }
        if (HIT(235, 125, 275, 175)) {
            label = label_tournament_start;
            choice = 2;
        }
        if (HIT(205, 45, 285, 75)) {
            label = label_practice;
            choice = 3;
        }
        if (HIT(105, 155, 200, 180)) {
            label = label_quit;
            choice = 4;
        }
    } else if (current_menu == 100) {
        if (HIT(35, 40, 90, 70)) {
            label = label_roster;
            choice = 1;
        }
        if (HIT(35, 80, 85, 105)) {
            label = label_guns;
            choice = 2;
        }
        if (HIT(155, 140, 280, 200)) {
            label = label_paint;
            choice = 3;
        }
        if (HIT(140, 60, 169, 165)) {
            label = label_air;
            choice = 4;
        }
        if (HIT(230, 60, 290, 125)) {
            label = label_road;
            choice = 5;
        }
    } else if (current_menu == 102) {
        if (HIT(30, 175, 115, 185)) {
            label = label_surplus;
            choice = 1;
        }
        if (HIT(210, 175, 275, 185)) {
            label = label_return_store;
            choice = 2;
        }
    } else if (current_menu == 103) {
        if (HIT(30, 175, 115, 185)) {
            label = label_back_roster;
            choice = 1;
        }
    } else if (current_menu == 200) {
        if (HIT(45, 130, 100, 155)) {
            label = label_tournament_setup;
            choice = 1;
        }
        if (HIT(170, 40, 300, 200)) {
            label = label_road;
            choice = 2;
        }
    } else if (current_menu >= 150 && current_menu <= 153) {
        if (HIT(10, 150, 20, 165)) {
            label = label_previous_page;
            choice = 1;
        }
        if (HIT(120, 150, 130, 165)) {
            label = label_next_page;
            choice = 2;
        }
        if (HIT(5, 170, 35, 190)) {
            label = label_back_store;
            choice = 3;
        }
        if (HIT(5, 30, 120, 140)) {
            label = label_buy_gun;
            choice = 4;
        }
    } else if (current_menu == 160) {
        SUPPLY_BUTTONS();
    } else if (current_menu == 170) {
        SUPPLY_BUTTONS();
    }

    menutextc(150, 197, 0, 0, label);
    KB_FlushKeyboardQueue();
    escape_pressed = 0;

    if (buttonstat & 1)
        return choice;
    if ((buttonstat & 2) || escape_pressed)
        return -1;
    return 100;
}
