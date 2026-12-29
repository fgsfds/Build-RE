/*
 * Adapted from the Deer-RE reconstruction of the MACT386 controller.
 * The public interface follows the released 3D Realms headers.
 * See src/mact/SOURCE.md for references and build details.
 */
#include "mactcrt.h"
#include "dosregs.h"
extern int int386(int, Registers *, Registers *);
extern char **_argv;
extern long atol(const char *);
extern long labs(long);
extern int inp(unsigned);
#pragma intrinsic(labs,inp)

#include "types.h"
#include "keyboard.h"
#include "mouse.h"
#include "control.h"
#include "util_lib.h"
#include "mactmath.h"

#define MOUSE_BASE 4096
#define JOY_RANGE 2560
#define MAX_AXES 6
#define MAX_BUTTONS 32
#define UNMAPPED 0x7f
#define AXIS_SCALE 65536

typedef struct {
    int32 minX, minY;
    int32 lowX, lowY;
    int32 highX, highY;
    int32 maxX, maxY;
    int32 scaleLeft, scaleUp;
    int32 scaleRight, scaleDown;
} StickCalibration;

typedef struct {
    byte active, used, toggle, latched;
    boolean cleared;
} ActionFlag;

typedef struct {
    kb_scancode primary, secondary;
} KeyPair;

typedef struct {
    byte press, doublePress;
    word reserved;
} ButtonBinding;

typedef struct {
    byte analog, downLeft, upRight, reserved;
} AxisBinding;

typedef struct {
    int32 analog, digital;
} AxisSample;

/* The external driver's shared DOS packet. The request word follows
 * the analog assignments, before the two directions for each axis. */
typedef struct {
    word signature, interruptNumber;
    int32 value[MAX_AXES];
    uint32 buttons;
    byte button[MAX_BUTTONS][2];
    byte analog[MAX_AXES];
    word request;
    byte digital[MAX_AXES][2];
} ControllerPacket;

extern void ServiceEvents(void);
extern byte Joy_mask;
extern int32 Joy_x1, Joy_x2, Joy_y1, Joy_y2;
extern void JoyStick_Vals(void);
#pragma aux JoyStick_Vals modify exact [eax ebx ecx edx esi edi]

/* Keep mouse.h ahead of control.h and split prototypes around the
 * globals. Watcom 10.5 uses their first declarations to order the
 * button masks and the four adjacent axis arrays in _BSS. */
boolean CONTROL_StartJoy(int32 port);
void CONTROL_ShutJoy(int32 port);
void CONTROL_ExternalStartup(void);
void CONTROL_ExternalSetup(void);
void CONTROL_PollExternalControl(void);
int32 CONTROL_GetTime(void);
void CONTROL_CheckRange(int32 action);
void CONTROL_SetFlag(int32 action, boolean down);
boolean CONTROL_KeyboardFunctionPressed(int32 action);
void CONTROL_ClearKeyboardFunction(int32 action);
void CONTROL_PrintKeyMap(void);

boolean CONTROL_RudderEnabled = false;
boolean CONTROL_MouseEnabled = false;
boolean CONTROL_ExternalEnabled = false;
boolean CONTROL_JoystickEnabled = false;
byte CONTROL_JoystickPort = 0;

static int32 CONTROL_UserInputDelay = -1;
static int32 CONTROL_MouseSensitivity = 32768;
static int32 CONTROL_JoyXAxis = 0;
static int32 CONTROL_JoyYAxis = 0;
static int32 CONTROL_JoyXAxis2 = 0;
static int32 CONTROL_JoyYAxis2 = 0;
static boolean CONTROL_HatEnabled = false;
static boolean CONTROL_ThrottleEnabled = false;
static boolean CONTROL_FlightStickMode = false;
static int32 CONTROL_NumButtons = MAX_BUTTONS;
static int32 CONTROL_NumAxes = MAX_AXES;

static int32 (*GetTime)(void);
static boolean CONTROL_Started;
static int32 ticrate;
static int32 CONTROL_DoubleClickSpeed;

/* Declaration order fixes the original layout in _BSS. */
static ButtonBinding CONTROL_DeviceButtonMapping[MAX_BUTTONS];
static boolean CONTROL_DeviceButtonState[MAX_BUTTONS];
static int32 CONTROL_ButtonClickedTime[MAX_BUTTONS];
static ActionFlag CONTROL_Flags[MAXGAMEBUTTONS];
static StickCalibration JoyDefs[MaxJoys];
static boolean CONTROL_ButtonClickedState[MAX_BUTTONS];
static boolean CONTROL_ButtonClicked[MAX_BUTTONS];
static byte CONTROL_ButtonClickedCount[MAX_BUTTONS];
static KeyPair CONTROL_KeyMapping[MAXGAMEBUTTONS];
static AxisSample CONTROL_LastAxes[MAX_AXES];
static int32 CONTROL_AxesScale[MAX_AXES];
static AxisSample CONTROL_Axes[MAX_AXES];
static AxisBinding CONTROL_AxesMap[MAX_AXES];
static boolean CONTROL_UserInputCleared[3];
static ControllerPacket *CONTROL_External;
boolean CONTROL_JoysPresent[MaxJoys];

uint32 CONTROL_ButtonHeldState1, CONTROL_ButtonHeldState2;
boolean CONTROL_MousePresent;
uint32 CONTROL_ButtonState1, CONTROL_ButtonState2;

typedef char check_packet_size[sizeof(ControllerPacket) == 116 ? 1 : -1];
typedef char check_flag_size[sizeof(ActionFlag) == 8 ? 1 : -1];
typedef char check_calibration_size[sizeof(StickCalibration) == 48 ? 1 : -1];

void CONTROL_GetMouseDelta(int32 *dx, int32 *dy);
byte CONTROL_GetMouseButtons(void);
boolean CONTROL_StartMouse(void);
void CONTROL_GetJoyAbs(int32 port);
void CONTROL_FilterJoyDelta(int32 port, int32 *dx, int32 *dy);
void CONTROL_GetJoyDelta(int32 port, int32 *x, int32 *y, int32 *rudder, int32 *throttle);
byte CONTROL_JoyButtons(int32 port);
void CONTROL_SetJoyScale(int32 port);
void CONTROL_SetupJoy(int32 port, int32 xmin, int32 xmax, int32 ymin, int32 ymax, int32 xcenter,
                      int32 ycenter);

void CONTROL_GetMouseDelta(int32 *dx, int32 *dy)
{
    MOUSE_GetDelta(dx, dy);
    /* Reduce the minor component first. Sensitivity affects only X. */
    if (labs(*dx) > labs(*dy))
        *dy /= 3;
    else
        *dx /= 3;
    *dx *= 32;
    *dy *= 96;
    *dx = FixedMulShift(*dx, CONTROL_MouseSensitivity, 15);
}

int32 CONTROL_GetMouseSensitivity(void)
{
    return (int32)((uint32)CONTROL_MouseSensitivity - MOUSE_BASE);
}

void CONTROL_SetMouseSensitivity(int32 adjustment)
{
    CONTROL_MouseSensitivity = (int32)((uint32)adjustment + MOUSE_BASE);
}

byte CONTROL_GetMouseButtons(void)
{
    return MOUSE_GetButtons();
}

boolean CONTROL_StartMouse(void)
{
    CONTROL_NumButtons = 3;
    return MOUSE_Init();
}

void CONTROL_GetJoyAbs(int32 port)
{
    if (port) {
        Joy_mask = 12;
        JoyStick_Vals();
        CONTROL_JoyXAxis = Joy_x2;
        CONTROL_JoyYAxis = Joy_y2;
    } else {
        Joy_mask = 3 | (CONTROL_RudderEnabled << 2);
        Joy_mask |= (CONTROL_ThrottleEnabled | CONTROL_HatEnabled) << 3;
        JoyStick_Vals();
        CONTROL_JoyXAxis = Joy_x1;
        CONTROL_JoyYAxis = Joy_y1;
        CONTROL_JoyXAxis2 = Joy_x2;
        CONTROL_JoyYAxis2 = Joy_y2;
    }
}

void CONTROL_FilterJoyDelta(int32 port, int32 *dx, int32 *dy)
{
    StickCalibration *stick;
    int32 x, y;
    stick = &JoyDefs[port];
    x = *dx;
    y = *dy;

    /* Negative travel stores the scaled magnitude before its sign is applied. */
    if (x < stick->lowX) {
        if (x < stick->minX)
            x = stick->minX;
        x -= stick->lowX;
        x = -x;
        x *= stick->scaleLeft;
        *dx = x;
        *dx = -*dx;
    } else if (x > stick->highX) {
        if (x > stick->maxX)
            x = stick->maxX;
        x -= stick->highX;
        x *= stick->scaleRight;
        *dx = x;
    } else
        *dx = 0;

    if (y < stick->lowY) {
        if (y < stick->minY)
            y = stick->minY;
        y -= stick->lowY;
        y = -y;
        y *= stick->scaleUp;
        *dy = y;
        *dy = -*dy;
    } else if (y > stick->highY) {
        if (y > stick->maxY)
            y = stick->maxY;
        y -= stick->highY;
        y *= stick->scaleDown;
        *dy = y;
    } else
        *dy = 0;
}

void CONTROL_GetJoyDelta(int32 port, int32 *x, int32 *y, int32 *rudder, int32 *throttle)
{
    CONTROL_GetJoyAbs(port);
    *x = CONTROL_JoyXAxis;
    *y = CONTROL_JoyYAxis;
    CONTROL_FilterJoyDelta(port, x, y);
    if (port == 0 && (CONTROL_RudderEnabled || CONTROL_ThrottleEnabled)) {
        *rudder = CONTROL_JoyXAxis2;
        *throttle = CONTROL_JoyYAxis2;
        CONTROL_FilterJoyDelta(1, rudder, throttle);
    }
}

byte CONTROL_JoyButtons(int32 port)
{
    byte state, mask;
    state = inp(0x201);
    if (port)
        state >>= 6;
    else
        state >>= 4;
    if (port == 0)
        mask = 15;
    else
        mask = 3;
    state &= mask;
    state ^= mask;
    /* A FlightStick encodes the hat in button combinations. A second
     * controller type reports it on the secondary Y axis. */
    if (CONTROL_FlightStickMode) {
        switch (state) {
            case 3:
                state = 128;
                break;
            case 7:
                state = 64;
                break;
            case 11:
                state = 32;
                break;
            case 15:
                state = 16;
                break;
        }
    } else if (CONTROL_HatEnabled) {
        switch (CONTROL_JoyYAxis2 / 100) {
            case 0:
                state |= 16;
                break;
            case 1:
                state |= 32;
                break;
            case 2:
                state |= 64;
                break;
            case 3:
                state |= 128;
                break;
        }
    }
    return state;
}

void CONTROL_SetJoyScale(int32 port)
{
    StickCalibration *stick;
    int32 span, range = JOY_RANGE;
    stick = &JoyDefs[port];
    span = stick->lowX - stick->minX;
    if (!span)
        span = 1;
    stick->scaleLeft = range / span;
    span = stick->maxX - stick->highX;
    if (!span)
        span = 1;
    stick->scaleRight = range / span;
    span = stick->lowY - stick->minY;
    if (!span)
        span = 1;
    stick->scaleUp = range / span;
    span = stick->maxY - stick->highY;
    if (!span)
        span = 1;
    stick->scaleDown = range / span;
}

void CONTROL_SetupJoy(int32 port, int32 xmin, int32 xmax, int32 ymin, int32 ymax, int32 xcenter,
                      int32 ycenter)
{
    StickCalibration *stick = &JoyDefs[port];
    int32 radius;
    stick->minX = xmin;
    stick->maxX = xmax;
    radius = (xmax - xmin) / 12;
    if (radius < 1)
        radius = 1;
    stick->lowX = xcenter - radius;
    stick->highX = xcenter + radius;

    stick->minY = ymin;
    stick->maxY = ymax;
    radius = (ymax - ymin) / 12;
    if (radius < 1)
        radius = 1;
    stick->lowY = ycenter - radius;
    stick->highY = ycenter + radius;
    CONTROL_SetJoyScale(port);
}

void CONTROL_CenterJoystick(void (*center)(void), void (*top_left)(void),
                            void (*bottom_right)(void), void (*throttle)(void),
                            void (*rudder)(void))
{
    int32 xmin, ymin, cy, xmax, cx, ymax, ty, rx;
    UserInput input;
    center();
    memset(&input, 0, sizeof(input));
    while (!input.button0 && !input.button1)
        CONTROL_GetUserInput(&input);
    CONTROL_GetJoyAbs(CONTROL_JoystickPort);
    cx = CONTROL_JoyXAxis;
    cy = CONTROL_JoyYAxis;
    CONTROL_ClearUserInput(&input);
    top_left();
    memset(&input, 0, sizeof(input));
    while (!input.button0 && !input.button1)
        CONTROL_GetUserInput(&input);
    CONTROL_GetJoyAbs(CONTROL_JoystickPort);
    ymin = CONTROL_JoyYAxis;
    xmin = CONTROL_JoyXAxis;
    CONTROL_ClearUserInput(&input);
    bottom_right();
    memset(&input, 0, sizeof(input));
    while (!input.button0 && !input.button1)
        CONTROL_GetUserInput(&input);
    CONTROL_GetJoyAbs(CONTROL_JoystickPort);
    ymax = CONTROL_JoyYAxis;
    xmax = CONTROL_JoyXAxis;
    CONTROL_ClearUserInput(&input);
    if (labs(xmin - xmax) < cx / 4) {
        xmax = cx * 2;
        xmin = 0;
    }
    if (labs(ymin - ymax) < cy / 4) {
        ymin = 0;
        ymax = cy * 2;
    }
    if (CONTROL_ThrottleEnabled) {
        throttle();
        memset(&input, 0, sizeof(input));
        while (!input.button0 && !input.button1)
            CONTROL_GetUserInput(&input);
        CONTROL_GetJoyAbs(CONTROL_JoystickPort);
        ty = CONTROL_JoyYAxis2;
        CONTROL_ClearUserInput(&input);
    }
    if (CONTROL_RudderEnabled) {
        rudder();
        memset(&input, 0, sizeof(input));
        while (!input.button0 && !input.button1)
            CONTROL_GetUserInput(&input);
        CONTROL_GetJoyAbs(CONTROL_JoystickPort);
        rx = CONTROL_JoyXAxis2;
        CONTROL_ClearUserInput(&input);
    }
    CONTROL_SetupJoy(CONTROL_JoystickPort, xmin, xmax, ymin, ymax, cx, cy);
    /* MACT only samples each secondary axis when that device is enabled.
     * Preserve the original handling of the unsampled coordinate. */
    cx = rx;
    cy = ty;
    xmax = cx * 2;
    xmin = 0;
    ymin = 0;
    ymax = cy * 2;
    if (CONTROL_RudderEnabled || CONTROL_FlightStickMode)
        CONTROL_SetupJoy(1, xmin, xmax, ymin, ymax, cx, cy);
}

boolean CONTROL_StartJoy(int32 port)
{
    int32 x, y;
    CONTROL_GetJoyAbs(port);
    x = CONTROL_JoyXAxis;
    y = CONTROL_JoyYAxis;
    if (x == 0 || x > 4990)
        return false;
    if (y == 0 || y > 4990)
        return false;
    CONTROL_SetupJoy(port, 0, 2 * x, 0, 2 * y, x, y);
    CONTROL_NumButtons = 8;
    return true;
}

void CONTROL_ShutJoy(int32 port)
{
    CONTROL_JoysPresent[port] = false;
}

void CONTROL_ExternalStartup(void)
{
    int32 option;
    if (CONTROL_ExternalEnabled)
        return;
    option = CheckParm("control");
    if (!option) {
        printf("CONTROL_Startup: %s parameter is not present on the command line\n", "control");
        return;
    }
    CONTROL_External = (ControllerPacket *)atol(_argv[++option]);
    if (CONTROL_External->signature != 0xdead) {
        printf("CONTROL_Startup: External API is incompatible with this version. id=%ld\n",
               CONTROL_External->signature);
        return;
    }
    printf("CONTROL_Startup: External controller found on vector %x\n",
           CONTROL_External->interruptNumber);
    CONTROL_ExternalEnabled = true;
}

void CONTROL_ExternalSetup(void)
{
    int32 index, action;
    CONTROL_NumButtons = MAX_BUTTONS;
    for (index = 0; index < CONTROL_NumButtons; ++index) {
        action = CONTROL_External->button[index][0];
        if (action != UNMAPPED)
            CONTROL_MapButton(action, index, false);
        action = CONTROL_External->button[index][1];
        if (action != UNMAPPED)
            CONTROL_MapButton(action, index, true);
    }
    for (index = 0; index < CONTROL_NumAxes; ++index) {
        action = CONTROL_External->analog[index];
        if (action != UNMAPPED)
            CONTROL_MapAnalogAxis(index, action);
        action = CONTROL_External->digital[index][0];
        if (action != UNMAPPED)
            CONTROL_MapDigitalAxis(index, action, 0);
        action = CONTROL_External->digital[index][1];
        if (action != UNMAPPED)
            CONTROL_MapDigitalAxis(index, action, 1);
    }
}

void CONTROL_PollExternalControl(void)
{
    Registers input, result;
    int32 axis;
    if (CONTROL_ExternalEnabled) {
        CONTROL_External->request = 1;
        int386(CONTROL_External->interruptNumber, &input, &result);
        for (axis = 0; axis < CONTROL_NumAxes; ++axis)
            CONTROL_Axes[axis].analog = CONTROL_External->value[axis];
    }
}

/* The DOS clock wraps modulo 2^32. Comparisons use signed ticks. */
int32 CONTROL_GetTime(void)
{
    static uint32 ticks = 0;
    ticks += 5;
    return (int32)ticks;
}

void CONTROL_CheckRange(int32 action)
{
    if (action < 0 || action >= MAXGAMEBUTTONS)
        Error("CONTROL_CheckRange : Index %d out of valid range for %d control flags.", action,
              MAXGAMEBUTTONS);
}

void CONTROL_SetFlag(int32 action, boolean down)
{
    CONTROL_CheckRange(action);
    if (!CONTROL_Flags[action].toggle)
        CONTROL_Flags[action].active = down;
    else if (down) {
        if (!CONTROL_Flags[action].latched) {
            CONTROL_Flags[action].active = !CONTROL_Flags[action].active;
            CONTROL_Flags[action].latched = true;
        }
    } else
        CONTROL_Flags[action].latched = false;
}

boolean CONTROL_KeyboardFunctionPressed(int32 action)
{
    boolean down = false;
    CONTROL_CheckRange(action);
    if (CONTROL_Flags[action].used) {
        down = KB_KeyPressed(CONTROL_KeyMapping[action].primary);
        down |= KB_KeyPressed(CONTROL_KeyMapping[action].secondary);
    }
    return down;
}

void CONTROL_ClearKeyboardFunction(int32 action)
{
    CONTROL_CheckRange(action);
    if (CONTROL_Flags[action].used) {
        KB_ClearKeyDown(CONTROL_KeyMapping[action].primary);
        KB_ClearKeyDown(CONTROL_KeyMapping[action].secondary);
    }
}

void CONTROL_DefineFlag(int32 action, boolean toggle)
{
    CONTROL_CheckRange(action);
    CONTROL_Flags[action].toggle = toggle;
    CONTROL_Flags[action].used = true;
    CONTROL_Flags[action].active = false;
    CONTROL_Flags[action].latched = false;
    CONTROL_Flags[action].cleared = false;
    if (!CONTROL_FlagActive(action))
        Error("CONTROL_DefineFlag: assertion failed flag = %ld\n", action);
}

boolean CONTROL_FlagActive(int32 action)
{
    CONTROL_CheckRange(action);
    return CONTROL_Flags[action].used;
}

void CONTROL_MapKey(int32 action, kb_scancode first, kb_scancode second)
{
    CONTROL_CheckRange(action);
    CONTROL_KeyMapping[action].primary = first;
    CONTROL_KeyMapping[action].secondary = second;
}

void CONTROL_PrintKeyMap(void)
{
    int32 i;
    for (i = 0; i < MAXGAMEBUTTONS; ++i)
        printf("function %2ld key1=%3x key2=%3x\n", i, CONTROL_KeyMapping[i].primary,
               CONTROL_KeyMapping[i].secondary);
}

void CONTROL_PrintControlFlag(int32 action)
{
    printf("function %2ld active=%ld used=%ld toggle=%ld buttonheld=%ld cleared=%ld\n", action,
           CONTROL_Flags[action].active, CONTROL_Flags[action].used,
           CONTROL_Flags[action].toggle, CONTROL_Flags[action].latched,
           CONTROL_Flags[action].cleared);
}

void CONTROL_PrintAxes(void)
{
    int32 axis;
    printf("numaxes=%ld\n", CONTROL_NumAxes);
    for (axis = 0; axis < MAX_AXES; ++axis)
        printf("axis=%ld analog=%ld digital1=%ld digital2=%ld\n", axis,
               CONTROL_AxesMap[axis].analog, CONTROL_AxesMap[axis].downLeft,
               CONTROL_AxesMap[axis].upRight);
}

void CONTROL_MapButton(int32 action, int32 button, boolean twice)
{
    CONTROL_CheckRange(action);
    if (button < 0 || button >= CONTROL_NumButtons)
        Error("CONTROL_MapButton : button %d out of valid range for %d buttons.", button,
              CONTROL_NumButtons);
    if (twice)
        CONTROL_DeviceButtonMapping[button].doublePress = action;
    else
        CONTROL_DeviceButtonMapping[button].press = action;
}

void CONTROL_MapAnalogAxis(int32 axis, int32 analog)
{
    if (axis < 0 || axis >= MAX_AXES)
        Error("CONTROL_MapAnalogAxis : axis %d out of valid range for %d axes.", axis,
              MAX_AXES);
    /* The original second upper bound also tests the axis. */
    if (analog < 0 || axis >= analog_maxtype)
        Error("CONTROL_MapAnalogAxis : analog function %d out of valid range for %d analog "
              "functions.",
              analog, analog_maxtype);
    CONTROL_AxesMap[axis].analog = analog;
}

void CONTROL_SetAnalogAxisScale(int32 axis, int32 scale)
{
    if (axis < 0 || axis >= MAX_AXES)
        Error("CONTROL_SetAnalogAxisScale : axis %d out of valid range for %d axes.", axis,
              MAX_AXES);
    CONTROL_AxesScale[axis] = scale;
}

void CONTROL_MapDigitalAxis(int32 axis, int32 action, int32 side)
{
    CONTROL_CheckRange(action);
    if (axis < 0 || axis >= MAX_AXES)
        Error("CONTROL_MapDigitalAxis : axis %d out of valid range for %d axes.", axis,
              MAX_AXES);
    switch (side) {
        case axis_up:
        case axis_right:
            CONTROL_AxesMap[axis].upRight = action;
            break;
        case axis_down:
        case axis_left:
            CONTROL_AxesMap[axis].downLeft = action;
            break;
    }
}

void CONTROL_ClearFlags(void)
{
    int32 i;
    for (i = 0; i < MAXGAMEBUTTONS; ++i)
        CONTROL_Flags[i].used = false;
}

void CONTROL_ClearAssignments(void)
{
    int32 axis;
    memset(CONTROL_DeviceButtonMapping, UNMAPPED, sizeof(CONTROL_DeviceButtonMapping));
    memset(CONTROL_KeyMapping, UNMAPPED, sizeof(CONTROL_KeyMapping));
    memset(CONTROL_Axes, 0, sizeof(CONTROL_Axes));
    for (axis = 0; axis < MAX_AXES; ++axis)
        CONTROL_AxesScale[axis] = AXIS_SCALE;
    memset(CONTROL_LastAxes, 0, sizeof(CONTROL_LastAxes));
    memset(CONTROL_AxesMap, UNMAPPED, sizeof(CONTROL_AxesMap));
}

/* Watcom holds the released state in ECX. This constraint emits no code. */
int32 in_ecx(int32);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];

void CONTROL_GetDeviceButtons(void)
{
    int i, down;
    unsigned bits;
    int now = GetTime();
    bits = 0;
    if (CONTROL_MouseEnabled)
        bits = CONTROL_GetMouseButtons();
    if (CONTROL_JoystickEnabled)
        bits = CONTROL_JoyButtons(CONTROL_JoystickPort);
    if (CONTROL_ExternalEnabled)
        bits = CONTROL_External->buttons;
    for (i = 0; i < CONTROL_NumButtons; ++i) {
        down = 1 & (bits >> i);
        CONTROL_DeviceButtonState[i] = down;
        CONTROL_ButtonClickedState[i] = false;
        if (down) {
            if (CONTROL_ButtonClicked[i] == 0) {
                CONTROL_ButtonClicked[i] = true;
                if (CONTROL_ButtonClickedCount[i] == 0 || now >= CONTROL_ButtonClickedTime[i]) {
                    CONTROL_ButtonClickedTime[i] = (int32)((uint32)now + CONTROL_DoubleClickSpeed);
                    CONTROL_ButtonClickedCount[i] = 1;
                } else {
                    CONTROL_ButtonClickedState[i] = true;
                    CONTROL_ButtonClickedTime[i] = 0;
                    CONTROL_ButtonClickedCount[i] = 2;
                }
            } else if (CONTROL_ButtonClickedCount[i] == 2) {
                CONTROL_ButtonClickedState[i] = true;
            }
        } else {
            if (CONTROL_ButtonClickedCount[i] == 2)
                CONTROL_ButtonClickedCount[i] = 0;
            CONTROL_ButtonClicked[i] = in_ecx(false);
        }
    }
}

/* Keep an axis pressed through small changes near the dead zone. */
void CONTROL_DigitizeAxis(int32 axis)
{
    AxisSample *sample = &CONTROL_Axes[axis];
    AxisSample *last = &CONTROL_LastAxes[axis];
    if (sample->analog > 0) {
        if (sample->analog > 512)
            sample->digital = 1;
        else if (sample->analog > 128 && last->digital == 1)
            sample->digital = 1;
    } else {
        if (sample->analog < -512)
            sample->digital = -1;
        else if (sample->analog < -128 && last->digital == -1)
            sample->digital = -1;
    }
}

void CONTROL_ScaleAxis(int32 axis)
{
    AxisSample *sample = &CONTROL_Axes[axis];
    sample->analog = FixedMulShift(CONTROL_AxesScale[axis], sample->analog, 16);
}

void CONTROL_ApplyAxis(int32 axis, ControlInfo *motion)
{
    switch (CONTROL_AxesMap[axis].analog) {
        case analog_turning:
            motion->dyaw += CONTROL_Axes[axis].analog;
            break;
        case analog_strafing:
            motion->dx += CONTROL_Axes[axis].analog;
            break;
        case analog_lookingupanddown:
            motion->dpitch += CONTROL_Axes[axis].analog;
            break;
        case analog_elevation:
            motion->dy += CONTROL_Axes[axis].analog;
            break;
        case analog_rolling:
            motion->droll += CONTROL_Axes[axis].analog;
            break;
        case analog_moving:
            motion->dz += CONTROL_Axes[axis].analog;
            break;
    }
}

void CONTROL_PollDevices(ControlInfo *motion)
{
    int32 axis;
    memcpy(CONTROL_LastAxes, CONTROL_Axes, sizeof(CONTROL_Axes));
    memset(CONTROL_Axes, 0, sizeof(CONTROL_Axes));
    memset(motion, 0, sizeof(*motion));

    if (CONTROL_MouseEnabled)
        CONTROL_GetMouseDelta(&CONTROL_Axes[0].analog, &CONTROL_Axes[1].analog);
    else if (CONTROL_JoystickEnabled) {
        CONTROL_GetJoyDelta(CONTROL_JoystickPort, &CONTROL_Axes[0].analog,
                            &CONTROL_Axes[1].analog, &CONTROL_Axes[2].analog,
                            &CONTROL_Axes[3].analog);
        CONTROL_Axes[0].analog /= 2;
        CONTROL_Axes[2].analog /= 2;
    } else if (CONTROL_ExternalEnabled)
        CONTROL_PollExternalControl();

    for (axis = 0; axis < CONTROL_NumAxes; ++axis) {
        CONTROL_DigitizeAxis(axis);
        CONTROL_ScaleAxis(axis);
        if (CONTROL_Axes[axis].analog > 32767)
            CONTROL_Axes[axis].analog = 32767;
        if (CONTROL_Axes[axis].analog < -32767)
            CONTROL_Axes[axis].analog = -32767;
        CONTROL_ApplyAxis(axis, motion);
    }
    CONTROL_GetDeviceButtons();
}

void CONTROL_AxisFunctionState(boolean *pressed)
{
    int32 axis, action;
    for (axis = 0; axis < CONTROL_NumAxes; ++axis) {
        if (CONTROL_Axes[axis].digital != 0) {
            if (CONTROL_Axes[axis].digital > 0) {
                action = CONTROL_AxesMap[axis].downLeft;
                if (action != UNMAPPED)
                    pressed[action] = true;
            } else {
                action = CONTROL_AxesMap[axis].upRight;
                if (action != UNMAPPED)
                    pressed[action] = true;
            }
        }
    }
}

void CONTROL_ButtonFunctionState(boolean *pressed)
{
    int32 button, action;
    for (button = 0; button < CONTROL_NumButtons; ++button) {
        action = CONTROL_DeviceButtonMapping[button].doublePress;
        if (action != UNMAPPED)
            pressed[action] |= CONTROL_ButtonClickedState[button];
        action = CONTROL_DeviceButtonMapping[button].press;
        if (action != UNMAPPED)
            pressed[action] |= CONTROL_DeviceButtonState[button];
    }
}

#define MENU_DELAY (ticrate * 200 / 1000)

void CONTROL_GetUserInput(UserInput *input)
{
    ControlInfo ignored;
    CONTROL_PollDevices(&ignored);
    input->dir = dir_None;
    if ((int32)((uint32)GetTime() + MENU_DELAY) < CONTROL_UserInputDelay)
        CONTROL_UserInputDelay = -1;
    if (GetTime() >= CONTROL_UserInputDelay) {
        if (CONTROL_Axes[1].digital == -1)
            input->dir = dir_North;
        else if (CONTROL_Axes[1].digital == 1)
            input->dir = dir_South;
        else if (CONTROL_Axes[0].digital == -1)
            input->dir = dir_West;
        else if (CONTROL_Axes[0].digital == 1)
            input->dir = dir_East;
    }
    input->button0 = CONTROL_DeviceButtonState[0];
    input->button1 = CONTROL_DeviceButtonState[1];

    if (KB_KeyPressed(sc_UpArrow) || KB_KeyPressed(sc_kpad_8))
        input->dir = dir_North;
    else if (KB_KeyPressed(sc_DownArrow) || KB_KeyPressed(sc_kpad_2))
        input->dir = dir_South;
    else if (KB_KeyPressed(sc_LeftArrow) || KB_KeyPressed(sc_kpad_4))
        input->dir = dir_West;
    else if (KB_KeyPressed(sc_RightArrow) || KB_KeyPressed(sc_kpad_6))
        input->dir = dir_East;

    if (KB_KeyPressed(sc_Space) || KB_KeyPressed(sc_Enter) || KB_KeyPressed(sc_kpad_Enter))
        input->button0 = true;
    if (KB_KeyPressed(sc_Escape))
        input->button1 = true;

    if (CONTROL_UserInputCleared[1]) {
        if (!input->button0)
            CONTROL_UserInputCleared[1] = false;
        else
            input->button0 = false;
    }
    if (CONTROL_UserInputCleared[2]) {
        if (!input->button1)
            CONTROL_UserInputCleared[2] = false;
        else
            input->button1 = false;
    }
}

void CONTROL_ClearUserInput(UserInput *input)
{
    switch (input->dir) {
        case dir_North:
            CONTROL_UserInputCleared[0] = true;
            CONTROL_UserInputDelay = (int32)((uint32)GetTime() + MENU_DELAY);
            KB_ClearKeyDown(sc_UpArrow);
            KB_ClearKeyDown(sc_kpad_8);
            break;
        case dir_South:
            CONTROL_UserInputCleared[0] = true;
            CONTROL_UserInputDelay = (int32)((uint32)GetTime() + MENU_DELAY);
            KB_ClearKeyDown(sc_DownArrow);
            KB_ClearKeyDown(sc_kpad_2);
            break;
        /* The original switch clears the opposite horizontal direction. */
        case dir_East:
            CONTROL_UserInputCleared[0] = true;
            CONTROL_UserInputDelay = (int32)((uint32)GetTime() + MENU_DELAY);
            KB_ClearKeyDown(sc_LeftArrow);
            KB_ClearKeyDown(sc_kpad_4);
            break;
        case dir_West:
            CONTROL_UserInputCleared[0] = true;
            CONTROL_UserInputDelay = (int32)((uint32)GetTime() + MENU_DELAY);
            KB_ClearKeyDown(sc_RightArrow);
            KB_ClearKeyDown(sc_kpad_6);
            break;
    }
    if (input->button0)
        CONTROL_UserInputCleared[1] = true;
    if (input->button1)
        CONTROL_UserInputCleared[2] = true;
}

void CONTROL_ClearButton(int32 action)
{
    CONTROL_CheckRange(action);
    if (action > 31)
        CONTROL_ButtonState2 &= ~(1UL << (action - 32));
    else
        CONTROL_ButtonState1 &= ~(1UL << action);
    CONTROL_Flags[action].cleared = true;
}

void CONTROL_GetInput(ControlInfo *motion)
{
    boolean pressed[MAXGAMEBUTTONS];
    int32 action;
    ServiceEvents();
    CONTROL_PollDevices(motion);
    memset(pressed, 0, sizeof(pressed));
    CONTROL_ButtonFunctionState(pressed);
    CONTROL_AxisFunctionState(pressed);
    CONTROL_ButtonHeldState1 = CONTROL_ButtonState1;
    CONTROL_ButtonHeldState2 = CONTROL_ButtonState2;
    CONTROL_ButtonState1 = 0;
    CONTROL_ButtonState2 = 0;
    for (action = 0; action < MAXGAMEBUTTONS; ++action) {
        CONTROL_SetFlag(action, pressed[action] | CONTROL_KeyboardFunctionPressed(action));
        if (CONTROL_Flags[action].cleared) {
            if (!CONTROL_Flags[action].active)
                CONTROL_Flags[action].cleared = false;
        } else if (action > 31)
            CONTROL_ButtonState2 |= (uint32)CONTROL_Flags[action].active << (action - 32);
        else
            CONTROL_ButtonState1 |= (uint32)CONTROL_Flags[action].active << action;
    }
}

void CONTROL_WaitRelease(void)
{
    UserInput input;
    do {
        CONTROL_GetUserInput(&input);
    } while (input.dir != dir_None || input.button0 || input.button1);
}

void CONTROL_Ack(void)
{
    UserInput previous, current;
    boolean first, second;
    CONTROL_GetUserInput(&previous);
    do {
        CONTROL_GetUserInput(&current);
        if (!current.button0)
            previous.button0 = false;
        if (!current.button1)
            previous.button1 = false;
        first = !previous.button0 && current.button0;
        second = !previous.button1 && current.button1;
    } while (!first && !second);
}

void CONTROL_Startup(controltype mode, int32 (*readTime)(void), int32 rate)
{
    boolean mouse, joystick, external;
    int32 port;

    if (CONTROL_Started == true)
        return;
    if (readTime)
        GetTime = readTime;
    else
        GetTime = CONTROL_GetTime;
    ticrate = rate;
    CONTROL_DoubleClickSpeed = rate * 57 / 100;
    if (CONTROL_DoubleClickSpeed < 1)
        CONTROL_DoubleClickSpeed = 1;

    mouse = false;
    joystick = false;
    external = false;
    if (CONTROL_JoystickPort && mode >= controltype_keyboardandgamepad &&
        mode <= controltype_keyboardandthrustmaster)
        mode = controltype_keyboardandjoystick;
    switch (mode) {
        case controltype_keyboardandmouse:
            mouse = true;
            CONTROL_NumAxes = 2;
            break;
        case controltype_keyboardandgamepad:
            joystick = true;
            CONTROL_FlightStickMode = false;
            CONTROL_HatEnabled = false;
            CONTROL_ThrottleEnabled = false;
            CONTROL_NumAxes = 2;
            break;
        case controltype_keyboardandjoystick:
            joystick = true;
            CONTROL_FlightStickMode = false;
            CONTROL_HatEnabled = false;
            CONTROL_ThrottleEnabled = false;
            CONTROL_NumAxes = 4;
            break;
        case controltype_keyboardandexternal:
            external = true;
            CONTROL_NumAxes = MAX_AXES;
            break;
        case controltype_keyboardandflightstick:
            joystick = true;
            CONTROL_FlightStickMode = true;
            CONTROL_HatEnabled = false;
            CONTROL_ThrottleEnabled = true;
            CONTROL_NumAxes = 4;
            break;
        case controltype_keyboardandthrustmaster:
            joystick = true;
            CONTROL_FlightStickMode = false;
            CONTROL_HatEnabled = true;
            CONTROL_ThrottleEnabled = false;
            CONTROL_NumAxes = 4;
            break;
    }

    CONTROL_MousePresent = false;
    if (mouse)
        CONTROL_MousePresent = CONTROL_StartMouse();
    if (!CONTROL_MousePresent)
        CONTROL_MouseEnabled = false;
    else {
        printf("CONTROL_Startup: Mouse Present\n");
        CONTROL_MouseEnabled = true;
    }
    for (port = 0; port < MaxJoys; ++port) {
        CONTROL_JoysPresent[port] = false;
        if (joystick) {
            CONTROL_JoysPresent[port] = CONTROL_StartJoy(port);
            if (CONTROL_JoysPresent[port])
                CONTROL_JoystickEnabled = true;
        }
    }
    if (CONTROL_JoystickEnabled) {
        switch (mode) {
            case controltype_keyboardandgamepad:
                printf("CONTROL_Startup: GamePad Present\n");
                break;
            case controltype_keyboardandjoystick:
                printf("CONTROL_Startup: Joystick Present\n");
                break;
            case controltype_keyboardandflightstick:
                printf("CONTROL_Startup: FlightStick Present\n");
                break;
            case controltype_keyboardandthrustmaster:
                printf("CONTROL_Startup: ThrustMaster Present\n");
                break;
        }
    }
    if (external)
        CONTROL_ExternalStartup();

    CONTROL_ButtonState1 = 0;
    CONTROL_ButtonState2 = 0;
    CONTROL_ButtonHeldState1 = 0;
    CONTROL_ButtonHeldState2 = 0;
    memset(CONTROL_UserInputCleared, 0, sizeof(CONTROL_UserInputCleared));
    CONTROL_ClearFlags();
    if (CONTROL_ExternalEnabled)
        CONTROL_ExternalSetup();
    CONTROL_Started = true;
}

void CONTROL_Shutdown(void)
{
    int32 port;
    if (!CONTROL_Started)
        return;
    for (port = 0; port < MaxJoys; ++port)
        CONTROL_ShutJoy(port);
    MOUSE_Shutdown();
    CONTROL_Started = false;
}
