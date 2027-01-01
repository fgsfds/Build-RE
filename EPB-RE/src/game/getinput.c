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

#include "player.h"
#include "world.h"
#include "gameio.h"
#include "mul9.h"

#define MODE_MENU 1
#define MODE_TYPE 16
#define NORMALTURN 10
#define PREAMBLETURN 5
#define TURBOTURNTIME 15
#define MAXVEL 2570
#define MAXSVEL 2570
#define MAXANGVEL 127
#define MAXHORIZ 127
#define BUTTON(b) ((control_buttons[(b) >> 5] >> ((b) & 31)) & 1)
#define KB_KeyPressed(sc) (KB_KeyDown[sc] != 0)
#define sc_Pause 89
#define sc_Escape 1

#ifdef GAME_UPDATE
#define RECOVERY_TICKS 80
#define RUN_TICKS 20
#define INTERVAL_LIMIT 20
#define INTERVAL_ADD 1
#define RUN_DEC 3
#define LOW_DEC 5
#else
#define RECOVERY_TICKS 30
#define RUN_TICKS 100
#define INTERVAL_LIMIT 40
#define INTERVAL_ADD 2
#define RUN_DEC 1
#define LOW_DEC 4
#endif

typedef struct {
    long dx, dy, dz, dyaw, dpitch, droll;
} ControlInfo;
extern long vel, svel, angvel, horiz, fricxv, fricyv;
extern long lastcontroltime, turnheldtime, auto_run, mouseflip, game_mode;
extern volatile long totalclock;
extern long myaimmode, omyaimstat, myaimstat, MouseAiming, CONTROL_JoystickEnabled;
extern unsigned long control_buttons[2], panel_timer;
extern long panel_period, move_speed, folfvel, folavel;
extern struct Input loc;
extern short pause_on, numplayers, myang, sintable[];
extern unsigned char gamequit, scrollmode, overhead_on;
extern volatile unsigned char KB_KeyDown[];
extern signed char multiflag, multiwhat, multipos;
extern void CONTROL_GetInput(ControlInfo *), FTA(short, struct Player *);
extern void switch_to_player(int, int, int);

#define gamefunc_Move_Forward 0
#define gamefunc_Move_Backward 1
#define gamefunc_Turn_Left 2
#define gamefunc_Turn_Right 3
#define gamefunc_Strafe 4
#define gamefunc_Fire 5
#define gamefunc_Open 6
#define gamefunc_Run 7
#define gamefunc_Jump 9
#define gamefunc_Crouch 10
#define gamefunc_Look_Up 11
#define gamefunc_Look_Down 12
#define gamefunc_Look_Left 13
#define gamefunc_Look_Right 14
#define gamefunc_Strafe_Left 15
#define gamefunc_Strafe_Right 16
#define gamefunc_Aim_Up 17
#define gamefunc_Aim_Down 18
#define gamefunc_Weapon_1 19
#define gamefunc_Weapon_2 20
#define gamefunc_Weapon_3 21
#define gamefunc_Weapon_4 22
#define gamefunc_Weapon_5 23
#define gamefunc_Weapon_6 24
#define gamefunc_Weapon_7 25
#define gamefunc_Weapon_8 26
#define gamefunc_Inventory 29
#define gamefunc_Inventory_Left 30
#define gamefunc_Inventory_Right 31
#define gamefunc_Holo_Duke 32
#define gamefunc_Jetpack 33
#define gamefunc_NightVision 34
#define gamefunc_MedKit 35
#define gamefunc_TurnAround 36
#define gamefunc_Center_View 41
#define gamefunc_Holster_Weapon 42
#define gamefunc_Mouse_Aiming 46
#define gamefunc_Steroids 48
#define gamefunc_Quick_Kick 49

void getinput(short snum)
{
    short weapon_request, daang;
    ControlInfo info;
    long tics;
    int running;
    long turnamount;
    long keymove;
    long momx, momy;
    struct Player *p;

    momx = momy = 0;
    p = &ps[snum];

    CONTROL_GetInput(&info);

    if ((p->gm & MODE_MENU) || (p->gm & MODE_TYPE) || (pause_on && !KB_KeyPressed(sc_Pause))) {
        loc.fvel = vel = 0;
        loc.svel = svel = 0;
        loc.avel = angvel = 0;
        loc.horz = horiz = 0;
        loc.bits = (((unsigned long)gamequit) << 26);
        info.dz = info.dyaw = 0;
        return;
    }

    tics = totalclock - (unsigned long)lastcontroltime;
    lastcontroltime = totalclock;

    if (MouseAiming)
        myaimmode = BUTTON(gamefunc_Mouse_Aiming);
    else {
        omyaimstat = myaimstat;
        myaimstat = BUTTON(gamefunc_Mouse_Aiming);
        if (myaimstat > omyaimstat) {
            myaimmode ^= 1;
            FTA(44 + myaimmode, p);
        }
    }

    if (multiflag == 1) {
        loc.bits = 1 << 17;
        loc.bits |= (unsigned long)multiwhat << 18;
        loc.bits |= (unsigned long)multipos << 19;
        multiflag = 0;
        return;
    }

    loc.bits = BUTTON(gamefunc_Jump);
    loc.bits |= BUTTON(gamefunc_Crouch) << 1;
    loc.bits |= BUTTON(gamefunc_Fire) << 2;
    loc.bits |= BUTTON(gamefunc_Aim_Up) << 3;
    loc.bits |= BUTTON(gamefunc_Aim_Down) << 4;
    loc.bits |= BUTTON(gamefunc_Run) << 5;

    loc.bits |= BUTTON(gamefunc_Look_Left) << 6;
    loc.bits |= BUTTON(gamefunc_Look_Right) << 7;

    /* EPB switches immediately. The original four packet bits
     * for a weapon request remain clear. */
    weapon_request = 0;
    if (BUTTON(gamefunc_Weapon_1)) {
        if (game_mode && p->team_slot != 0)
            switch_to_player(0, snum, 0);
        else if (!game_mode)
            p->curr_weapon = 1;
    }
    if (BUTTON(gamefunc_Weapon_2)) {
        if (game_mode && p->team_slot != 1)
            switch_to_player(1, snum, 0);
        else if (!game_mode)
            p->curr_weapon = 2;
    }
    if (BUTTON(gamefunc_Weapon_3)) {
        if (game_mode && p->team_slot != 2)
            switch_to_player(2, snum, 0);
        else if (!game_mode)
            p->curr_weapon = 3;
    }
    if (BUTTON(gamefunc_Weapon_4)) {
        if (game_mode && p->team_slot != 3)
            switch_to_player(3, snum, 0);
        else if (!game_mode)
            p->curr_weapon = 4;
    }
    if (BUTTON(gamefunc_Weapon_5)) {
        if (game_mode && p->team_slot != 4)
            switch_to_player(4, snum, 0);
        else if (!game_mode)
            p->curr_weapon = 5;
    }
    if (BUTTON(gamefunc_Weapon_6)) {
        if (game_mode && p->team_slot != 5)
            switch_to_player(5, snum, 0);
#ifdef GAME_UPDATE
        else if (!game_mode)
            p->curr_weapon = 6;
#endif
    }
    if (BUTTON(gamefunc_Weapon_7)) {
        if (game_mode && p->team_slot != 6)
            switch_to_player(6, snum, 0);
#ifdef GAME_UPDATE
        else if (!game_mode)
            p->curr_weapon = 7;
#endif
    }
    if (BUTTON(gamefunc_Weapon_8)) {
#ifndef GAME_UPDATE
        if (game_mode && p->team_slot != 7)
            switch_to_player(7, snum, 0);
#else
        if (!game_mode)
            p->curr_weapon = 8;
#endif
    }
    loc.bits |= (unsigned long)weapon_request << 8;
    loc.bits |= BUTTON(gamefunc_Steroids) << 12;
    loc.bits |= BUTTON(gamefunc_Look_Up) << 13;
    loc.bits |= BUTTON(gamefunc_Look_Down) << 14;
    loc.bits |= BUTTON(gamefunc_NightVision) << 15;
    loc.bits |= BUTTON(gamefunc_MedKit) << 16;
    loc.bits |= BUTTON(gamefunc_Center_View) << 18;
    loc.bits |= BUTTON(gamefunc_Holster_Weapon) << 19;
    loc.bits |= BUTTON(gamefunc_Inventory_Left) << 20;
    loc.bits |= KB_KeyPressed(sc_Pause) << 21;
    loc.bits |= BUTTON(gamefunc_Quick_Kick) << 22;
    loc.bits |= (unsigned long)myaimmode << 23;
    loc.bits |= BUTTON(gamefunc_Holo_Duke) << 24;
    loc.bits |= BUTTON(gamefunc_Jetpack) << 25;
    loc.bits |= (((unsigned long)gamequit) << 26);
    loc.bits |= BUTTON(gamefunc_Inventory_Right) << 27;
    loc.bits |= BUTTON(gamefunc_TurnAround) << 28;
    loc.bits |= BUTTON(gamefunc_Open) << 29;
    loc.bits |= BUTTON(gamefunc_Inventory) << 30;
    loc.bits |= (unsigned long)KB_KeyPressed(sc_Escape) << 31;

    running = BUTTON(gamefunc_Run) | auto_run;
    svel = vel = angvel = horiz = 0;

    if (CONTROL_JoystickEnabled)
        if (running)
            info.dz *= 2UL;

    if (BUTTON(gamefunc_Strafe))
        svel = (long)(0UL - info.dyaw) / 8;
    else
        angvel = info.dyaw / 64;

    if (myaimmode) {
        if (mouseflip)
            horiz -= info.dz / (314 - 128);
        else
            horiz += info.dz / (314 - 128);

        info.dz = 0;
    }

    svel -= (unsigned long)info.dx;
    vel = (long)(0UL - info.dz) >> 6;

    /* move_speed and panel_period start positive. The slot's status is
     * restored while walking and consumed when running backward. */
    if (running) {
        turnamount = NORMALTURN << 1;
        keymove = move_speed * 4UL;
    } else {
        turnamount = NORMALTURN;
        keymove = move_speed * 2UL;
        if (panel_timer % RECOVERY_TICKS == 0 && p->initial_status < 100) {
            p->initial_status += 1UL;
            if (move_speed < 40)
                move_speed += 2;
            if (panel_period < INTERVAL_LIMIT)
                panel_period += INTERVAL_ADD;
        }
    }

    if (BUTTON(gamefunc_Strafe)) {
        if (BUTTON(gamefunc_Turn_Left)) {
            svel += (unsigned long)keymove;
        }
        if (BUTTON(gamefunc_Turn_Right)) {
            svel -= (unsigned long)keymove;
        }
    } else {
        if (BUTTON(gamefunc_Turn_Left)) {
            turnheldtime += (unsigned long)tics;
            if (turnheldtime >= TURBOTURNTIME) {
                angvel -= turnamount;
            } else {
                angvel -= PREAMBLETURN;
            }
        } else if (BUTTON(gamefunc_Turn_Right)) {
            turnheldtime += (unsigned long)tics;
            if (turnheldtime >= TURBOTURNTIME) {
                angvel += turnamount;
            } else {
                angvel += PREAMBLETURN;
            }
        } else {
            turnheldtime = 0;
        }
    }

    if (BUTTON(gamefunc_Strafe_Left))
        svel += (unsigned long)keymove;

    if (BUTTON(gamefunc_Strafe_Right))
        svel -= (unsigned long)keymove;

    if (BUTTON(gamefunc_Move_Forward))
        vel += (unsigned long)keymove;

    if (BUTTON(gamefunc_Move_Backward)) {
        vel -= (unsigned long)keymove;

        if (running && panel_timer % RUN_TICKS == 0 && p->initial_status >= 0) {
            p->initial_status--;
            if (panel_period > 4)
                move_speed -= (unsigned long)RUN_DEC;
            else
                move_speed -= (unsigned long)LOW_DEC;
            if (move_speed <= 0)
                move_speed = 1;
            if (panel_period > 3)
                panel_period -= 2;
        }
    }

    if (vel < -MAXVEL)
        vel = -MAXVEL;
    if (vel > MAXVEL)
        vel = MAXVEL;
    if (svel < -MAXSVEL)
        svel = -MAXSVEL;
    if (svel > MAXSVEL)
        svel = MAXSVEL;
    if (angvel < -MAXANGVEL)
        angvel = -MAXANGVEL;
    if (angvel > MAXANGVEL)
        angvel = MAXANGVEL;
    if (horiz < -MAXHORIZ)
        horiz = -MAXHORIZ;
    if (horiz > MAXHORIZ)
        horiz = MAXHORIZ;

    if (scrollmode && overhead_on) {
        folfvel = vel;
        folavel = angvel;
        loc.fvel = 0;
        loc.svel = 0;
        loc.avel = 0;
        loc.horz = 0;
        return;
    }

    if (numplayers > 1)
        daang = myang;
    else
        daang = p->ang;

    momx = mulscale9(vel, sintable[(daang + 2560) & 2047]);
    momy = mulscale9(vel, sintable[(daang + 2048) & 2047]);

    momx += mulscale9(svel, sintable[(daang + 2048) & 2047]);
    momy += mulscale9(svel, sintable[(daang + 1536) & 2047]);

    momx += (unsigned long)fricxv;
    momy += (unsigned long)fricyv;

    loc.fvel = momx;
    loc.svel = momy;
    loc.avel = angvel;
    loc.horz = horiz;
}
