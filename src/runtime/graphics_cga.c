#include "pixregs.h"

/* GRAPH CGA driver. Modes 4 and 5 use four pixels per byte, mode 6
 * uses eight. All three modes have two interleaved 8 KiB banks. */
extern void _GrInit(short width, short bits, short colors, short height,
            int pages, int selector, unsigned long offset, int stride, int flags);
#pragma aux _GrInit parm routine [eax] [ecx] [ebx] [edx] modify exact [eax edx ebx ecx];
extern unsigned long _CgaOff;
extern short _CgaSeg;
extern short _SetMode(short mode);
#pragma aux _SetMode modify exact [eax];

static short _CGAInit(short mode)
{
    if (_SetMode(mode) == mode) {
        if (mode == 6)
            _GrInit(640, 1, 2, 200, 1, _CgaSeg, _CgaOff, 0, 0);
        else
            _GrInit(320, 2, 4, 200, 1, _CgaSeg, _CgaOff, 0, 0);
        return 1;
    }
    return 0;
}

/* Watcom shares this return with the end of _CGAInit. */
static void _NoOp(void)
{
}

extern struct {
    unsigned char state[42];   /* preceding fields in the packed GRAPH record */
    unsigned short selector;
    unsigned long offset;
} _ConfigBuffer;
extern struct {
    unsigned long address;
    unsigned short selector, color, mask, bit;
} _Screen;

extern unsigned short cga_odd_row(unsigned short offset);
#pragma aux cga_odd_row = "" parm [dx] value [dx] modify exact [];
/* The scanline calculation retains X in CX until the pixel bit is selected. */
extern short saved_x_from_cx(void);
#pragma aux saved_x_from_cx = value [cx] modify exact [];

/* Both address calculations use a word spill and a byte parity test.
 * Their final stores share one tail, beginning after the packed mask. */
static void _Setup6(short x, short y, short color)
{
    int row, column;
    short saved_x;
    volatile PixelWord scanline;
    unsigned short bit, selector, offset;
    unsigned long address;
    unsigned char count, color_count;
    unsigned mask;

    saved_x = x_in_ecx(x);
    scanline.word = y;
    row = byte_offset_in_edx((coordinate_in_eax(y) >> 1) * 80);
    column = coordinate_in_eax(saved_x) >> 3;
    offset = row + column;
    if (scanline.byte[0] & 1)
        offset = cga_odd_row(offset + 0x2000);
    address = offset_to_eax(offset);
    {
        PixelWord coordinate;
        coordinate.word = saved_x_from_cx();
        coordinate.byte[0] &= 7;
        coordinate.byte[1] = 0;
        bit = (unsigned short)x_in_ecx(coordinate.word);
    }
    selector = load_selector_in_dx(_ConfigBuffer.selector);
    _Screen.bit = bit;
    address = bank_address_in_eax(address + _ConfigBuffer.offset);
    _Screen.selector = selector;
    count = count_in_dl(*(volatile unsigned char *)&_Screen.bit);
    _Screen.address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfe, count));
    mask = bank_address_in_eax((mask << 8) | 1);
    color_count = color_count_in_cl(count);
    _Screen.mask = mask;
    _Screen.color = rotate_vga_byte(color, color_count);
}

/* Double the low two bits for a two-bit pixel. The high word of ECX
 * is immaterial because only the low word goes into the screen record. */
extern unsigned column_in_ecx(unsigned short);
#pragma aux column_in_ecx = "" parm [cx] value [ecx] modify exact [];

static void _Setup4(short x, short y, short color)
{
    int row, column;
    short saved_x;
    volatile PixelWord scanline;
    unsigned short selector, offset;
    unsigned bit;
    unsigned long address;
    unsigned char count, color_count;
    unsigned mask;

    saved_x = x_in_ecx(x);
    scanline.word = y;
    row = byte_offset_in_edx((coordinate_in_eax(y) >> 1) * 80);
    column = coordinate_in_eax(saved_x) >> 2;
    offset = row + column;
    if (scanline.byte[0] & 1)
        offset += 0x2000;
    {
        PixelWord coordinate;
        coordinate.word = saved_x_from_cx();
        coordinate.byte[0] &= 3;
        coordinate.byte[1] = 0;
        bit = column_in_ecx(coordinate.word);
    }
    selector = load_selector_in_dx(*(volatile unsigned short *)&_ConfigBuffer.selector);
    bit = count_in_ecx(bit + bit);
    address = offset_to_eax(offset);
    _Screen.bit = bit;
    _Screen.selector = selector;
    count = count_in_dl(*(volatile unsigned char *)&_Screen.bit);
    address = bank_address_in_eax(address + _ConfigBuffer.offset);
    count = count_in_dl(count + 1);
    _Screen.address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfc, count));
    mask = bank_address_in_eax((mask << 8) + 2);
    color_count = color_count_in_cl(count);
    _Screen.mask = mask;
    _Screen.color = rotate_vga_byte(color, color_count);
}

extern void _GetState(void);
#pragma aux _GetState modify exact [eax];
extern int save_requested_mode(int);
#pragma aux save_requested_mode = parm [edx] value [edx] modify exact [];
extern int request_in_eax(int);
#pragma aux request_in_eax = parm [eax] value [eax] modify exact [];
static int _TextInit(int);
#pragma aux _TextInit modify exact [eax];
static int _TextInit(int requested)
{
    int original = save_requested_mode(requested);
    short actual = _SetMode((short)request_in_eax(requested));
    if (actual == (short)original) {
        _GetState();
        return 1;
    }
    return 0;
}

/* Keep the three device records in dispatch order. */
typedef void (*Callback)(void);
extern void _MoveUp(void);
extern void _Move2Left(void);
extern void _MoveDown(void);
extern void _Move2Right(void);
extern void _CoRep(void);
extern void _CoXor(void);
extern void _CoAnd(void);
extern void _CoOr(void);
extern void _Get2Dot(void);
extern void _Pix2Zap(void);
extern void _Pix2Fill(void);
extern void _Pix2Copy(void);
extern void _Pix2Read(void);
extern void _CGAScanLeft(void);
extern void _CGAScan2Right(void);
extern void _Move1Left(void);
extern void _Move1Right(void);
extern void _Get1Dot(void);
extern void _Pix1Zap(void);
extern void _Pix1Fill(void);
extern void _Pix1Copy(void);
extern void _Pix1Read(void);
extern void _CGAScan1Right(void);

Callback _GrCGA_4[20] = {
    (Callback)_CGAInit, _NoOp, _NoOp, _NoOp,
    (Callback)_Setup4, _MoveUp, _Move2Left, _MoveDown,
    _Move2Right, _CoRep, _CoXor, _CoAnd,
    _CoOr, _Get2Dot, _Pix2Zap, _Pix2Fill,
    _Pix2Copy, _Pix2Read, _CGAScanLeft, _CGAScan2Right,
};

Callback _GrCGA_6[20] = {
    (Callback)_CGAInit, _NoOp, _NoOp, _NoOp,
    (Callback)_Setup6, _MoveUp, _Move1Left, _MoveDown,
    _Move1Right, _CoRep, _CoXor, _CoAnd,
    _CoOr, _Get1Dot, _Pix1Zap, _Pix1Fill,
    _Pix1Copy, _Pix1Read, _CGAScanLeft, _CGAScan1Right,
};

Callback _TextDevice[20] = {
    (Callback)_TextInit, _NoOp, _NoOp, _NoOp,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
};
