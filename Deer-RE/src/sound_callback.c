/*
 * Adapted from NBlood/Redneck-Rampage-RE SOUNDS.C, testcallback and clearsoundlocks.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/SOUNDS.C
 */
#include "SOUNDTBL.H"
#include "MOTION.H"

void sound_callback(unsigned long number)
{
    int i, j, count;
    /* FX passes an unsigned tag. Deer checks it as a signed 32-bit index. */
    if ((long)number < 0 || (long)number >= SOUND_COUNT)
        return;
    if (sounds[number].count > 0) {
        count = sounds[number].count;
        if ((sound_flags[number] & 16) == 0)
            for (j = 0; j < count; j++) {
                i = owners[number][j].index;
                if (sprites[i].picnum == 5 && sectors[sprites[i].sectnum].lotag < 3 &&
                    sprites[i].lotag < 999) {
                    hittype[i].temp_data[0] = 0;
                    if (j + 1 < count) {
                        owners[number][j].voice = owners[number][count - 1].voice;
                        owners[number][j].index = owners[number][count - 1].index;
                    }
                    break;
                }
            }
        sounds[number].count--;
        owners[number][count - 1].index = -1;
    }
    sounds[number].lock--;
}
