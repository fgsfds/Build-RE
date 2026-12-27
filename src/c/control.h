//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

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
*/
/* MACT control interface adapted from Deer-RE for PowerSlave.
 * See docs/C-RESTORATION-PROGRESS.md for sources and layout. */

#ifndef PS_CONTROL_H
#define PS_CONTROL_H

typedef struct {
    int button0;
    int button1;
    unsigned char dir;
} UserInput;

typedef struct {
    int dx, dy, dz, dyaw, dpitch, droll;
} ControlInfo;

enum { DIR_NORTH = 0, DIR_EAST = 2, DIR_SOUTH = 4, DIR_WEST = 6, DIR_NONE = 8 };

#ifdef CONTROL_DEFINE_OPTIONS
/* The four initialized controller options precede the CRC table in DGROUP. */
int CONTROL_GamePadPresent = 0;
int CONTROL_MouseEnabled = 0;
int CONTROL_JoystickEnabled = 0;
int CONTROL_JoystickPort = 0;
#else
extern int CONTROL_GamePadPresent;
extern int CONTROL_MouseEnabled;
extern int CONTROL_JoystickEnabled;
extern int CONTROL_JoystickPort;
#endif

extern unsigned long CONTROL_ButtonState1, CONTROL_ButtonState2;
extern unsigned long CONTROL_ButtonHeldState1, CONTROL_ButtonHeldState2;
extern int CONTROL_JoyPresent, CONTROL_MousePresent;
extern unsigned long CONTROL_JoysPresent[2];

void CONTROL_GetMouseDelta(int *x, int *y);
unsigned char CONTROL_GetMouseButtons(void);
int CONTROL_StartMouse(void);
void CONTROL_GetJoyAbs(unsigned short joy, unsigned short *x, unsigned short *y);
void CONTROL_GetJoyDelta(unsigned short joy, int *dx, int *dy);
unsigned char CONTROL_JoyButtons(unsigned short joy);
void CONTROL_SetJoyScale(unsigned short joy);
void CONTROL_SetupJoy(unsigned short joy, unsigned short minx, unsigned short maxx, unsigned short miny, unsigned short maxy);
int CONTROL_StartJoy(unsigned short joy);
void CONTROL_ShutJoy(unsigned short joy);
void CONTROL_CheckRange(int which);
void CONTROL_SetFlag(int which, int active);
int CONTROL_KeyboardFunctionPressed(int whichfunction);
void CONTROL_ClearKeyboardFunction(int which);
void CONTROL_DefineFlag(int which, int toggle);
int CONTROL_FlagActive(int which);
void CONTROL_MapKey(int which, unsigned char key1, unsigned char key2);
void CONTROL_MapButton(int whichfunction, int whichbutton, int doubleclicked);
void CONTROL_ClearFlags(void);
void CONTROL_ClearAssignments(void);
int CONTROL_ButtonFunctionPressed(int whichfunction);
void CONTROL_GetDeviceMovement(ControlInfo *info);
void CONTROL_GetUserInput(UserInput *input);
void CONTROL_ClearUserInput(UserInput *input);
void CONTROL_ClearButton(int which);
void CONTROL_GetButtonInput(void);
void CONTROL_GetGameInput(ControlInfo *info);
void CONTROL_WaitRelease(void);
void CONTROL_Ack(void);
void CONTROL_Startup(unsigned char device, int (*clock)(void), int ticks);
void CONTROL_Shutdown(void);
void CONTROL_GetDeviceButtons(void);

#endif
