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
#include "keyboard.h"
#include <conio.h>
#include <dos.h>
#pragma intrinsic(inp, outp)

extern void *memset(void *dst, int c, unsigned int n);
extern int stricmp(const char *s1, const char *s2);

extern int printf(const char *fmt, ...);

/* The two character maps follow Apogee's published ISR tables.
 * The keypad period, slash and Enter use the PowerSlave logical slots.
 * See docs/KEYBOARD-DATA.md for the declarations and source notices.
 * Set 1 Pause make sequence, then the original DOS keyboard vector. */
static int KeyboardStarted = 0;
static unsigned char PauseScanCode[] = {0xe1, 0x1d, 0x45, 0xe1, 0x9d, 0xc5};
static void (__interrupt __far *oldkeyboardisr)(void) = 0;

static unsigned char ASCIINames[128] = {
    0, 27, '1', '2', '3', '4', '5', '6',
    '7', '8', '9', '0', '-', '=', 8, 9,
    'q', 'w', 'e', 'r', 't', 'y', 'u', 'i',
    'o', 'p', '[', ']', 13, 0, 'a', 's',
    'd', 'f', 'g', 'h', 'j', 'k', 'l', ';',
    '\'', '`', 0, '\\', 'z', 'x', 'c', 'v',
    'b', 'n', 'm', ',', '.', '/', 0, '*',
    0, ' ', 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, '7',
    '8', '9', '-', '4', '5', '6', '+', '1',
    '2', '3', '0', '.', 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, '/',
    13
};

static unsigned char ShiftNames[128] = {
    0, 27, '!', '@', '#', '$', '%', '^',
    '&', '*', '(', ')', '_', '+', 8, 9,
    'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I',
    'O', 'P', '{', '}', 13, 0, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', ':',
    '"', '~', 0, '|', 'Z', 'X', 'C', 'V',
    'B', 'N', 'M', '<', '>', '?', 0, '*',
    0, ' ', 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, '7',
    '8', '9', '-', '4', '5', '6', '+', '1',
    '2', '3', '0', '.', 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, '/',
    13
};

/* The five unused scan codes all select the same N/A string. */
static char *ScanStrings[0x6a] = {
    "N/A", "Escape", "1", "2", "3", "4", "5", "6",
    "7", "8", "9", "0", "-", "=", "BakSpc", "Tab",
    "Q", "W", "E", "R", "T", "Y", "U", "I",
    "O", "P", "[", "]", "Enter", "LCtrl", "A", "S",
    "D", "F", "G", "H", "J", "K", "L", ";",
    "'", "`", "LShift", "\\", "Z", "X", "C", "V",
    "B", "N", "M", ",", ".", "/", "RShift", "Kpad*",
    "LAlt", "Space", "CapLck", "F1", "F2", "F3", "F4", "F5",
    "F6", "F7", "F8", "F9", "F10", "NumLck", "ScrLck", "KPad7",
    "KPad8", "Kpad9", "Kpad-", "Kpad4", "KPad5", "KPad6", "Kpad+", "Kpad1",
    "Kpad2", "Kpad3", "Kpad0", "Kpad.", "N/A", "N/A", "N/A", "F11",
    "F12", "Pause", "Up", "Down", "Left", "Right", "Insert", "Delete",
    "N/A", "Home", "End", "PgUp", "PgDn", "RAlt", "RCtrl", "Kpad/",
    "KpdEnt", "PrtScn"
};

/* Map the byte following E0 to a logical scan code. */
static unsigned char ExtendedScanCodes[128] = {
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0x68, 0x66, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0x67, 0, 0x69,
    0x65, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0x61,
    0x5a, 0x63, 0, 0x5c, 0, 0x5d, 0, 0x62,
    0x5b, 0x64, 0x5e, 0x5f
};

#pragma data_seg("_BSS", "BSS")
volatile unsigned char KB_KeyDown[128] = {0};
static unsigned char KeyboardQueue[256] = {0};
static volatile int Keytail = 0;
static int KeyPadActive = 0;
static volatile int PauseCount = 0;
static volatile int Keyhead = 0;
static volatile int ExtendedKeyFlag = 0;
volatile unsigned char KB_LastScan = 0;
#pragma data_seg()

/* Keypad state and the final prefix clear use EBX in the DOS handler.
 * This identity keeps the register live without emitting an instruction. */
int key_state(int);
#pragma aux key_state = "" parm nomemory [ebx] value [ebx] modify exact [];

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
                    if (!key_state(KB_KeypadActive()) && ((scan >= 0x47 && scan <= 0x53) ||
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
            ExtendedKeyFlag = key_state(0);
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
