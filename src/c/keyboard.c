/* SPDX-License-Identifier: GPL-2.0-or-later */
/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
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

*/

/* MACT keyboard routines adapted from Deer-RE's key events and the
 * DOS interrupt protocol in Apogee's ROTT ISR.C. See docs/C-RESTORATION-PROGRESS.md.
 */
#include <conio.h>
#include <dos.h>
#pragma intrinsic(inp, outp)

extern void *memset(void *dst, int c, unsigned int n);
extern int stricmp(const char *s1, const char *s2);

extern int KeyboardStarted;
extern volatile int PauseCount;
extern volatile int ExtendedKeyFlag;
extern void (__interrupt __far *oldkeyboardisr)(void);

extern volatile int Keyhead;
extern volatile int Keytail;
extern unsigned char KeyboardQueue[256];
extern int KeyPadActive;
extern volatile unsigned char KB_LastScan;
extern volatile unsigned char KB_KeyDown[128];
extern char *ScanStrings[0x6a];

extern int printf(const char *fmt, ...);
extern unsigned char PauseScanCode[];
extern unsigned char ExtendedScanCodes[];
extern unsigned char ShiftNames[], ASCIINames[];
void KB_Addch(unsigned char ch);
int KB_KeypadActive(void);

/* Startup takes this private entry's address. Two register choices in
 * the final flag clear are unresolved. Exclude the entire ISR from C credit. */
static void __interrupt __far KB_Isr(void) {
    int raw, scan, released;
    unsigned char control;
    int process;
    unsigned char ch;

    raw = inp(0x60);
    control = inp(0x61);
    outp(0x61, control | 0x80);
    outp(0x61, control);

    /* Consume the six-byte Pause sequence before toggling its logical key. */
    process = 1;
    if (raw == (int)PauseScanCode[PauseCount]) {
        PauseCount++;
        if (PauseCount == 6) {
            raw = 0x59;
            if (KB_KeyDown[0x59]) {
                raw = 0xd9;
            }
            PauseCount = 0;
        } else {
            process = 0;
        }
    }

    if (process) {
        PauseCount = 0;
        if (raw == 0xe0) {
            ExtendedKeyFlag = 1;
        } else {
            released = raw & 0x80;
            scan = raw & 0x7f;
            /* Ignore the synthetic Shift codes in extended key sequences. */
            if (ExtendedKeyFlag) {
                if (scan == 0x2a || scan == 0x36) {
                    raw = 0;
                } else {
                    scan = ExtendedScanCodes[scan];
                }
            }
            if (raw) {
                if (released) {
                    KB_KeyDown[scan] = 0;
                } else {
                    KB_KeyDown[scan] = 1;
                    KB_LastScan = scan;
                    if (!KB_KeypadActive() && ((scan >= 0x47 && scan <= 0x53) ||
                        (scan >= 0x67 && scan <= 0x68) || scan == 0x37)) {
                        ch = 0;
                    } else if (KB_KeyDown[0x36] || KB_KeyDown[0x2a]) {
                        ch = ShiftNames[scan];
                    } else {
                        ch = ASCIINames[scan];
                    }
                    /* DOS extended keys occupy two queue entries. */
                    if (!ch) {
                        KB_Addch(0);
                        KB_Addch(scan);
                    } else {
                        KB_Addch(ch);
                    }
                }
            }
            ExtendedKeyFlag = 0;
        }
    }
    outp(0x20, 0x20);
}

int KB_KeyWaiting(void) {
    return Keyhead != Keytail;
}

unsigned char KB_Getch(void) {
    unsigned char ch;
    while (!KB_KeyWaiting()) {
    }
    ch = KeyboardQueue[Keyhead];
    Keyhead = (Keyhead + 1) & 0xff;
    return ch;
}

void KB_Addch(unsigned char ch) {
    int next;
    next = (Keytail + 1) & 0xff;
    if (next != Keyhead) {
        KeyboardQueue[Keytail] = ch;
        Keytail = next;
    }
}

void KB_TurnKeypadOn(void) {
    KeyPadActive = 1;
}

void KB_TurnKeypadOff(void) {
    KeyPadActive = 0;
}

int KB_KeypadActive(void) {
    return KeyPadActive;
}

void KB_FlushKeyboardQueue(void) {
    Keyhead = 0;
    Keytail = 0;
}

void KB_ClearKeysDown(void) {
    KB_LastScan = 0;
    memset((void *)KB_KeyDown, 0, 0x80);
}

char *KB_ScanCodeToString(unsigned char scancode) {
    if ((int)scancode >= 0x6a) {
        scancode = 0;
    }
    return ScanStrings[scancode];
}

unsigned char KB_StringToScanCode(char *str) {
    unsigned char i;
    for (i = 0; (int)i < 0x6a; i++) {
        if (stricmp(ScanStrings[i], str) == 0) {
            return i;
        }
    }
    return 0;
}

void KB_Startup(void) {
    if (!KeyboardStarted) {
        KeyboardStarted = 1;
        PauseCount = 0;
        ExtendedKeyFlag = 0;
        KeyPadActive = 0;
        KB_FlushKeyboardQueue();
        KB_ClearKeysDown();
        oldkeyboardisr = _dos_getvect(9);
        _dos_setvect(0x8009, KB_Isr);
        printf("KB_Startup: Keyboard Started\n");
    }
}

void KB_Shutdown(void) {
    if (KeyboardStarted) {
        _dos_setvect(9, oldkeyboardisr);
        KeyboardStarted = 0;
        PauseCount = 0;
        ExtendedKeyFlag = 0;
        KB_FlushKeyboardQueue();
        KB_ClearKeysDown();
        *(unsigned short *)0x41c = *(unsigned short *)0x41a;
    }
}
