/* A keyboard queue and two synthetic sticks. No interrupt vector is installed. */
#include "control.h"
#include "keyboard.h"

extern int puts(const char *);
extern int printf(const char *, ...);
extern void exit(int);
extern int strcmp(const char *, const char *);

#define CHECK(test) do { if (!(test)) failed(__LINE__); } while (0)

static void failed(int line) {
    printf("Control test failed at line %d\n", line);
    exit(1);
}

void Error(const char *fmt, ...) {
    puts(fmt);
    exit(2);
}

static int polls;
static int read_clock(void) {
    return polls;
}

/* Test-only replacements for the two remaining hardware paths. */
void CONTROL_GetDeviceButtons(void) {
    ++polls;
}

unsigned short Joy_x, Joy_y;
unsigned char Joy_xs, Joy_ys, Joy_xb, Joy_yb;

void JoyStick_Vals(void) {
    if (Joy_xs == 0) {
        CHECK(Joy_ys == 1 && Joy_xb == 1 && Joy_yb == 2);
        Joy_x = 10;
        Joy_y = 550;
    } else {
        CHECK(Joy_xs == 2 && Joy_ys == 3 && Joy_xb == 4 && Joy_yb == 8);
        Joy_x = 0;
        Joy_y = 384;
    }
}

static void test_queue(void) {
    int i;
    KB_FlushKeyboardQueue();
    for (i = 0; i < 256; ++i)
        KB_Addch((unsigned char)i);
    for (i = 0; i < 255; ++i) {
        CHECK(KB_KeyWaiting());
        CHECK(KB_Getch() == i);
        KB_Addch((unsigned char)(255 - i));
    }
    for (i = 255; i > 0; --i) {
        CHECK(KB_KeyWaiting());
        CHECK(KB_Getch() == i);
    }
    CHECK(!KB_KeyWaiting());
    KB_TurnKeypadOn();
    CHECK(KB_KeypadActive());
    KB_TurnKeypadOff();
    CHECK(!KB_KeypadActive());
    CHECK(!strcmp(KB_ScanCodeToString(1), "Escape"));
    CHECK(KB_ScanCodeToString(0) == KB_ScanCodeToString(0x60));
    CHECK(KB_ScanCodeToString(0) == KB_ScanCodeToString(255));
    CHECK(KB_StringToScanCode("eScApE") == 1);
    CHECK(KB_StringToScanCode("unknown") == 0);
}

static void test_buttons(void) {
    CONTROL_ClearAssignments();
    CONTROL_DefineFlag(1, 0);
    CONTROL_DefineFlag(39, 1);
    CONTROL_MapKey(1, 0x1e, 0x1f);
    CONTROL_MapKey(39, 0x20, 0x21);
    KB_KeyDown[0x1f] = KB_KeyDown[0x20] = 1;
    CONTROL_GetButtonInput();
    CHECK(CONTROL_ButtonState1 == 2 && CONTROL_ButtonState2 == 128);
    CHECK(!CONTROL_ButtonHeldState1 && !CONTROL_ButtonHeldState2);
    CONTROL_GetButtonInput();
    CHECK(CONTROL_ButtonHeldState1 == 2 && CONTROL_ButtonHeldState2 == 128);
    CONTROL_ClearButton(1);
    CONTROL_GetButtonInput();
    CHECK(!CONTROL_ButtonState1 && CONTROL_ButtonState2 == 128);
    CONTROL_ClearKeyboardFunction(1);
    KB_KeyDown[0x20] = 0;
    CONTROL_GetButtonInput();
    CHECK(!KB_KeyDown[0x1f] && CONTROL_ButtonState2 == 128);
    KB_KeyDown[0x1e] = KB_KeyDown[0x21] = 1;
    CONTROL_GetButtonInput();
    CHECK(CONTROL_ButtonState1 == 2 && !CONTROL_ButtonState2);
    KB_ClearKeysDown();
}

static void test_menu(void) {
    UserInput input;
    KB_KeyDown[0x48] = KB_KeyDown[0x39] = KB_KeyDown[1] = 1;
    CONTROL_GetUserInput(&input);
    CHECK(input.dir == DIR_NORTH && input.button0 && input.button1);
    CONTROL_ClearUserInput(&input);
    CONTROL_GetUserInput(&input);
    CHECK(input.dir == DIR_NONE && !input.button0 && !input.button1);
    KB_ClearKeysDown();
    CONTROL_GetUserInput(&input);
    KB_KeyDown[0x4d] = KB_KeyDown[0x1c] = 1;
    CONTROL_GetUserInput(&input);
    CHECK(input.dir == DIR_EAST && input.button0 && !input.button1);
    KB_ClearKeysDown();
}

static void test_sticks(void) {
    ControlInfo info;
    CONTROL_SetupJoy(0, 0, 600, 0, 600);
    CONTROL_SetupJoy(1, 0, 384, 0, 384);
    CONTROL_JoystickEnabled = 1;
    CONTROL_JoystickPort = 0;
    CONTROL_GetGameInput(&info);
    CHECK(info.dyaw == -29430 && info.dz == 16350);
    CHECK(!info.dx && !info.dy && !info.dpitch && !info.droll);
    CONTROL_JoystickPort = 1;
    CONTROL_GetDeviceMovement(&info);
    CHECK(info.dyaw == -32767 && info.dz == 32767);
}

int main(void) {
    test_queue();
    KB_ClearKeysDown();
    CONTROL_Startup(0, read_clock, 120);
    test_buttons();
    test_menu();
    test_sticks();
    CHECK(polls == 10);
    CONTROL_Shutdown();
    puts("MACT keyboard, buttons, menu and sticks passed");
    return 0;
}
