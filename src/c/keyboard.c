#include <dos.h>
extern void *memset(void *dst, int c, unsigned int n);
extern int stricmp(const char *s1, const char *s2);

extern int KeyboardStarted;
extern int PauseCount;
extern int ExtendedKeyFlag;
extern void (__interrupt __far *oldkeyboardisr)(void);

extern volatile int Keyhead;
extern volatile int Keytail;
extern unsigned char KeyboardQueue[256];
extern int KeyPadActive;
extern volatile unsigned char KB_LastScan;
extern unsigned char KB_KeyDown[128];
extern char *ScanStrings[0x6a];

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
    memset(KB_KeyDown, 0, 0x80);
}

char *KB_ScanCodeToString(unsigned char scancode) {
    if ((int)scancode >= 0x6a) {
        scancode = 0;
    }
    return ScanStrings[scancode];
}

unsigned char KB_StringToScanCode(char *str) {
    unsigned char i;
    for (i = 0; i < 0x6a; i++) {
        if (stricmp(ScanStrings[i], str) == 0) {
            return i;
        }
    }
    return 0;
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
