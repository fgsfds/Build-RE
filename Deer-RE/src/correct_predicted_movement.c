/*
 * Adapted from NBlood/Redneck-Rampage-RE game8.c, playback and prediction.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game8.c
 */
#include "WEAPONS.H"
#include "PREDICT.H"

void predict_movement(void);
#pragma aux predict_movement modify exact [eax]

void correct_predicted_movement(void)
{
    int i;
    struct player_record *p;

    if (numplayers < 2)
        return;
    i = (move_fifo_plc - 1) & 255;
    p = &players[myconnectindex];
    if (p->posx == myxbak[i] && p->posy == myybak[i] && p->posz == myzbak[i] &&
        p->horiz == myhorizbak[i] && p->ang == myangbak[i])
        return;

    /* Rewind to the last synchronized move before replaying pending input. */
    myx = p->posx;
    omyx = p->oposx;
    myxvel = p->posxv;
    myy = p->posy;
    omyy = p->oposy;
    myyvel = p->posyv;
    myz = p->posz;
    omyz = p->oposz;
    myzvel = p->poszv;
    myang = p->ang;
    omyang = p->oang;
    mycursectnum = p->cursectnum;
    myhoriz = p->horiz;
    omyhoriz = p->ohoriz;
    myhorizoff = p->horizoff;
    omyhorizoff = p->ohorizoff;
    myjumpingcounter = p->jumping_counter;
    myjumpingtoggle = p->jumping_toggle;
    myonground = p->on_ground;
    myhardlanding = p->hard_landing;
    myreturntocenter = p->return_to_center;

    fake_move_fifo_plc = move_fifo_plc;
    while (fake_move_fifo_plc < move_fifo_end[myconnectindex])
        predict_movement();
}
