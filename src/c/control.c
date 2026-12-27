#include <dos.h>
#include <conio.h>
#pragma intrinsic(inp)

extern void *memset(void *dst, int c, unsigned int n);
extern void Error(const char *fmt, ...);
extern void CONTROL_CheckRange(int which);
extern void CONTROL_GetDeviceMovement(void *info);
extern void CONTROL_GetButtonInput(void);

typedef struct {
    unsigned short joyMinX;
    unsigned short joyMinY;
    unsigned short threshMinX;
    unsigned short threshMinY;
    unsigned short threshMaxX;
    unsigned short threshMaxY;
    unsigned short joyMaxX;
    unsigned short joyMaxY;
    unsigned short joyMultXL;
    unsigned short joyMultYL;
    unsigned short joyMultXH;
    unsigned short joyMultYH;
} JoystickDef;

extern JoystickDef JoyDefs[];
extern void CONTROL_GetUserInput(void *info);

typedef struct {
    int button0;
    int button1;
    int dir;
} UserInput;

extern unsigned long CONTROL_JoysPresent[];
extern unsigned char CONTROL_Flags[64];
extern unsigned char CONTROL_KeyMapping[64][2];
extern volatile unsigned char KB_KeyDown[];
extern long CONTROL_DeviceButtonMapping[16][2];
extern unsigned long CONTROL_ButtonState1;
extern unsigned long CONTROL_ButtonState2;
extern int CONTROL_Started;
extern int CONTROL_MouseEnabled;
extern int CONTROL_MousePresent;
extern int CONTROL_GamePadPresent;
extern int CONTROL_ButtonClickedState[16];
extern int CONTROL_DeviceButtonState[16];

typedef struct {
    unsigned char used : 1;
    unsigned char active : 1;
    unsigned char toggle : 1;
    unsigned char buttonheldstate : 1;
    unsigned char cleared : 1;
} controlflags;

void CONTROL_ShutJoy(unsigned short joy) {
    CONTROL_JoysPresent[joy] = 0;
}

void CONTROL_ClearKeyboardFunction(int which) {
    CONTROL_CheckRange(which);
    if (CONTROL_Flags[which] & 2) {
        KB_KeyDown[CONTROL_KeyMapping[which][0]] = 0;
        KB_KeyDown[CONTROL_KeyMapping[which][1]] = 0;
    }
}

void CONTROL_ClearFlags(void) {
    int i;
    for (i = 0; i < 64; i++) {
        CONTROL_Flags[i] &= 0xfd;
    }
}

void CONTROL_ClearAssignments(void) {
    memset(CONTROL_DeviceButtonMapping, 0x7f, 0x80);
    memset(CONTROL_KeyMapping, 0x7f, 0x80);
}

void CONTROL_ClearButton(int which) {
    CONTROL_CheckRange(which);
    if (which > 31) {
        CONTROL_ButtonState2 |= (0 << (which - 32));
    } else {
        CONTROL_ButtonState1 |= (0 << which);
    }
    CONTROL_Flags[which] |= 0x10;
}

void CONTROL_GetGameInput(void *info) {
    memset(info, 0, 0x18);
    CONTROL_GetDeviceMovement(info);
    CONTROL_GetButtonInput();
}

void CONTROL_WaitRelease(void) {
    unsigned char info[12];
    do {
        CONTROL_GetUserInput(info);
    } while (info[8] != 8 || *(long *)&info[0] != 0 || *(long *)&info[4] != 0);
}

int CONTROL_KeyboardFunctionPressed(int whichfunction) {
    int pressed = 0;
    CONTROL_CheckRange(whichfunction);
    if (CONTROL_Flags[whichfunction] & 2) {
        pressed = (KB_KeyDown[CONTROL_KeyMapping[whichfunction][0]] != 0);
        pressed |= (KB_KeyDown[CONTROL_KeyMapping[whichfunction][1]] != 0);
    }
    return pressed;
}

void CONTROL_DefineFlag(int which, int toggle) {
    controlflags *f;
    CONTROL_CheckRange(which);
    f = (controlflags *)&CONTROL_Flags[which];
    f->toggle = (unsigned char)toggle;
    f->active = 1;
    f->used = 0;
    f->buttonheldstate = 0;
    f->cleared = 0;
}

int CONTROL_FlagActive(int which) {
    CONTROL_CheckRange(which);
    return ((controlflags *)&CONTROL_Flags[which])->active;
}

void CONTROL_Shutdown(void) {
    unsigned short i;
    if (CONTROL_Started) {
        for (i = 0; i < 2; i++) {
            CONTROL_JoysPresent[i] = 0;
        }
        CONTROL_Started = 0;
    }
}

void CONTROL_SetFlag(int which, int active) {
    CONTROL_CheckRange(which);
    if (!((controlflags *)&CONTROL_Flags[which])->toggle) {
        ((controlflags *)&CONTROL_Flags[which])->used = (unsigned char)active;
    } else {
        if (active) {
            if (!((controlflags *)&CONTROL_Flags[which])->buttonheldstate) {
                ((controlflags *)&CONTROL_Flags[which])->used = !((controlflags *)&CONTROL_Flags[which])->used;
                ((controlflags *)&CONTROL_Flags[which])->buttonheldstate = 1;
            }
        } else {
            ((controlflags *)&CONTROL_Flags[which])->buttonheldstate = 0;
        }
    }
}

void CONTROL_MapKey(int which, unsigned char key1, unsigned char key2) {
    CONTROL_CheckRange(which);
    CONTROL_KeyMapping[which][0] = key1;
    CONTROL_KeyMapping[which][1] = key2;
}

unsigned char CONTROL_GetMouseButtons(void) {
    union REGS inregs, outregs;
    unsigned char buttons = 0;
    if (CONTROL_MouseEnabled) {
        inregs.w.ax = 3;
        int386(0x33, &inregs, &outregs);
        buttons = (unsigned char)outregs.w.bx;
    }
    return buttons;
}

void CONTROL_GetMouseDelta(int *x, int *y) {
    union REGS inregs, outregs;
    if (CONTROL_MousePresent) {
        inregs.w.ax = 0xb;
        int386(0x33, &inregs, &outregs);
        *x = ((short)outregs.w.cx) << 5;
        *y = ((short)outregs.w.dx) << 6;
    }
}

void CONTROL_MapButton(int whichfunction, int whichbutton, int doubleclicked) {
    CONTROL_CheckRange(whichfunction);
    if (whichbutton < 0 || whichbutton >= 16) {
        Error("CONTROL_MapButton : button %d out of valid range for %d buttons.", whichbutton, 16);
    }
    if (doubleclicked) {
        CONTROL_DeviceButtonMapping[whichbutton][1] = whichfunction;
    } else {
        CONTROL_DeviceButtonMapping[whichbutton][0] = whichfunction;
    }
}

int CONTROL_ButtonFunctionPressed(int whichfunction) {
    int i;
    int pressed = 0;
    CONTROL_CheckRange(whichfunction);
    if (CONTROL_Flags[whichfunction] & 2) {
        for (i = 0; i < 16; i++) {
            if (CONTROL_DeviceButtonMapping[i][1] == whichfunction) {
                pressed |= CONTROL_ButtonClickedState[i];
            }
            if (CONTROL_DeviceButtonMapping[i][0] == whichfunction) {
                pressed |= CONTROL_DeviceButtonState[i];
            }
        }
    }
    return pressed;
}


void CONTROL_Ack(void) {
    UserInput info;
    UserInput oldinfo;
    int b0, b1;

    CONTROL_GetUserInput(&oldinfo);
    do {
        CONTROL_GetUserInput(&info);
        if (info.button0 == 0) {
            oldinfo.button0 = 0;
        }
        if (info.button1 == 0) {
            oldinfo.button1 = 0;
        }
        b0 = (oldinfo.button0 == 0 && info.button0 != 0);
        b1 = (oldinfo.button1 == 0 && info.button1 != 0);
    } while (!b0 && !b1);
}


void CONTROL_SetJoyScale(unsigned short joy) {
    JoystickDef *def;
    def = &JoyDefs[joy];
    def->joyMultXL = 0x8000 / (def->threshMinX - def->joyMinX);
    def->joyMultXH = 0x8000 / (def->joyMaxX - def->threshMaxX);
    def->joyMultYL = 0x8000 / (def->threshMinY - def->joyMinY);
    def->joyMultYH = 0x8000 / (def->joyMaxY - def->threshMaxY);
}

void CONTROL_SetupJoy(unsigned short joy, unsigned short minx, unsigned short maxx, unsigned short miny, unsigned short maxy) {
    unsigned short d, r;
    JoystickDef *def;

    def = &JoyDefs[joy];
    def->joyMinX = minx;
    def->joyMaxX = maxx;
    r = maxx - minx;
    d = r / 3;
    def->threshMinX = (r / 2) - d + minx;
    def->threshMaxX = (r / 2) + d + minx;

    def->joyMinY = miny;
    def->joyMaxY = maxy;
    r = maxy - miny;
    d = r / 3;
    def->threshMinY = (r / 2) - d + miny;
    def->threshMaxY = (r / 2) + d + miny;

    CONTROL_SetJoyScale(joy);
}
