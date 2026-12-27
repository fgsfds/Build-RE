extern struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
    void *device;
    short clip_left, clip_right, clip_top, clip_bottom;
} _ConfigBuffer;
extern void _CursorOff(void);
#pragma aux _CursorOff modify exact [eax];
extern void _GrEpilog(void);
#pragma aux _GrEpilog modify exact [eax];

/* Match the blink-bit transfer from EAX to EDX in the text-mode path. */
extern int blink_in_edx(int blink);
#pragma aux blink_in_edx = parm [edx] value [edx] modify exact [];
extern int blink_in_eax(int blink);
#pragma aux blink_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned char _GrMode, _CharAttr;

short _gettextcolor(void)
{
    int blink;
    int color;
    if (_GrMode)
        return _CharAttr;
    blink = blink_in_edx(blink_in_eax(_CharAttr & 0x80));
    color = _CharAttr & 0xf;
    return (blink >> 3) + color;
}

extern short read_text_color(void);
#pragma aux read_text_color "_gettextcolor_" modify exact [eax];

short _settextcolor(short color)
{
    short previous = read_text_color();
    if (_GrMode) {
        unsigned char mask;
        _CursorOff();
        mask = ((unsigned char)_ConfigBuffer.colors - 1) | 0x80;
        _CharAttr = (unsigned char)color & mask;
        _GrEpilog();
    } else {
        unsigned char blink = (unsigned char)color & 0x10;
        unsigned char foreground = (unsigned char)color & 0xf;
        blink <<= 3;
        _CharAttr &= 0x70;
        _CharAttr |= blink + foreground;
    }
    return previous;
}
