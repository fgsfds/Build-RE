/*
 * Adapted from NBlood/Redneck-Rampage-RE SOUNDS.C, spritesound, stopsound and stopenvsound.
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

void print_notice(char *);
#pragma aux print_notice parm [eax] modify exact [eax]
void stop_voice(int);
#pragma aux stop_voice parm [eax] modify exact [eax]
extern char invalid_sound_message[];
void sound_callback(int);
#pragma aux sound_callback parm [eax] modify exact [eax]

void stop_sound(short number)
{
    if (number < 0 || number >= SOUND_COUNT) {
        print_notice(invalid_sound_message);
        return;
    }
    if (sounds[number].count > 0) {
        stop_voice(owners[number][sounds[number].count - 1].voice);
        sound_callback(number);
    }
}
