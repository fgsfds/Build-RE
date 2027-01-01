//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/

/* EPB receives complete game packets. Names and messages fit their
 * destination arrays. Each delta mask describes exactly the fields
 * that follow it. Packet 16 resets the FIFO before processing a
 * normal peer frame, and the custom board field starts at byte 10. */
#include "gamepack.h"
#include "fx_man.h"

#define BYTEVERSION 117
#define MODE_GAME 4
#define EXITMENUSOUND 243
#define NUMPAGES 1

extern unsigned long syncvaltottail;
extern signed char multiflag, multiwhat, multipos, multiwho;
extern char recbuf[], player_names[][32], boardfilename[128], *rtsptr;
extern char version_error[], quit_notice[], packet_error[];
extern unsigned char rtsplaying, playerreadyflag[], text_changed, status_changed;
extern long volume_number, level_number, player_skill, m_level_number, m_volume_number,
    m_player_skill;
extern long respawn_monsters, m_respawn_monsters, respawn_items, m_respawn_items;
extern long respawn_inventory, m_respawn_inventory, monsters_off, m_monsters_off, coop, m_coop;
extern long marker, m_marker, ffire, m_ffire, wchoice[][17];
extern long numlumps, SoundToggle, lockout, FXDevice;

/* MMULTI returns a short. EPB captures EAX and uses its low word.
 * Expose that caller-side register view under a separate C name. */
extern int receive_frame(short *, char *);
#pragma aux receive_frame "getpacket_"

extern int loadplayer(signed char);
extern char *strcpy(char *, const char *);
extern void adduserquote(char *), sound(short), resetweapons(short), resetinventory(short);
extern void newgame(char, char, char), enterlevel(char);
extern void *RTS_GetSound(long);
extern int printf(const char *, ...);

void getpackets(void)
{
    long i, j, k, l;
    short other, packbufleng;
    input *osyn, *nsyn;

    if (qe == 0 && left_control && left_alt && delete_pressed) {
        qe = 1;
        gameexit(quick_exit);
    }

    if (numplayers < 2)
        return;
    while ((packbufleng = receive_frame(&other, (char *)packbuf)) > 0) {
        switch (packbuf[0]) {
        case 126:
            multiflag = 2;
            multiwhat = 0;
            multiwho = other;
            multipos = packbuf[1];
            loadplayer(multipos);
            multiflag = 0;
            break;

        case 0:
            /* Master frame with one mask per active player. */
            j = 1;
            if ((movefifoend[other] & (TIMERUPDATESIZ - 1)) == 0)
                for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i]) {
                    if (playerquitflag[i] == 0)
                        continue;
                    if (i == myconnectindex)
                        otherminlag = (long)((signed char)packbuf[j]);
                    j++;
                }
            osyn = &inputfifo[(movefifoend[connecthead] - 1u) & (MOVEFIFOSIZ - 1)][0];
            nsyn = &inputfifo[(movefifoend[connecthead]) & (MOVEFIFOSIZ - 1)][0];
            k = j;
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                j += playerquitflag[i];
            for (i = connecthead; i >= 0; i = connectpoint2[i]) {
                if (playerquitflag[i] == 0)
                    continue;
                l = packbuf[k++];
                if (i == myconnectindex) {
                    /* Advance over our local copy without replacing it. */
                    j += ((l & 1) << 1) + (l & 2) + ((l & 4) >> 2) + ((l & 8) >> 3) +
                         ((l & 16) >> 4) + ((l & 32) >> 5) + ((l & 64) >> 6) + ((l & 128) >> 7);
                    continue;
                }
                copybufbyte(&osyn[i], &nsyn[i], sizeof(input));
                if (l & 1)
                    nsyn[i].fvel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
                if (l & 2)
                    nsyn[i].svel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
                if (l & 4)
                    nsyn[i].avel = (signed char)packbuf[j++];
                if (l & 8)
                    nsyn[i].bits = ((nsyn[i].bits & 0xffffff00) | ((unsigned long)packbuf[j++]));
                if (l & 16)
                    nsyn[i].bits =
                        ((nsyn[i].bits & 0xffff00ff) | ((unsigned long)packbuf[j++]) << 8);
                if (l & 32)
                    nsyn[i].bits =
                        ((nsyn[i].bits & 0xff00ffff) | ((unsigned long)packbuf[j++]) << 16);
                if (l & 64)
                    nsyn[i].bits =
                        ((nsyn[i].bits & 0x00ffffff) | ((unsigned long)packbuf[j++]) << 24);
                if (l & 128)
                    nsyn[i].horz = (signed char)packbuf[j++];
                if (nsyn[i].bits & (1 << 26))
                    playerquitflag[i] = 0;
                movefifoend[i] += 1u;
            }
            while (j != packbufleng) {
                for (i = connecthead; i >= 0; i = connectpoint2[i])
                    if (i != myconnectindex) {
                        syncval[i][syncvalhead[i] & (MOVEFIFOSIZ - 1)] = packbuf[j];
                        syncvalhead[i]++;
                    }
                j++;
            }
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                if (i != myconnectindex)
                    for (j = 1; j < movesperpacket; j++) {
                        copybufbyte(&nsyn[i], &inputfifo[movefifoend[i] & (MOVEFIFOSIZ - 1)][i],
                                    sizeof(input));
                        movefifoend[i] += 1u;
                    }
            movefifosendplc += (unsigned long)movesperpacket;
            break;

        case 1:
            /* A single player delta sent to the master. */
            j = 2;
            k = packbuf[1];
            osyn = &inputfifo[(movefifoend[other] - 1u) & (MOVEFIFOSIZ - 1)][0];
            nsyn = &inputfifo[(movefifoend[other]) & (MOVEFIFOSIZ - 1)][0];
            copybufbyte(&osyn[other], &nsyn[other], sizeof(input));
            if (k & 1)
                nsyn[other].fvel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
            if (k & 2)
                nsyn[other].svel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
            if (k & 4)
                nsyn[other].avel = (signed char)packbuf[j++];
            if (k & 8)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xffffff00) | ((unsigned long)packbuf[j++]));
            if (k & 16)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xffff00ff) | ((unsigned long)packbuf[j++]) << 8);
            if (k & 32)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xff00ffff) | ((unsigned long)packbuf[j++]) << 16);
            if (k & 64)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0x00ffffff) | ((unsigned long)packbuf[j++]) << 24);
            if (k & 128)
                nsyn[other].horz = (signed char)packbuf[j++];
            movefifoend[other] += 1u;
            while (j != packbufleng) {
                syncval[other][syncvalhead[other] & (MOVEFIFOSIZ - 1)] = packbuf[j++];
                syncvalhead[other]++;
            }
            for (i = 1; i < movesperpacket; i++) {
                copybufbyte(&nsyn[other], &inputfifo[movefifoend[other] & (MOVEFIFOSIZ - 1)][other],
                            sizeof(input));
                movefifoend[other] += 1u;
            }
            break;

        case 4:
            strcpy(recbuf, (char *)packbuf + 1);
            recbuf[packbufleng - 1] = 0;
            adduserquote(recbuf);
            sound(EXITMENUSOUND);
            status_changed = NUMPAGES;
            text_changed = NUMPAGES;
            break;

        case 5:
            m_level_number = level_number = packbuf[1];
            m_volume_number = volume_number = packbuf[2];
            m_player_skill = player_skill = packbuf[3];
            m_monsters_off = monsters_off = packbuf[4];
            m_respawn_monsters = respawn_monsters = packbuf[5];
            m_respawn_items = respawn_items = packbuf[6];
            m_respawn_inventory = respawn_inventory = packbuf[7];
            m_coop = packbuf[8];
            m_marker = marker = packbuf[9];
            m_ffire = ffire = packbuf[10];
            for (i = connecthead; i >= 0; i = connectpoint2[i]) {
                resetweapons(i);
                resetinventory(i);
            }
            newgame(volume_number, level_number, player_skill);
            coop = m_coop;
            enterlevel(MODE_GAME);
            break;

        case 6:
            if (packbuf[1] != BYTEVERSION) {
                gameexit(version_error);
            }
            for (i = 2; packbuf[i]; i++)
                player_names[other][i - 2] = packbuf[i];
            player_names[other][i - 2] = 0;
            break;

        case 9:
            for (i = 1; i < packbufleng; i++)
                wchoice[other][i - 1] = packbuf[i];
            break;

        case 7:
            if (numlumps == 0)
                break;
            if (SoundToggle == 0 || lockout == 1 || FXDevice == NumSoundCards)
                break;
            rtsptr = (char *)RTS_GetSound(packbuf[1] - 1);
            if (*rtsptr == 'C')
                FX_PlayVOC3D(rtsptr, 0, 0, 0, 255, -packbuf[1]);
            else
                FX_PlayWAV3D(rtsptr, 0, 0, 0, 255, -packbuf[1]);
            rtsplaying = 7;
            break;

        case 8:
            m_level_number = level_number = packbuf[1];
            m_volume_number = volume_number = packbuf[2];
            m_player_skill = player_skill = packbuf[3];
            m_monsters_off = monsters_off = packbuf[4];
            m_respawn_monsters = respawn_monsters = packbuf[5];
            m_respawn_items = respawn_items = packbuf[6];
            m_respawn_inventory = respawn_inventory = packbuf[7];
            m_coop = coop = packbuf[8];
            m_marker = marker = packbuf[9];
            m_ffire = ffire = packbuf[10];
            copybufbyte(packbuf + 10, boardfilename, packbufleng - 11);
            boardfilename[packbufleng - 11] = 0;
            for (i = connecthead; i >= 0; i = connectpoint2[i]) {
                resetweapons(i);
                resetinventory(i);
            }
            newgame(volume_number, level_number, player_skill);
            enterlevel(MODE_GAME);
            break;

        case 16:
            movefifoend[other] = movefifoplc = movefifosendplc = fakemovefifoplc = 0;
            syncvalhead[other] = syncvaltottail = 0L;
            /* fall through */
        case 17:
            j = 1;
            if ((movefifoend[other] & (TIMERUPDATESIZ - 1)) == 0)
                if (other == connecthead)
                    for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i]) {
                        if (i == myconnectindex)
                            otherminlag = (long)((signed char)packbuf[j]);
                        j++;
                    }
            osyn = &inputfifo[(movefifoend[other] - 1u) & (MOVEFIFOSIZ - 1)][0];
            nsyn = &inputfifo[(movefifoend[other]) & (MOVEFIFOSIZ - 1)][0];
            copybufbyte(&osyn[other], &nsyn[other], sizeof(input));
            k = packbuf[j++];
            if (k & 1)
                nsyn[other].fvel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
            if (k & 2)
                nsyn[other].svel = packbuf[j] + ((short)packbuf[j + 1] << 8), j += 2;
            if (k & 4)
                nsyn[other].avel = (signed char)packbuf[j++];
            if (k & 8)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xffffff00) | ((unsigned long)packbuf[j++]));
            if (k & 16)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xffff00ff) | ((unsigned long)packbuf[j++]) << 8);
            if (k & 32)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0xff00ffff) | ((unsigned long)packbuf[j++]) << 16);
            if (k & 64)
                nsyn[other].bits =
                    ((nsyn[other].bits & 0x00ffffff) | ((unsigned long)packbuf[j++]) << 24);
            if (k & 128)
                nsyn[other].horz = (signed char)packbuf[j++];
            movefifoend[other] += 1u;
            for (i = 1; i < movesperpacket; i++) {
                copybufbyte(&nsyn[other], &inputfifo[movefifoend[other] & (MOVEFIFOSIZ - 1)][other],
                            sizeof(input));
                movefifoend[other] += 1u;
            }
            if (j > packbufleng)
                printf(packet_error, j - packbufleng);
            while (j != packbufleng) {
                syncval[other][syncvalhead[other] & (MOVEFIFOSIZ - 1)] = packbuf[j++];
                syncvalhead[other]++;
            }
            break;

        case 127:
            break;

        case 250:
            playerreadyflag[other]++;
            break;

        case 255:
            gameexit(quit_notice);
            break;
        }
    }
}
