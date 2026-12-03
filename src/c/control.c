extern void *memset(void *dst, int c, unsigned int n);
extern void CONTROL_CheckRange(int which);
extern void CONTROL_GetDeviceMovement(void *info);
extern void CONTROL_GetButtonInput(void);
extern void CONTROL_GetUserInput(void *info);

extern unsigned long CONTROL_JoysPresent[];
extern unsigned char CONTROL_Flags[64];
extern unsigned char CONTROL_KeyMapping[64][2];
extern volatile unsigned char KB_KeyDown[];
extern long CONTROL_DeviceButtonMapping[16][2];
extern unsigned long CONTROL_ButtonState1;
extern unsigned long CONTROL_ButtonState2;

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
