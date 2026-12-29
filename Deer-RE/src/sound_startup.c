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

void sound_startup(void)
{
    int status;

    if (setup.fx_device == NumSoundCards)
        return;
    if (setup.fx_device == SoundBlaster || setup.fx_device == Awe32) {
        int max_voices, max_bits, max_channels;
        status = FX_SetupSoundBlaster(setup.blaster, &max_voices,
                                      &max_bits, &max_channels);
    } else {
        status = FX_Ok;
    }
    if (status == FX_Ok) {
        if (serial_game && numplayers > 1)
            status = FX_Init(setup.fx_device, setup.voices < 4 ? setup.voices : 4,
                             MonoFx, 8, 8000);
        else
            status = FX_Init(setup.fx_device, setup.voices, setup.channels,
                             setup.bits, setup.mix_rate);
        if (status == FX_Ok) {
            FX_SetVolume(setup.effects_volume);
            if (setup.reverse_stereo == 1)
                FX_SetReverseStereo(!FX_GetReverseStereo());
        }
    }
    if (status != FX_Ok)
        Error(FX_ErrorString(FX_Error));

    status = FX_SetCallBack(sound_callback);
    if (status != FX_Ok)
        Error(FX_ErrorString(FX_Error));
}
