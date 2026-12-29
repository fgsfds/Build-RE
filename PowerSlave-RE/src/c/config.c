/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted for PowerSlave from the 3D Realms configuration routines.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * See licenses/GPL-2.0.txt and docs/C-RESTORATION-PROGRESS.md.
 */
#include <dos.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "control.h"
#include "keyboard.h"
#include "config.h"
#include "file_lib.h"

extern void *SafeMalloc(long size);
extern void SafeFree(void *ptr);

extern unsigned short Joy_x, Joy_y;
extern unsigned char Joy_xs, Joy_ys, Joy_xb, Joy_yb;

extern unsigned short nCommPort, nIRQ;
#ifdef RELEASE_SEPT
extern short nBaud;
#else
extern int nBaud;
#endif
extern char szPhoneNumber[25], init_string[25];
extern short nCfgNetPlayers, nConnectType;
extern ScriptNumber nStartLevel, nTimeLimit;
extern void SetHiRes(void);

char *gamefunctions[39] = {
    "Move_Forward", "Move_Backward", "Turn_Left", "Turn_Right",
    "Strafe", "Strafe_Left", "Strafe_Right", "Run",
    "Jump", "Crouch", "Fire", "Open",
    "Look_Up", "Look_Down", "Look_Straight", "Aim_Up",
    "Aim_Down", "SendMessage", "Weapon_1", "Weapon_2",
    "Weapon_3", "Weapon_4", "Weapon_5", "Weapon_6",
    "Weapon_7",
#ifdef RELEASE_SEPT
    "Weapon_8", "Weapon_9", "Weapon_10", "Pause",
    "Map", "Zoom_In", "Zoom_Out", "Gamma_Correction",
    "Escape", "Shrink_Screen", "Enlarge_Screen", "Inventory",
    "Inventory_Left", "Inventory_Right",
#else
    "Mouseview", "Pause", "Map", "Zoom_In",
    "Zoom_Out", "Gamma_Correction", "Escape", "Shrink_Screen",
    "Enlarge_Screen", "Inventory", "Inventory_Left", "Inventory_Right",
    "Mouse_Sensitivity_Up", "Mouse_Sensitivity_Down",
#endif
};

char *keydefaults[39][3] = {
    { "Move_Forward", "Up", "Kpad8" },
    { "Move_Backward", "Down", "Kpad2" },
    { "Turn_Left", "Left", "Kpad4" },
    { "Turn_Right", "Right", "Kpad6" },
    { "Strafe", "LAlt", "RAlt" },
    { "Strafe_Left", ",", "" },
    { "Strafe_Right", ".", "" },
    { "Run", "LShift", "RShift" },
    { "Jump", "A", "" },
    { "Crouch", "Z", "" },
    { "Fire", "LCtrl", "RCtrl" },
    { "Open", "Space", "" },
    { "Look_Up", "PgUp", "" },
    { "Look_Down", "PgDn", "" },
    { "Look_Straight", "Home", "" },
    { "Aim_Up", "Insert", "" },
    { "Aim_Down", "Delete", "" },
    { "SendMessage", "T", "" },
    { "Weapon_1", "1", "" },
    { "Weapon_2", "2", "" },
    { "Weapon_3", "3", "" },
    { "Weapon_4", "4", "" },
    { "Weapon_5", "5", "" },
    { "Weapon_6", "6", "" },
    { "Weapon_7", "7", "" },
#ifdef RELEASE_SEPT
    { "Weapon_8", "8", "" },
    { "Weapon_9", "9", "" },
    { "Weapon_10", "0", "" },
#else
    { "Mouseview", "/", "" },
#endif
    { "Pause", "Pause", "" },
    { "Map", "Tab", "" },
    { "Zoom_In", "=", "" },
    { "Zoom_Out", "-", "" },
    { "Gamma_Correction", "F11", "" },
    { "Escape", "Escape", "" },
    { "Shrink_Screen", "Kpad-", "" },
    { "Enlarge_Screen", "Kpad+", "" },
    { "Inventory", "Enter", "" },
    { "Inventory_Left", "[", "" },
    { "Inventory_Right", "]", "" },
#ifndef RELEASE_SEPT
    { "Mouse_Sensitivity_Down", "F7", "" },
    { "Mouse_Sensitivity_Up", "F8", "" },
#endif
};

char *mousedefaults[3] = {
    "Fire", "Strafe", "Move_Forward",
};

char *mouseclickeddefaults[3] = {
    "", "Open", "",
};

char *joystickdefaults[4] = {
    "", "", "", "",
};

char *joystickclickeddefaults[4] = {
    "", "", "", "",
};

char setupfilename[128] = "SETUP.CFG";
#ifndef RELEASE_SEPT
int lMouseSens = 32;
#endif

/* Watcom's tentative definitions have a different order. Keep the
 * two release layouts together in the original BSS segment. */
#pragma data_seg("_BSS", "BSS")
int timert = 0;
#ifdef RELEASE_SEPT
ScriptNumber MidiPort = { 0 };
ScriptNumber ReverseStereo = { 0 };
#endif
ScriptNumber FXVolume = { 0 };
ScriptNumber MusicVolume = { 0 };
ScriptNumber MixRate = { 0 };
#ifndef RELEASE_SEPT
ScriptNumber MidiPort = { 0 };
#endif
ScriptNumber NumVoices = { 0 };
ScriptNumber NumChannels = { 0 };
ScriptNumber NumBits = { 0 };
#ifndef RELEASE_SEPT
ScriptNumber ReverseStereo = { 0 };
#endif
ScriptNumber MusicDevice = { 0 };
ScriptNumber FXDevice = { 0 };
ScriptNumber ControllerType = { 0 };
#pragma data_seg()

void ShutDown(void) {
    KB_Shutdown();
}

void SetupGameButtons(void) {
    CONTROL_DefineFlag(0, 0);
    CONTROL_DefineFlag(1, 0);
    CONTROL_DefineFlag(2, 0);
    CONTROL_DefineFlag(3, 0);
    CONTROL_DefineFlag(4, 0);
    CONTROL_DefineFlag(5, 0);
    CONTROL_DefineFlag(6, 0);
    CONTROL_DefineFlag(8, 0);
    CONTROL_DefineFlag(9, 0);
    CONTROL_DefineFlag(10, 0);
    CONTROL_DefineFlag(11, 0);
    CONTROL_DefineFlag(15, 0);
    CONTROL_DefineFlag(16, 0);
    CONTROL_DefineFlag(12, 0);
    CONTROL_DefineFlag(13, 0);
    CONTROL_DefineFlag(14, 0);
    CONTROL_DefineFlag(7, 0);
    CONTROL_DefineFlag(17, 0);
    CONTROL_DefineFlag(18, 0);
    CONTROL_DefineFlag(19, 0);
    CONTROL_DefineFlag(20, 0);
    CONTROL_DefineFlag(21, 0);
    CONTROL_DefineFlag(22, 0);
    CONTROL_DefineFlag(23, 0);
    CONTROL_DefineFlag(24, 0);
#ifdef RELEASE_SEPT
    CONTROL_DefineFlag(28, 0);
    CONTROL_DefineFlag(29, 0);
    CONTROL_DefineFlag(32, 0);
    CONTROL_DefineFlag(33, 0);
    CONTROL_DefineFlag(34, 0);
    CONTROL_DefineFlag(35, 0);
    CONTROL_DefineFlag(30, 0);
    CONTROL_DefineFlag(31, 0);
    CONTROL_DefineFlag(37, 0);
    CONTROL_DefineFlag(38, 0);
    CONTROL_DefineFlag(36, 0);
#else
    CONTROL_DefineFlag(26, 0);
    CONTROL_DefineFlag(27, 0);
    CONTROL_DefineFlag(30, 0);
    CONTROL_DefineFlag(31, 0);
    CONTROL_DefineFlag(32, 0);
    CONTROL_DefineFlag(33, 0);
    CONTROL_DefineFlag(28, 0);
    CONTROL_DefineFlag(29, 0);
    CONTROL_DefineFlag(35, 0);
    CONTROL_DefineFlag(36, 0);
    CONTROL_DefineFlag(25, 0);
    CONTROL_DefineFlag(34, 0);
    CONTROL_DefineFlag(37, 0);
    CONTROL_DefineFlag(38, 0);
#endif
}

/* The DOS menu assumes at most twenty matching .CFG files. */
void CONFIG_GetSetupFilename(void) {
    struct find_t entry;
    char mask[10];
    char *extension;
    char *names[20];
    int count;
    int i;

    strcpy(setupfilename, "SETUP.CFG");
    extension = setupfilename + strlen(setupfilename) - 1;
    while ((int)(signed char)*extension != '.') {
        --extension;
    }
    strcpy(mask + 1, extension);
    mask[0] = '*';
    count = 0;
    if (_dos_findfirst(mask, 0, &entry) != 0) {
        strcpy(setupfilename, "SETUP.CFG");
        return;
    }
    do {
        names[count] = SafeMalloc(128);
        strcpy(names[count], entry.name);
        count++;
    } while (_dos_findnext(&entry) == 0);

    strcpy(setupfilename, "SETUP.CFG");
    if (count > 1) {
        clock_t deadline;
        printf("\nMultiple Configuration Files Encountered\n");
        printf("========================================\n\n");
        printf("Please choose a configuration file from\n");
        printf("the following list by pressing it's\n");
        printf("corresponding letter:\n\n");
        printf("The default file will be used if no selection\n");
        printf("is made within 10 seconds.\n\n");
        for (i = 0; i < count; ++i) {
            printf("%c. %s\n", 'a' + i, names[i]);
        }
        KB_FlushKeyboardQueue();
        KB_ClearKeysDown();
        deadline = clock() + 10 * CLOCKS_PER_SEC;
        while (clock() < deadline) {
            if (KB_KeyWaiting()) {
                int choice = (signed char)KB_Getch() - 'a';
                if (choice >= 0 && choice < count) {
                    strcpy(setupfilename, names[choice]);
                    break;
                }
            }
        }
    }
    for (i = 0; i < count; ++i) {
        SafeFree(names[i]);
    }
}

int CONFIG_FunctionNameToNum(const char *func) {
    int i;
    for (i = 0; i < 39; i++) {
        if (_stricmp(func, gamefunctions[i]) == 0) {
            return i;
        }
    }
    return -1;
}

const char *CONFIG_FunctionNumToName(int func) {
    if (func < 39) {
        return gamefunctions[func];
    }
    return 0;
}

void CONFIG_SetMouseDefaults(void) {
    int i;
    int fn;
    for (i = 0; i < 3; i++) {
        fn = CONFIG_FunctionNameToNum(mousedefaults[i]);
        if (fn != -1) {
            CONTROL_MapButton(fn, i, 0);
        }
        fn = CONFIG_FunctionNameToNum(mouseclickeddefaults[i]);
        if (fn != -1) {
            CONTROL_MapButton(fn, i, 1);
        }
    }
}

void CONFIG_SetJoystickDefaults(void) {
    int i;
    int fn;
    for (i = 0; i < 4; i++) {
        fn = CONFIG_FunctionNameToNum(joystickdefaults[i]);
        if (fn != -1) {
            CONTROL_MapButton(fn, i, 0);
        }
        fn = CONFIG_FunctionNameToNum(joystickclickeddefaults[i]);
        if (fn != -1) {
            CONTROL_MapButton(fn, i, 1);
        }
    }
}

void CONFIG_SetDefaultKeys(void) {
    int i;
    for (i = 0; i < 39; ++i) {
        int action = CONFIG_FunctionNameToNum(keydefaults[i][0]);
        char *primary = keydefaults[i][1];
        char *secondary = keydefaults[i][2];
        unsigned char key1 = 0;
        unsigned char key2 = 0;
        if (*primary) {
            key1 = KB_StringToScanCode(primary);
        }
        if (*secondary) {
            key2 = KB_StringToScanCode(secondary);
        }
        CONTROL_MapKey(action, key1, key2);
    }
}

void CONFIG_SetDefaults(void) {
    CONTROL_ClearAssignments();
    CONFIG_SetMouseDefaults();
    CONFIG_SetDefaultKeys();
    FXVolume.decimal = 0x80;
    MusicVolume.decimal = 0x80;
    ReverseStereo.decimal = 0;
    ControllerType.decimal = 1;
#ifndef RELEASE_SEPT
    lMouseSens = 8;
#endif
}

void CONFIG_ReadKeys(void) {
    int i, count, action;
    char first[80], second[80];
    unsigned char key1, key2;
    CONFIG_SetDefaultKeys();
    count = NumberOfScriptEntries("KeyDefinitions");
    for (i = 0; i < count; ++i) {
        action = CONFIG_FunctionNameToNum(ScriptEntry("KeyDefinitions", i));
        if (action == -1) {
            continue;
        }
        memset(first, 0, sizeof(first));
        memset(second, 0, sizeof(second));
        ReadScriptDoubleString("KeyDefinitions", ScriptEntry("KeyDefinitions", i), first, second);
        key1 = 0;
        key2 = 0;
        if (first[0]) {
            key1 = KB_StringToScanCode(first);
        }
        if (second[0]) {
            key2 = KB_StringToScanCode(second);
        }
        CONTROL_MapKey(action, key1, key2);
    }
}

void CONFIG_ReadButtons(void) {
    long i;
    int action;
    char button[80], name[80];
    /* Both paths load the joystick defaults before applying overrides. */
    if (ControllerType.decimal == 1) {
        CONFIG_SetJoystickDefaults();
        for (i = 0; i < 3; ++i) {
            sprintf(button, "MouseButton%ld", i);
            memset(name, 0, sizeof(name));
            ReadScriptString("Controls", button, name);
            action = CONFIG_FunctionNameToNum(name);
            if (action != -1) {
                CONTROL_MapButton(action, i, 0);
            }
            sprintf(button, "MouseButtonClicked%ld", i);
            memset(name, 0, sizeof(name));
            ReadScriptString("Controls", button, name);
            action = CONFIG_FunctionNameToNum(name);
            if (action != -1) {
                CONTROL_MapButton(action, i, 1);
            }
        }
    }
    if (ControllerType.decimal == 2) {
        CONFIG_SetJoystickDefaults();
        for (i = 0; i < 4; ++i) {
            sprintf(button, "JoystickButton%ld", i);
            memset(name, 0, sizeof(name));
            ReadScriptString("Controls", button, name);
            action = CONFIG_FunctionNameToNum(name);
            if (action != -1) {
                CONTROL_MapButton(action, i, 0);
            }
            sprintf(button, "JoystickButtonClicked%ld", i);
            memset(name, 0, sizeof(name));
            ReadScriptString("Controls", button, name);
            action = CONFIG_FunctionNameToNum(name);
            if (action != -1) {
                CONTROL_MapButton(action, i, 1);
            }
        }
    }
}

void CONFIG_ReadSetup(void) {
    ScriptNumber value;
    CONFIG_SetDefaults();
    if (!SafeFileExists(setupfilename)) {
        return;
    }
    LoadScript(setupfilename, 0);

    ReadScriptNumber("Sound Setup", "FXDevice", &FXDevice);
    ReadScriptNumber("Sound Setup", "MusicDevice", &MusicDevice);
    ReadScriptNumber("Sound Setup", "FXVolume", &FXVolume);
    ReadScriptNumber("Sound Setup", "MusicVolume", &MusicVolume);
    ReadScriptNumber("Sound Setup", "NumVoices", &NumVoices);
    ReadScriptNumber("Sound Setup", "NumChannels", &NumChannels);
    ReadScriptNumber("Sound Setup", "NumBits", &NumBits);
    ReadScriptNumber("Sound Setup", "MixRate", &MixRate);
    ReadScriptNumber("Sound Setup", "MidiPort", &MidiPort);
    /* The DOS reader consumes these six fields through one scratch slot. */
    ReadScriptNumber("Sound Setup", "BlasterAddress", &value);
    ReadScriptNumber("Sound Setup", "BlasterType", &value);
    ReadScriptNumber("Sound Setup", "BlasterInterrupt", &value);
    ReadScriptNumber("Sound Setup", "BlasterDma8", &value);
    ReadScriptNumber("Sound Setup", "BlasterDma16", &value);
    ReadScriptNumber("Sound Setup", "BlasterEmu", &value);
    ReadScriptNumber("Sound Setup", "ReverseStereo", &ReverseStereo);
    ReadScriptNumber("Controls", "ControllerType", &ControllerType);
    ReadScriptNumber("Screen Setup", "ScreenWidth", &value);
#ifndef RELEASE_SEPT
    if (value.decimal == 640) {
        SetHiRes();
    }
#endif

    ReadScriptNumber("Comm Setup", "ComPort", &value);
    nCommPort = value.decimal;
    ReadScriptNumber("Comm Setup", "PortSpeed", &value);
    nBaud = value.decimal;
    /* A tilde in the script requests the default IRQ for the port. */
    nIRQ = ReadScriptNumber("Comm Setup", "IrqNumber", &value);
    if (nIRQ) {
        switch (nCommPort) {
        case 1:
        case 3:
            nIRQ = 4;
            break;
        default:
            nIRQ = 3;
        }
    } else {
        nIRQ = value.decimal;
    }
    ReadScriptString("Comm Setup", "PhoneNumber", szPhoneNumber);
    ReadScriptString("Comm Setup", "InitString", init_string);
    ReadScriptNumber("Comm Setup", "NumberPlayers", &value);
    nCfgNetPlayers = value.decimal;
    nStartLevel.decimal = -1;
    ReadScriptNumber("Comm Setup", "StartLevel", &nStartLevel);
    ReadScriptNumber("Comm Setup", "TimeLimit", &nTimeLimit);
    ReadScriptNumber("Comm Setup", "ConnectType", &value);
    nConnectType = value.decimal;
    /* The DOS code tests the last value read, even after reading ConnectType. */
    if (value.decimal == 640) {
        SetHiRes();
    }
    CONTROL_ClearAssignments();
    CONFIG_ReadKeys();
    CONFIG_ReadButtons();
    FreeScript();
}

int GetTime(void) {
    return timert++;
}

void SetupInput(void) {
    CONTROL_Startup((unsigned char)ControllerType.decimal, GetTime, 0x5dc);
    SetupGameButtons();
}

void LoadConfig(void) {
    CONFIG_GetSetupFilename();
    CONFIG_ReadSetup();
#ifndef RELEASE_SEPT
    Joy_x = 0;
    Joy_y = 0;
    Joy_xs = 1;
    Joy_ys = 1;
    Joy_xb = 2;
    Joy_yb = 2;
#endif
}
