/* Adapted from NBlood/Redneck-Rampage-RE menus1.c cmenu; GPL-2.0-or-later.
 * Copyright (C) 1996, 2003 3D Realms Entertainment; (C) 2017-2019 Nuke.YKT.
 * See GPL-2.0.TXT. */
#include "MENU.H"

void change_menu(short menu)
{
    current_menu = menu;
    if (menu >= 1000 && menu <= 1009)
        return;

    if (menu == 0)
        probey = last_zero;
    else if (menu == 50)
        probey = last_fifty;
    else if (menu >= 300 && menu < 400)
        probey = last_threehundred;
    else if (menu == 110)
        probey = 0;
    else
        probey = 0;
    lastprobey = -1;
}
