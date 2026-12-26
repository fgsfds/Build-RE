/*
 * Adapted from NBlood/Redneck-Rampage-RE dpmi.c, helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/dpmi.c
 */
#include "CDROM.H"

int check_game_cd(void);
#pragma aux check_game_cd modify exact [eax edx]

int check_game_cd(void)
{
    int found;
    detect_cdrom();
    enumerate_cd_drives();
    found = find_cd_file(cd_name);
    if (!found) {
        while (key_available())
            read_key();
        print_cd_text(cd_prompt1);
        print_cd_text(cd_prompt2);
        print_cd_text(cd_prompt3);
        print_cd_text(cd_prompt4);
        flush_keys();
        while (!key_available()) {
        }
        print_cd_text(cd_prompt_end);
    }
    return found;
}
