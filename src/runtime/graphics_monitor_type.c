/* GRAPH monitor detection. Only _SysMonType is visible outside this member.
 * CheckMONO and CheckCGA share the private cursor register probe. */
extern short display_in_ax(short code);
#pragma aux display_in_ax = "" parm [ax] value [ax] modify exact [];
extern short memory_in_bx(short count);
#pragma aux memory_in_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned short _BiosSeg;
extern unsigned long _BiosOff;

/* INT 10h function 1Ah returns a signature in AL. The second call
 * provides the active and alternate adapter codes in BL and BH. */
extern short bios_display_service(int dx, int cx, int bx, int service);
#pragma aux bios_display_service = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [ax] modify exact [eax ebx ecx edx];
extern short bios_display_combination(int dx, int cx, int bx, int service);
#pragma aux bios_display_combination = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [bx] modify exact [eax ebx ecx edx];

static unsigned char CheckMONO(void);
#pragma aux CheckMONO modify exact [eax];
static short DCCEmulate(void);
#pragma aux DCCEmulate modify exact [eax];
extern short _SuperVGAType(void);
#pragma aux _SuperVGAType modify exact [eax];

short _SysMonType(void)
{
    unsigned char flags;
    unsigned char __far *equipment;
    short codes, alternate;
    unsigned char primary, secondary;

    if ((bios_display_service(0, 0, 0, 0x1a00) & 0xff) != 0x1a)
        goto fallback;

    codes = bios_display_combination(0, 0, 0, 0x1a00);
    alternate = display_in_ax((short)(codes >> 8));
    primary = (unsigned char)codes;
    secondary = (unsigned char)alternate;

    if (primary > 0xc)
        goto fallback;
    if (primary == 1)
        primary = CheckMONO();
    if (secondary == 1)
        secondary = CheckMONO();
    if (primary == 4 || secondary == 4) {
        equipment = (unsigned char __far *)((__segment)_BiosSeg :> (unsigned char *)(_BiosOff + 0x88));
        flags = *equipment & 15;
        if (flags == 3)
            secondary = flags;
        if (flags == 9)
            primary = 3;
    }
    if (primary == 7 || primary == 8) {
        if (_SuperVGAType())
            primary = primary + 9;
    } else if (secondary == 7 || secondary == 8) {
        if (_SuperVGAType())
            secondary = 9;
    }
    return (short)(primary + ((unsigned short)secondary << 8));

fallback:
    return DCCEmulate();
}

/* Keep the separate BIOS and legacy fallback probe paths. */
extern void preserve_ega_probe_order(void);
#pragma aux preserve_ega_probe_order = "" modify exact [];
static short CheckCGA(void);
#pragma aux CheckCGA modify exact [eax];

/* Function 12h with BL = 10h queries EGA state. The configuration
 * call clears only CL, retaining the incoming high bits of ECX. */
extern short bios_ega_switches(int dx, int cx, int bx, int service);
#pragma aux bios_ega_switches = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [cx] modify exact [eax ebx ecx edx];
extern short bios_ega_configuration(int dx, unsigned char cl, int bx, int service);
#pragma aux bios_ega_configuration = "push bp" "int 10h" "pop bp" parm [edx] [cl] [ebx] [eax] value [bx] modify exact [eax ebx ecx edx];
extern unsigned char bios_legacy_active_mode(int dx, int cx, int bx, int service);
#pragma aux bios_legacy_active_mode = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [al] modify exact [eax ebx ecx edx];

static short DCCEmulate(void)
{
    volatile unsigned char mono, color;
    short ega, config, memory;
    unsigned char flags, mode;
    unsigned char __far *equipment;
    unsigned short secondary, primary;

    if ((bios_ega_switches(0, 0, 0x10, 0x1200) & 0xff) >= 0xc)
        goto fallback_color;

    /* The original test sign-extends BH and treats BL as a memory code. */
    config = bios_ega_configuration(0, 0, 0x10, 0x1200);
    ega = display_in_ax((short)(config >> 8));
    memory = memory_in_bx(config & 0xff);
    if (ega > 1 || memory > 3) {
        color = CheckCGA();
        goto probe_mono;
    }
    if (ega == 0) {
        equipment = (unsigned char __far *)((__segment)_BiosSeg :> (unsigned char *)(_BiosOff + 0x88));
        flags = (*equipment & 15);
        if (flags == 3 || flags == 9)
            color = 3;
        else
            color = 4;
        goto probe_mono;
    }

    flags = CheckCGA();
    mono = 5;
    color = flags;
    goto query_current_mode;

fallback_color:
    color = CheckCGA();
    preserve_ega_probe_order();
probe_mono:
    mono = CheckMONO();

query_current_mode:
    mode = bios_legacy_active_mode(0, 0, 0, 0xf00) & 0x7f;
    if (mode == 7 || mode == 0xb || mode == 0xf) {
        secondary = color;
        primary = mono;
    } else {
        secondary = mono;
        primary = color;
    }
    return (short)((secondary << 8) + primary);
}

static short ChkCursorReg(short port);
#pragma aux ChkCursorReg modify exact [eax];

extern unsigned inp(unsigned port);
extern int outp(unsigned port, int value);
#pragma intrinsic(inp, outp)


/* Keep the sync bit in CX and the poll count in BX. */
extern short status_in_cx(short value);
#pragma aux status_in_cx = parm [cx] value [cx] modify exact [];
extern short sample_in_bx(short sample);
#pragma aux sample_in_bx = "" parm [bx] value [bx] modify exact [];
extern short result_in_dx(short result);
#pragma aux result_in_dx = "" parm [dx] value [dx] modify exact [];
extern short classify_hercules_status(unsigned short status);
#pragma aux classify_hercules_status = "" parm [ax] value [ax] modify exact [];

static unsigned char CheckMONO(void)
{
    short initial, type;
    unsigned short sample;
    short features;
    int status;

    if (!ChkCursorReg(0x3b4))
        goto absent;

    initial = status_in_cx(inp(0x3ba));
    sample = sample_in_bx(0);
    /* Isolate bit 7 in CL before clearing the high byte of the saved word. */
    initial = status_in_cx(initial & ~0x7f) & 0xff;
    for (; sample < 0x8000; ++sample) {
        status = inp(0x3ba);
        if ((status & 0x80) == initial)
            continue;
        {
            union { unsigned short word; unsigned char byte[2]; } status_word;
            status_word.word = inp(0x3ba);
            status_word.byte[0] &= 0x70;
            status_word.byte[1] = 0;
            features = classify_hercules_status(status_word.word);
        }
        if (!features) {
            type = 13;
            goto done;
        }
        if (!(features & 0x10)) {
            type = 14;
            goto done;
        }
        type = 15;
        goto done;
    }
    /* A controller without a changing status bit is monochrome text only. */
    type = 1;
    goto done;
absent:
    type = 0;
done:
    /* The caller needs AL, but this member returns the complete word. */
    return display_in_ax(result_in_dx(type));
}

static short CheckCGA(void)
{
    short adapter = ChkCursorReg(0x3d4);
    if (adapter)
        return 2;
    return 0;
}

/* Preserve the hardware settling delay between the write and readback. */
extern void Idle(void);
#pragma aux Idle = "jmp short delay_one" "delay_one:" "jmp short delay_two" "delay_two:" "jmp short delay_end" "delay_end:" modify exact [];

static short ChkCursorReg(short port)
{
    volatile short old_value;
    short updated;
    short data_port = port + 1;
    outp(port, 0xf);
    old_value = inp(data_port);
    outp(data_port, 0x5a);
    Idle();
    updated = inp(data_port);
    outp(data_port, (unsigned char)old_value);
    return updated == 0x5a;
}
