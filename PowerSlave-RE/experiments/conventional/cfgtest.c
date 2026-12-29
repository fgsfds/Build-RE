/* Exercise the DOS configuration reader in a fresh test directory.
 * No device setup, interrupt hooks or game code outside config.c. */
#include <stdio.h>
#include <string.h>
#include "config.h"
#include "control.h"
#include "keyboard.h"

extern void exit(int);
#define CHECK(test) do { if (!(test)) failed(__LINE__); } while (0)

static void failed(int line) {
    printf("Settings test failed at line %d\n", line);
    exit(1);
}

unsigned short Joy_x, Joy_y, nCommPort, nIRQ;
unsigned char Joy_xs, Joy_ys, Joy_xb, Joy_yb;
#ifdef RELEASE_SEPT
short nBaud;
#else
int nBaud;
#endif
char szPhoneNumber[25], init_string[25];
short nCfgNetPlayers, nConnectType;
ScriptNumber nStartLevel, nTimeLimit;

static int highRes;

void SetHiRes(void) {
    ++highRes;
}

/* The isolated reader should never poll hardware. */
void JoyStick_Vals(void) {
    failed(__LINE__);
}

void CONTROL_GetDeviceButtons(void) {
    failed(__LINE__);
}

static void write_setup(int port, int irq) {
    OpenSaveScript("SETUP.CFG");
    WriteScriptSectionHeader("Sound Setup");
    WriteScriptNumber("FXVolume", 70, 0, 0);
    WriteScriptNumber("MusicVolume", 55, 0, 0);
    WriteScriptNumber("BlasterAddress", 0x220, 1, 0);
    WriteScriptSectionHeader("Controls");
    WriteScriptNumber("ControllerType", 1, 0, 0);
    WriteScriptString("MouseButton0", "Jump");
    WriteScriptSectionHeader("KeyDefinitions");
    WriteScriptDoubleString("Move_Forward", "W", "E");
    WriteScriptDoubleString("NoSuchAction", "S", "D");
    WriteScriptSectionHeader("Screen Setup");
    WriteScriptNumber("ScreenWidth", 640, 0, 0);
    WriteScriptSectionHeader("Comm Setup");
    WriteScriptNumber("ComPort", port, 0, 0);
    WriteScriptNumber("PortSpeed", 9600, 0, 0);
    WriteScriptNumber("IrqNumber", irq, 0, irq == 0);
    WriteScriptString("PhoneNumber", "1234");
    WriteScriptString("InitString", "ATZ");
    WriteScriptNumber("NumberPlayers", 2, 0, 0);
    WriteScriptNumber("StartLevel", 4, 0, 0);
    WriteScriptNumber("TimeLimit", 30, 0, 0);
    WriteScriptNumber("ConnectType", 1, 0, 0);
    CloseSaveScript();
}

static void check_key(char *key, int expected) {
    unsigned char scan = KB_StringToScanCode(key);
    CHECK(scan != 0);
    KB_KeyDown[scan] = 1;
    CHECK(CONTROL_KeyboardFunctionPressed(0) == expected);
    KB_KeyDown[scan] = 0;
}

int main(void) {
    SetupGameButtons();
    LoadConfig();
    CHECK(!strcmp(setupfilename, "SETUP.CFG"));
    CHECK(FXVolume.decimal == 128 && MusicVolume.decimal == 128);
    CHECK(CONFIG_FunctionNameToNum("move_forward") == 0);
    CHECK(CONFIG_FunctionNameToNum("NoSuchAction") == -1);
    CHECK(CONFIG_FunctionNumToName(39) == 0);
#ifdef RELEASE_SEPT
    CHECK(CONFIG_FunctionNameToNum("Weapon_10") == 27);
    CHECK(CONFIG_FunctionNameToNum("Mouseview") == -1);
#else
    CHECK(CONFIG_FunctionNameToNum("Mouseview") == 25 && lMouseSens == 8);
    CHECK(CONFIG_FunctionNameToNum("Weapon_10") == -1);
#endif
    check_key("Up", 1);
    check_key("W", 0);

    write_setup(3, 0);
    LoadConfig();
    CHECK(FXVolume.decimal == 70 && MusicVolume.decimal == 55);
    CHECK(nCommPort == 3 && nIRQ == 4 && nBaud == 9600);
    CHECK(!strcmp(szPhoneNumber, "1234") && !strcmp(init_string, "ATZ"));
    CHECK(nCfgNetPlayers == 2 && nConnectType == 1);
    CHECK(nStartLevel.decimal == 4 && nTimeLimit.decimal == 30);
#ifdef RELEASE_SEPT
    CHECK(highRes == 0);
#else
    CHECK(highRes == 1);
#endif
    check_key("Up", 0);
    check_key("W", 1);
    check_key("E", 1);

    write_setup(2, 0);
    LoadConfig();
    CHECK(nCommPort == 2 && nIRQ == 3);
    write_setup(1, 7);
    LoadConfig();
    CHECK(nCommPort == 1 && nIRQ == 7);
    puts("DOS settings, key overrides and serial defaults passed");
    return 0;
}
