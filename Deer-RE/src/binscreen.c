/*
 * Adapted from NBlood/Redneck-Rampage-RE game2.c, helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game2.c
 */
extern char text_screen_file[];
extern char load_from_group_only;

long kopen4load(char *, char);
#pragma aux kopen4load modify exact [eax edx]
long kread(long, void *, long);
#pragma aux kread modify exact [eax ebx edx]
void kclose(long);
#pragma aux kclose modify exact [eax]

void binscreen(void)
{
    long file = kopen4load(text_screen_file, load_from_group_only);
    if (file == -1)
        return;

    /* 80 columns, 25 rows, one character and attribute per cell. */
    kread(file, (void *)0xb8000, 80 * 25 * 2);
    kclose(file);
}
