/*
 * Adapted from NBlood/Redneck-Rampage-RE CONFIG.C, CONFIG_SetDefaults.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/CONFIG.C
 */
#include "USERDEFS.H"
#include "PLAYER.H"
#include "CFGVARS.H"

void config_defaults(void)
{
    setup.sound = 1;
    setup.music = 1;
    setup.voice = 1;
    setup.ambience = 1;
    setup.effects_volume = 192;
    setup.music_volume = 128;
    setup.reverse_stereo = 0;
    players[0].aim_mode = 0;
    ud.screen_size = 8;
    ud.screen_tilting = 1;
    ud.shadows = 1;
    ud.detail = 1;
    ud.lockout = 0;
    ud.pwlockout[0] = 0;
    ud.crosshair = 0;
    ud.m_marker = 1;
    ud.m_ffire = 1;
}
