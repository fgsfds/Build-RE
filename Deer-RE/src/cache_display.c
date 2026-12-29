/*
 * Adapted from NBlood/Redneck-Rampage-RE game1.c, cache diagnostics.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game1.c
 */
#include "DBGTEXT.H"
#include "CACHE.H"

extern const char source_name[], cache_format[];
extern char temporary_buffer[];

/* Keep the index in ESI for the format argument and load the shade in
 * ECX before sign-extending the screen row. Neither emits instructions. */
int cache_index(int);
#pragma aux cache_index = parm nomemory [esi] value [esi] modify exact nomemory [];
int text_shade(int);
#pragma aux text_shade = parm nomemory [ecx] value [ecx] modify [];

void cache_display(void)
{
    short i;
    short y = 0;

    for (i = 0; i < cacnum; ++i) {
        if (*cac[i].lock >= 200) {
            debug_location((unsigned)source_name, 909);
            sprintf(temporary_buffer, cache_format, cache_index(i), cac[i].leng, *cac[i].lock);
            print_text(0, y, 31, text_shade(-1), temporary_buffer, 1);
            y += 6;
        }
    }
}
