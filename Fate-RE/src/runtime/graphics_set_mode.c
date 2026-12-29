/* GRAPH mode selection. _ValidMode and _SetMode share the private
 * adapter masks. _NoClear is the public control immediately after them. */
static unsigned long ModeTable[] = {
    0, 0x80, 0x7f, 0x1607f, 0x607f, 0x8080, 0x7f,
    0xfe0ff, 0xfe0ff, 0x77f, 0xa007f, 0xa007f, 0xa007f,
    0x880, 0x880, 0x880, 0xfe0ff, 0xfe0ff
};

short _NoClear = 0;

extern short _SysMonType(void);
#pragma aux _SysMonType modify exact [eax];

extern int adapters_in_eax(int pair);
#pragma aux adapters_in_eax = "" parm [eax] value [eax] modify exact [];
extern short adapter_pair_in_cx(short adapters);
#pragma aux adapter_pair_in_cx = "" parm [cx] value [cx] modify exact [];

/* The processor masks the shift count to five bits, including for high modes. */
extern unsigned long select_mode_bit(unsigned long bit, int mode);
#pragma aux select_mode_bit = "shl edx,cl" parm [edx] [ecx] value [edx] modify exact [];

short _ValidMode(short mode)
{
    short pair, primary, secondary;
    int codes;
    unsigned long mask;

    /* Only AL carries the mode. Bit 7 requests that video memory be kept. */
    mode &= 0xff;
    pair = _SysMonType();
    codes = adapters_in_eax(pair);
    primary = adapter_pair_in_cx(pair);
    mode &= ~0x80;
    secondary = (short)(codes >> 8);
    primary &= 0xff;
    mask = select_mode_bit(1, mode);
    if ((ModeTable[primary] & mask) || (ModeTable[secondary] & mask))
        return 1;
    return 0;
}

extern short display_in_ax(short code);
#pragma aux display_in_ax = "" parm [ax] value [ax] modify exact [];

extern short video_ax(short service, int address, int screen, int control);
#pragma aux video_ax = "push bp" "int 10h" "pop bp" parm [ax] [edx] [ecx] [ebx] value [ax] modify exact [eax ebx ecx edx];

/* The BIOS mode query returns the column count in AH. Discard the
 * no-clear bit in AL, then extract the mode from the low byte. */
#define current_bios_mode() (display_in_ax(video_ax(0xf00, 0, 0, 0) & ~0x80) & 0xff)

extern unsigned short _BiosSeg;
extern unsigned long _BiosOff;

/* The BIOS reads AX. Keep the request in BX up to the register transfer. */
extern short request_in_bx(short mode);
#pragma aux request_in_bx = parm [bx] value [bx] modify exact [];

short _SetMode(short mode)
{
    volatile unsigned char __far *bios_equipment;

    if (_ValidMode(mode)) {
        bios_equipment = (unsigned char __far *)((__segment)_BiosSeg :>
                                                 (unsigned char *)(_BiosOff + 0x10));
        /* Select the display type in bits 4 and 5 of the BIOS equipment byte. */
        *bios_equipment &= 0xcf;
        if (mode == 7 || mode == 0xf)
            *bios_equipment |= 0x30;
        else
            *bios_equipment |= 0x20;
        if (_NoClear)
            mode |= 0x80;
        video_ax(request_in_bx(mode), 0, 0, 0);
    }
    return current_bios_mode();
}
