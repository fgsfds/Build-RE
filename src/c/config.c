extern void KB_Shutdown(void);
extern int _stricmp(const char *s1, const char *s2);
extern void CONTROL_MapButton(int func, int btn, int clicked);
extern void CONTROL_ClearAssignments(void);
extern void CONTROL_Startup(unsigned char type, int (*gettime)(void), int tics);
extern void SetupGameButtons(void);
extern void CONFIG_GetSetupFilename(void);
extern void CONFIG_ReadSetup(void);
extern void CONFIG_SetDefaultKeys(void);

extern char *gamefunctions[39];
extern char *mousedefaults[3];
extern char *mouseclickeddefaults[3];
extern char *joystickdefaults[4];
extern char *joystickclickeddefaults[4];
extern int FXVolume;
extern int MusicVolume;
extern int ReverseStereo;
extern int ControllerType;
extern int lMouseSens;
extern int timert;
extern short Joy_x;
extern short Joy_y;
extern char Joy_xs;
extern char Joy_ys;
extern char Joy_xb;
extern char Joy_yb;

void ShutDown(void) {
    KB_Shutdown();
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

void CONFIG_SetDefaults(void) {
    CONTROL_ClearAssignments();
    CONFIG_SetMouseDefaults();
    CONFIG_SetDefaultKeys();
    FXVolume = 0x80;
    MusicVolume = 0x80;
    ReverseStereo = 0;
    ControllerType = 1;
    lMouseSens = 8;
}

int GetTime(void) {
    return timert++;
}

void SetupInput(void) {
    CONTROL_Startup((unsigned char)ControllerType, GetTime, 0x5dc);
    SetupGameButtons();
}

void LoadConfig(void) {
    CONFIG_GetSetupFilename();
    CONFIG_ReadSetup();
    Joy_x = 0;
    Joy_y = 0;
    Joy_xs = 1;
    Joy_ys = 1;
    Joy_xb = 2;
    Joy_yb = 2;
}
