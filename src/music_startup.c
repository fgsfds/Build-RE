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
#include "AUDIOCTL.H"

void music_startup(void)
{
    int status;

    if (setup.music_device == NumSoundCards || (serial_game && numplayers > 1))
        return;
    setup.blaster.Midi = setup.midi_port;
    if (setup.fx_device == SoundBlaster || setup.fx_device == Awe32) {
        int max_voices, max_bits, max_channels;
        FX_SetupSoundBlaster(setup.blaster, &max_voices, &max_bits, &max_channels);
    }

    status = MUSIC_Init(setup.music_device, setup.midi_port);
    if (status == MUSIC_Ok)
        MUSIC_SetVolume(setup.music_volume);
    else
        Error(MUSIC_ErrorString(MUSIC_ErrorCode));
}
