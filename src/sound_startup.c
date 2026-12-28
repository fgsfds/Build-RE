/*
 * Adapted from NBlood/Redneck-Rampage-RE SOUNDS.C, audio startup/shutdown.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/SOUNDS.C
 */
#include "CFGVARS.H"

extern unsigned char serial_game;
extern short numplayers;
int fx_setup_blaster(struct blaster_config, int *, int *, int *);
#pragma aux fx_setup_blaster modify exact [eax ebx ecx edx]
int fx_init(int, int, int, int, int);
#pragma aux fx_init parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void fx_set_volume(int);
#pragma aux fx_set_volume parm [eax] modify exact [eax]
int fx_get_reverse(void);
#pragma aux fx_get_reverse modify exact [eax]
void fx_set_reverse(int);
#pragma aux fx_set_reverse parm [eax] modify exact [eax]
char *fx_error_string(int);
#pragma aux fx_error_string parm [eax] modify exact [eax]
void sound_callback(int);
int fx_set_callback(void (*)(int));
#pragma aux fx_set_callback parm [eax] modify exact [eax]
void __cdecl setup_error(char *, ...);
#pragma aux (__cdecl) setup_error modify exact [eax]

void sound_startup(void)
{
    int status;
    if (setup.fx_device == 13) return;
    if (setup.fx_device == 0 || setup.fx_device == 6) {
        int max_voices, max_bits, max_channels;
        status = fx_setup_blaster(setup.blaster, &max_voices, &max_bits, &max_channels);
    } else status = 0;
    if (status == 0) {
        if (serial_game && numplayers > 1)
            status = fx_init(setup.fx_device, setup.voices < 4 ? setup.voices : 4, 1, 8, 8000);
        else status = fx_init(setup.fx_device, setup.voices, setup.channels, setup.bits, setup.mix_rate);
        if (status == 0) {
            fx_set_volume(setup.effects_volume);
            if (setup.reverse_stereo == 1) fx_set_reverse(!fx_get_reverse());
        }
    }
    if (status != 0) setup_error(fx_error_string(-1));
    status = fx_set_callback(sound_callback);
    if (status != 0) setup_error(fx_error_string(-1));
}
