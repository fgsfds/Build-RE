/* MACT control interface adapted from Deer-RE for PowerSlave.
 * See docs/C-RESTORATION-PROGRESS.md for sources and layout. */
#include <dos.h>
#include <conio.h>
#define CONTROL_DEFINE_OPTIONS
#include "control.h"
#pragma intrinsic(inp)

extern void *memset(void *dst, int c, unsigned int n);
extern int printf(const char *fmt, ...);
extern void Error(const char *fmt, ...);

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

extern volatile unsigned char KB_KeyDown[128];

typedef struct {
    unsigned char active : 1;
    unsigned char used : 1;
    unsigned char toggle : 1;
    unsigned char buttonheldstate : 1;
    unsigned char cleared : 1;
} controlflags;

extern unsigned short Joy_x, Joy_y;
extern unsigned char Joy_xs, Joy_ys, Joy_xb, Joy_yb;
/* The polling loop in joystick.s saves EBP and flags. */
extern void JoyStick_Vals(void);
#pragma aux JoyStick_Vals modify exact [eax ebx ecx edx esi edi];

enum { SC_UP = 0x5a, SC_DOWN, SC_LEFT, SC_RIGHT };
enum { SC_ESCAPE = 1, SC_ENTER = 0x1c, SC_SPACE = 0x39,
       SC_KPAD8 = 0x48, SC_KPAD4 = 0x4b, SC_KPAD6 = 0x4d, SC_KPAD2 = 0x50 };

#pragma data_seg("_BSS", "BSS")
/* Preserve the original order of the private and public state. */
static int CONTROL_ButtonClickedTime[16] = {0};
static int CONTROL_ButtonClickedState[16] = {0};
static int CONTROL_ButtonClicked[16] = {0};
static unsigned char CONTROL_ButtonClickedCount[16] = {0};
static long CONTROL_DeviceButtonMapping[16][2] = {0};
static int CONTROL_DeviceButtonState[16] = {0};
static controlflags CONTROL_Flags[64] = {0};
static JoystickDef JoyDefs[2] = {0};
static unsigned char CONTROL_KeyMapping[64][2] = {0};
unsigned long CONTROL_JoysPresent[2] = {0};
static int (*GetTime)(void) = 0;
static int CONTROL_UserInputCleared[3] = {0};
static int ticrate = 0;
static int CONTROL_DoubleClickSpeed = 0;
static int CONTROL_Started = 0;
unsigned long CONTROL_ButtonHeldState1 = 0;
unsigned long CONTROL_ButtonHeldState2 = 0;
int CONTROL_MousePresent = 0;
int CONTROL_JoyPresent = 0;
unsigned long CONTROL_ButtonState1 = 0;
unsigned long CONTROL_ButtonState2 = 0;
#pragma data_seg()

#define LIMIT_AXIS(a) do { \
    if ((a) > 32767) (a) = 32767; \
    if ((a) < -32767) (a) = -32767; \
} while (0)

void CONTROL_GetMouseDelta(int *x, int *y) {
    union REGS inregs, outregs;
    short dx, dy;
    if (CONTROL_MousePresent) {
        inregs.w.ax = 0xb;
        int386(0x33, &inregs, &outregs);
        dx = (short)outregs.w.cx;
        *x = dx * 32;
        dy = (short)outregs.w.dx;
        *y = dy * 64;
    }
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

int CONTROL_StartMouse(void) {
    union REGS inregs, outregs;
    inregs.w.ax = 0;
    int386(0x33, &inregs, &outregs);
    return (int)outregs.w.ax == 0xffff;
}

void CONTROL_GetJoyAbs(unsigned short joy, unsigned short *x, unsigned short *y) {
    if (joy) {
        Joy_x = 0;
        Joy_y = 0;
        Joy_xs = 2;
        Joy_ys = 3;
        Joy_xb = 4;
        Joy_yb = 8;
    } else {
        Joy_x = 0;
        Joy_y = 0;
        Joy_xs = 0;
        Joy_ys = 1;
        Joy_xb = 1;
        Joy_yb = 2;
    }
    JoyStick_Vals();
    *x = Joy_x;
    *y = Joy_y;
}

/* The low-side subtraction consumes AX. The empty identity preserves
 * both the sample and its width without adding instructions. */
unsigned short axis_sample(unsigned short);
#pragma aux axis_sample = "" parm nomemory [ax] value [ax] modify exact [];

void CONTROL_GetJoyDelta(unsigned short joy, int *dx, int *dy) {
    unsigned short y, x;
    JoystickDef *def;
    CONTROL_GetJoyAbs(joy, &x, &y);
    def = &JoyDefs[joy];
    if (x < def->threshMinX) {
        if (x < def->joyMinX)
            x = def->joyMinX;
        x = axis_sample(x) - def->threshMinX;
        x = -x;
        x *= def->joyMultXL;
        *dx = x;
        *dx = -*dx;
    } else if (x > def->threshMaxX) {
        if (x > def->joyMaxX)
            x = def->joyMaxX;
        x -= def->threshMaxX;
        x *= def->joyMultXH;
        *dx = x;
    } else {
        *dx = 0;
    }
    if (y < def->threshMinY) {
        if (y < def->joyMinY)
            y = def->joyMinY;
        y = axis_sample(y) - def->threshMinY;
        y = -y;
        y *= def->joyMultYL;
        *dy = y;
        *dy = -*dy;
    } else if (y > def->threshMaxY) {
        if (y > def->joyMaxY)
            y = def->joyMaxY;
        y -= def->threshMaxY;
        y *= def->joyMultYH;
        *dy = y;
    } else {
        *dy = 0;
    }
}

unsigned char CONTROL_JoyButtons(unsigned short joy) {
    unsigned char state, mask;
    state = inp(0x201);
    if (joy)
        state >>= 6;
    else
        state >>= 4;
    state ^= 15;
    if (CONTROL_GamePadPresent && !joy)
        mask = 15;
    else
        mask = 3;
    return state & mask;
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

int CONTROL_StartJoy(unsigned short joy) {
    unsigned short x, y;
    CONTROL_GetJoyAbs(joy, &x, &y);
    if (x == 0 || (int)x > 16374)
        return 0;
    if (y == 0 || (int)y > 16374)
        return 0;
    CONTROL_SetupJoy(joy, 0, x * 2, 0, y * 2);
    return 1;
}

void CONTROL_ShutJoy(unsigned short joy) {
    CONTROL_JoysPresent[joy] = 0;
}

void CONTROL_CheckRange(int which) {
    if (which < 0 || which >= 64)
        Error("CONTROL_CheckRange : Index %d out of valid range for %d control flags.", which, 64);
}

void CONTROL_SetFlag(int which, int active) {
    CONTROL_CheckRange(which);
    if (!CONTROL_Flags[which].toggle) {
        CONTROL_Flags[which].active = (unsigned char)active;
    } else {
        if (active) {
            if (!CONTROL_Flags[which].buttonheldstate) {
                CONTROL_Flags[which].active = !CONTROL_Flags[which].active;
                CONTROL_Flags[which].buttonheldstate = 1;
            }
        } else {
            CONTROL_Flags[which].buttonheldstate = 0;
        }
    }
}

int CONTROL_KeyboardFunctionPressed(int whichfunction) {
    int pressed = 0;
    CONTROL_CheckRange(whichfunction);
    if (CONTROL_Flags[whichfunction].used) {
        pressed = (KB_KeyDown[CONTROL_KeyMapping[whichfunction][0]] != 0);
        pressed |= (KB_KeyDown[CONTROL_KeyMapping[whichfunction][1]] != 0);
    }
    return pressed;
}

void CONTROL_ClearKeyboardFunction(int which) {
    CONTROL_CheckRange(which);
    if (CONTROL_Flags[which].used) {
        KB_KeyDown[CONTROL_KeyMapping[which][0]] = 0;
        KB_KeyDown[CONTROL_KeyMapping[which][1]] = 0;
    }
}

void CONTROL_DefineFlag(int which, int toggle) {
    CONTROL_CheckRange(which);
    CONTROL_Flags[which].toggle = (unsigned char)toggle;
    CONTROL_Flags[which].used = 1;
    CONTROL_Flags[which].active = 0;
    CONTROL_Flags[which].buttonheldstate = 0;
    CONTROL_Flags[which].cleared = 0;
}

int CONTROL_FlagActive(int which) {
    CONTROL_CheckRange(which);
    return CONTROL_Flags[which].used;
}

void CONTROL_MapKey(int which, unsigned char key1, unsigned char key2) {
    CONTROL_CheckRange(which);
    CONTROL_KeyMapping[which][0] = key1;
    CONTROL_KeyMapping[which][1] = key2;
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

void CONTROL_ClearFlags(void) {
    int i;
    /* Only the 'used' bit is cleared. Keep the other packed bits. */
    for (i = 0; i < 64; i++) {
        ((unsigned char *)CONTROL_Flags)[i] &= ~2;
    }
}

void CONTROL_ClearAssignments(void) {
    memset(CONTROL_DeviceButtonMapping, 0x7f, sizeof(CONTROL_DeviceButtonMapping));
    memset(CONTROL_KeyMapping, 0x7f, sizeof(CONTROL_KeyMapping));
}

int CONTROL_ButtonFunctionPressed(int whichfunction) {
    int i;
    int pressed = 0;
    CONTROL_CheckRange(whichfunction);
    if (CONTROL_Flags[whichfunction].used) {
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

void CONTROL_GetDeviceMovement(ControlInfo *info) {
    info->dx = 0;
    info->dy = 0;
    info->dz = 0;
    info->dyaw = 0;
    info->dpitch = 0;
    info->droll = 0;

    if (CONTROL_MouseEnabled)
        CONTROL_GetMouseDelta(&info->dyaw, &info->dz);
    if (CONTROL_JoystickEnabled)
        CONTROL_GetJoyDelta((unsigned char)CONTROL_JoystickPort, &info->dyaw, &info->dz);

    LIMIT_AXIS(info->dx);
    LIMIT_AXIS(info->dy);
    LIMIT_AXIS(info->dz);
    LIMIT_AXIS(info->dyaw);
    LIMIT_AXIS(info->dpitch);
    LIMIT_AXIS(info->droll);
}

void CONTROL_GetUserInput(UserInput *input) {
    ControlInfo info;
    CONTROL_GetButtonInput();
    CONTROL_GetDeviceMovement(&info);
    input->dir = DIR_NONE;
    if (info.dz <= -60)
        input->dir = DIR_NORTH;
    else if (info.dz >= 60)
        input->dir = DIR_SOUTH;
    else if (info.dyaw <= -60)
        input->dir = DIR_WEST;
    else if (info.dyaw >= 60)
        input->dir = DIR_EAST;

    input->button0 = CONTROL_DeviceButtonState[0];
    input->button1 = CONTROL_DeviceButtonState[1];
    if (KB_KeyDown[SC_UP] || KB_KeyDown[SC_KPAD8])
        input->dir = DIR_NORTH;
    else if (KB_KeyDown[SC_DOWN] || KB_KeyDown[SC_KPAD2])
        input->dir = DIR_SOUTH;
    else if (KB_KeyDown[SC_LEFT] || KB_KeyDown[SC_KPAD4])
        input->dir = DIR_WEST;
    else if (KB_KeyDown[SC_RIGHT] || KB_KeyDown[SC_KPAD6])
        input->dir = DIR_EAST;
    if (KB_KeyDown[SC_SPACE] || KB_KeyDown[SC_ENTER])
        input->button0 = 1;
    if (KB_KeyDown[SC_ESCAPE])
        input->button1 = 1;

    if (CONTROL_UserInputCleared[0]) {
        if (input->dir == DIR_NONE)
            CONTROL_UserInputCleared[0] = 0;
        else
            input->dir = DIR_NONE;
    }
    if (CONTROL_UserInputCleared[1]) {
        if (!input->button0)
            CONTROL_UserInputCleared[1] = 0;
        else
            input->button0 = 0;
    }
    if (CONTROL_UserInputCleared[2]) {
        if (!input->button1)
            CONTROL_UserInputCleared[2] = 0;
        else
            input->button1 = 0;
    }
}

void CONTROL_ClearUserInput(UserInput *input) {
    switch (input->dir) {
    case DIR_NORTH:
    case DIR_EAST:
    case DIR_SOUTH:
    case DIR_WEST:
        CONTROL_UserInputCleared[0] = 1;
        break;
    }
    if (input->button0)
        CONTROL_UserInputCleared[1] = 1;
    if (input->button1)
        CONTROL_UserInputCleared[2] = 1;
}

void CONTROL_ClearButton(int which) {
    CONTROL_CheckRange(which);
    /* The original zero bit mask leaves both state words intact.
     * The cleared flag suppresses input through the next release. */
    if (which > 31) {
        CONTROL_ButtonState2 |= (0 << (which - 32));
    } else {
        CONTROL_ButtonState1 |= (0 << which);
    }
    CONTROL_Flags[which].cleared = 1;
}

void CONTROL_GetButtonInput(void) {
    int i;
    int shift;
    int down;
    CONTROL_GetDeviceButtons();
    CONTROL_ButtonHeldState1 = CONTROL_ButtonState1;
    CONTROL_ButtonState1 = 0;
    CONTROL_ButtonHeldState2 = CONTROL_ButtonState2;
    CONTROL_ButtonState2 = 0;
    /* shift is the bit index in the second 32-button word. */
    for (shift = -32, i = 0; i < 64; ++i) {
        down = CONTROL_KeyboardFunctionPressed(i);
        down |= CONTROL_ButtonFunctionPressed(i);
        CONTROL_SetFlag(i, down);
        if (CONTROL_Flags[i].cleared) {
            if (!CONTROL_Flags[i].active)
                CONTROL_Flags[i].cleared = 0;
        } else {
            if (i > 31)
                CONTROL_ButtonState2 |= (unsigned long)CONTROL_Flags[i].active << shift;
            else
                CONTROL_ButtonState1 |= (unsigned long)CONTROL_Flags[i].active << i;
        }
        ++shift;
    }
    CONTROL_ButtonHeldState1 &= CONTROL_ButtonState1;
    CONTROL_ButtonHeldState2 &= CONTROL_ButtonState2;
}

void CONTROL_GetGameInput(ControlInfo *info) {
    memset(info, 0, sizeof(*info));
    CONTROL_GetDeviceMovement(info);
    CONTROL_GetButtonInput();
}

void CONTROL_WaitRelease(void) {
    UserInput info;
    do {
        CONTROL_GetUserInput(&info);
    } while (info.dir != DIR_NONE || info.button0 || info.button1);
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

void CONTROL_Startup(unsigned char device, int (*clock)(void), int ticks) {
    int useMouse;
    int useJoy;
    unsigned short i;
    if (CONTROL_Started == 1)
        return;
    GetTime = clock;
    ticrate = ticks;
    CONTROL_DoubleClickSpeed = (ticrate * 57) / 100;
    if (CONTROL_DoubleClickSpeed < 1)
        CONTROL_DoubleClickSpeed = 1;

    useMouse = 0;
    useJoy = 0;
    switch (device) {
    case 1:
        useMouse = 1;
        break;
    case 2:
        useJoy = 1;
        break;
    }
    CONTROL_MousePresent = 0;
    if (useMouse)
        CONTROL_MousePresent = CONTROL_StartMouse();
    if (!CONTROL_MousePresent) {
        CONTROL_MouseEnabled = 0;
    } else {
        printf("CONTROL_Startup: Mouse Present\n");
        CONTROL_MouseEnabled = 1;
    }

    CONTROL_JoyPresent = 0;
    for (i = 0; (int)i < 2; ++i) {
        CONTROL_JoysPresent[i] = 0;
        if (useJoy) {
            CONTROL_JoyPresent = 1;
            CONTROL_JoysPresent[i] = CONTROL_StartJoy(i);
            if (CONTROL_JoysPresent[i])
                printf("CONTROL_Startup: Joystick %d Present\n", i);
        }
    }
    CONTROL_ButtonState1 = 0;
    CONTROL_ButtonState2 = 0;
    CONTROL_ButtonHeldState1 = 0;
    CONTROL_ButtonHeldState2 = 0;
    memset(CONTROL_UserInputCleared, 0, sizeof(CONTROL_UserInputCleared));
    CONTROL_ClearFlags();
    CONTROL_Started = 1;
}

void CONTROL_Shutdown(void) {
    unsigned short i;
    if (CONTROL_Started) {
        for (i = 0; (int)i < 2; i++) {
            CONTROL_ShutJoy(i);
        }
        CONTROL_Started = 0;
    }
}
