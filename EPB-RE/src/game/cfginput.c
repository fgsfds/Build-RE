/* Reconstructed EPB keyboard, mouse and joystick setup. */
extern long CONFIG_FunctionNameToNum(char *), CONFIG_AnalogNameToNum(char *);
extern int sprintf(char *, const char *, ...);
extern void SCRIPT_GetString(long, char *, char *, char *);
extern long SCRIPT_GetNumber(long, char *, char *, long *);
extern void CONTROL_MapButton(long, long, long), CONTROL_MapDigitalAxis(long, long, long);
extern void CONTROL_MapAnalogAxis(long, long), CONTROL_SetAnalogAxisScale(long, long);
extern void CONTROL_SetMouseSensitivity(long);
extern char controls_setup[], key_joystick_port[], key_mouse_sensitivity[], key_enable_rudder[];
extern char mouse_button[], mouse_clicked[], mouse_analog[], mouse_negative[], mouse_positive[],
    mouse_scale[];
extern char joystick_button[], joystick_clicked[], joystick_analog[], joystick_negative[],
    joystick_positive[], joystick_scale[];
extern char gamepad_negative[], gamepad_positive[];
extern unsigned char joystick_port;
extern long enable_rudder;
/* SCRIPT_GetNumber can leave the destination untouched. On the first
 * axis that means the previous contents of the stack slot. Load its
 * machine value without evaluating uninitialized C storage. Both callers
 * place scale at ESP + 0xa4 after reserving their 168-byte frames. */
extern long read_axis_scale(void);
#pragma aux read_axis_scale = "mov edx,dword ptr [esp+0xa4]" value [edx];
extern char key_definitions[];
extern long setup_handle;
extern long SCRIPT_NumberEntries(long, char *);
extern char *SCRIPT_Entry(long, char *, long);
extern void SCRIPT_GetDoubleString(long, char *, char *, char *, char *);
extern unsigned char KB_StringToScanCode(char *);
extern void CONTROL_MapKey(long, unsigned char, unsigned char);
extern void *memset(void *, int, unsigned);

/* The supplied binding strings must fit the 80-byte key buffers. */
void CONFIG_ReadKeys(void)
{
    long i, entries, function;
    char key[80], alternate[80];
    unsigned char primary, secondary;
    entries = SCRIPT_NumberEntries(setup_handle, key_definitions);
    for (i = 0; i < entries; i++) {
        function = CONFIG_FunctionNameToNum(SCRIPT_Entry(setup_handle, key_definitions, i));
        if (function == -1)
            continue;
        memset(key, 0, sizeof(key));
        memset(alternate, 0, sizeof(alternate));
        SCRIPT_GetDoubleString(setup_handle, key_definitions,
                               SCRIPT_Entry(setup_handle, key_definitions, i), key, alternate);
        primary = 0;
        secondary = 0;
        if (key[0])
            primary = KB_StringToScanCode(key);
        if (alternate[0])
            secondary = KB_StringToScanCode(alternate);
        CONTROL_MapKey(function, primary, secondary);
    }
}

void CONFIG_SetupMouse(long handle)
{
    long i;
    long scale;
    long function;
    char value[80], key[80];
    for (i = 0; i < 3; i++) {
        sprintf(key, mouse_button, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 0);
        sprintf(key, mouse_clicked, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 1);
    }
    for (i = 0; i < 2; i++) {
        sprintf(key, mouse_analog, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_AnalogNameToNum(value);
        if (function != -1)
            CONTROL_MapAnalogAxis(i, function);
        sprintf(key, mouse_negative, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 0);
        sprintf(key, mouse_positive, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 1);
        sprintf(key, mouse_scale, i);
        SCRIPT_GetNumber(handle, controls_setup, key, &scale);
        CONTROL_SetAnalogAxisScale(i, read_axis_scale());
    }
    /* Missing sensitivity or joystick port keeps the last digital
     * binding number. The gamepad and joystick repeat this convention. */
    SCRIPT_GetNumber(handle, controls_setup, key_mouse_sensitivity, &function);
    CONTROL_SetMouseSensitivity(function);
}

void CONFIG_SetupGamePad(long handle)
{
    long i;
    long function;
    char value[80], key[80];
    for (i = 0; i < 8; i++) {
        sprintf(key, joystick_button, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 0);
        sprintf(key, joystick_clicked, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 1);
    }
    for (i = 0; i < 2; i++) {
        sprintf(key, gamepad_negative, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 0);
        sprintf(key, gamepad_positive, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 1);
    }
    SCRIPT_GetNumber(handle, controls_setup, key_joystick_port, &function);
    joystick_port = (unsigned char)function;
}

void CONFIG_SetupJoystick(long handle)
{
    long i;
    long scale;
    long function;
    char key[80], value[80];
    for (i = 0; i < 8; i++) {
        sprintf(key, joystick_button, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 0);
        sprintf(key, joystick_clicked, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapButton(function, i, 1);
    }
    for (i = 0; i < 4; i++) {
        sprintf(key, joystick_analog, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_AnalogNameToNum(value);
        if (function != -1)
            CONTROL_MapAnalogAxis(i, function);
        sprintf(key, joystick_negative, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 0);
        sprintf(key, joystick_positive, i);
        memset(value, 0, sizeof(value));
        SCRIPT_GetString(handle, controls_setup, key, value);
        function = CONFIG_FunctionNameToNum(value);
        if (function != -1)
            CONTROL_MapDigitalAxis(i, function, 1);
        sprintf(key, joystick_scale, i);
        SCRIPT_GetNumber(handle, controls_setup, key, &scale);
        CONTROL_SetAnalogAxisScale(i, read_axis_scale());
    }
    SCRIPT_GetNumber(handle, controls_setup, key_joystick_port, &function);
    joystick_port = (unsigned char)function;
    SCRIPT_GetNumber(handle, controls_setup, key_enable_rudder, &enable_rudder);
}
