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

/* MACT keyboard interface adapted for PowerSlave. */
#ifndef PS_KEYBOARD_H
#define PS_KEYBOARD_H

extern volatile unsigned char KB_KeyDown[128];
extern volatile unsigned char KB_LastScan;

int KB_KeyWaiting(void);
unsigned char KB_Getch(void);
void KB_Addch(unsigned char ch);
void KB_TurnKeypadOn(void);
void KB_TurnKeypadOff(void);
int KB_KeypadActive(void);
void KB_FlushKeyboardQueue(void);
void KB_ClearKeysDown(void);
char *KB_ScanCodeToString(unsigned char scancode);
unsigned char KB_StringToScanCode(char *str);
void KB_Startup(void);
void KB_Shutdown(void);

#endif
