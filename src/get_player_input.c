/*
 * Adapted from NBlood/Redneck-Rampage-RE player3.c, Deer player input.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/player3.c
 */

#include "INPUT.H"

typedef struct {
    long dx, dy, dz, dyaw, dpitch, droll;
} ControlInfo;

extern long lastcontroltime, turnheldtime;
extern long sneak_time, sneak_on, last_input_z, input_poll_count;
extern long fricxv, fricyv;
extern unsigned long CONTROL_ButtonState1, CONTROL_ButtonState2;
extern int CONTROL_JoystickEnabled;
extern volatile unsigned char keystatus[256];
extern unsigned char gamequit;
extern char multiflag;
extern signed char multiwhat, multipos;
extern short myang;
#define KEY_PRESSED(scan) (keystatus[(scan)] != 0)

#define BUTTON(x)                                                                              \
    (((x) > 31) ? ((CONTROL_ButtonState2 >> ((x) - 32)) & 1)                                   \
                : ((CONTROL_ButtonState1 >> (x)) & 1))

void CONTROL_GetInput(ControlInfo *);
#pragma aux CONTROL_GetInput modify exact [eax]
int get_hunt_pause(void);
#pragma aux get_hunt_pause modify exact [eax]
void random_say_it(unsigned long);
#pragma aux random_say_it modify exact [eax]
void hunt_key_input(void);
#pragma aux hunt_key_input modify exact [eax]

long mulscale9(long, short);
#pragma aux mulscale9 = "imul edx" "shrd eax,edx,9" parm nomemory [eax][edx] value [eax] modify exact [eax edx];

void clear_sneaking(void)
{
    sneak_time = 0;
    sneak_on = 0;
}

int get_sneaking(void)
{
    if ((long)totalclock - sneak_time >= 30 && BUTTON(10)) {
        sneak_time = (long)totalclock;
        sneak_on ^= 1;
    }
    return sneak_on;
}

void get_player_input(short snum)
{
    /* Declaration order controls the Watcom stack slots and the shared sine index. */
    int strafe, forward, sneaking;
    long tics;
    long momx;
    int backward;
    long keymove;
    ControlInfo info;
    int running;
    long turnamount;
    long momy;
    int jumping;
    short daang;
    struct player_record *p;

    p = &players[snum];
    momx = momy = 0;
    CONTROL_GetInput(&info);
    if ((p->game_mode & 1) || (p->game_mode & 16) || (ud.pause_on && !KEY_PRESSED(89))) {
        loc.fvel = vel = 0;
        loc.svel = svel = 0;
        loc.avel = angvel = 0;
        loc.horz = horiz = 0;
        loc.bits = ((long)gamequit) << 26;
        info.dz = info.dyaw = 0;
        return;
    }

    tics = (long)totalclock - lastcontroltime;
    lastcontroltime = (long)totalclock;
    running = ud.auto_run | BUTTON(7);
    strafe = BUTTON(4);
    sneaking = get_sneaking();
    if (sneaking)
        running = 0;

    forward = BUTTON(0);
    backward = BUTTON(1);
    jumping = BUTTON(9);
    if (sectors[p->cursectnum].hitag == 2003)
        jumping = 0;

    loc.bits = jumping | (sneaking << 1);
    if (loc.bits & 2)
        loc.bits &= ~1;
    loc.bits |= BUTTON(5) << 2;
    loc.bits |= BUTTON(17) << 3;
    loc.bits |= BUTTON(18) << 4;
    loc.bits |= running << 5;
    loc.bits |= BUTTON(12) << 14;
    loc.bits |= BUTTON(11) << 13;

    if (multiflag == 1) {
        loc.bits |= 1 << 17;
        loc.bits |= multiwhat << 18;
        loc.bits |= multipos << 19;
        multiflag = 0;
        return;
    }

    loc.bits |= BUTTON(41) << 18;
    loc.bits |= KEY_PRESSED(89) << 21;
    loc.bits |= 1 << 23;
    loc.bits |= BUTTON(36) << 28;

    svel = vel = angvel = horiz = 0;
    if (CONTROL_JoystickEnabled && running)
        info.dz *= 2;
    if (strafe)
        svel = -info.dyaw / 8;
    else
        angvel = info.dyaw / 64;
    if (ud.mouseflip)
        horiz -= info.dz / 186;
    else
        horiz += info.dz / 186;
    /* The original consumes dz for look input and clears it before forward movement. */
    info.dz = 0;
    svel -= info.dx;
    vel = -info.dz >> 6;

    if (sneaking) {
        turnamount = 2;
        keymove = 3;
    } else if (running) {
        turnamount = 16;
        keymove = 24;
    } else {
        turnamount = 8;
        keymove = 12;
    }

    if (strafe) {
        if (BUTTON(2))
            svel += keymove;
        if (BUTTON(3))
            svel -= keymove;
    } else {
        if (BUTTON(2)) {
            turnheldtime += tics;
            if (turnheldtime >= 15)
                angvel -= turnamount;
            else
                angvel -= 5;
        } else if (BUTTON(3)) {
            turnheldtime += tics;
            if (turnheldtime >= 15)
                angvel += turnamount;
            else
                angvel += 5;
        } else
            turnheldtime = 0;
    }

    if (forward)
        vel += keymove;
    if (backward)
        vel -= keymove >> 1;
    if (sectors[p->cursectnum].hitag == 2003)
        vel >>= 1;

    if (vel < -34)
        vel = -34;
    if (vel > 34)
        vel = 34;
    if (svel < -12)
        svel = -12;
    if (svel > 12)
        svel = 12;
    if (angvel < -127)
        angvel = -127;
    if (angvel > 127)
        angvel = 127;
    if (horiz < -127)
        horiz = -127;
    if (horiz > 127)
        horiz = 127;
    if (running && get_hunt_pause())
        vel <<= 3;

    /* Resolve forward and strafe speeds in the Build 2048-angle coordinate system. */
    if (numplayers > 1)
        daang = myang;
    else
        daang = p->ang;
    momx = mulscale9(vel, sintable[(daang + 2560) & 2047]);
    momy = mulscale9(vel, sintable[(daang + 2048) & 2047]);
    momx += mulscale9(svel, sintable[(daang + 2048) & 2047]);
    momy += mulscale9(svel, sintable[(daang + 1536) & 2047]);
    momx += fricxv;
    momy += fricyv;
    loc.fvel = momx;
    loc.svel = momy;
    loc.avel = angvel;
    loc.horz = horiz;

    p->active_input = 0;
    if (loc.fvel || loc.svel || loc.avel || (loc.bits & 4) || p->posz != last_input_z)
        p->active_input = 1;
    last_input_z = p->posz;
    p->running = running;
    if (vel == 0)
        p->running = 0;
    p->moving = forward | backward;
    if (p->active_input)
        random_say_it(256);

    input_poll_count++;
    if (input_poll_count == 2) {
        hunt_key_input();
        input_poll_count = 0;
    }
}
