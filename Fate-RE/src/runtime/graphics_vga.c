/* GRAPH VGA driver. Modes 17 and 19 have distinct pixel layouts.
 * Mode 18 reuses the 80-byte EGA planar routines. */
#include "grdev.h"
#include "pixregs.h"

/* Keep the two VGA return paths in their original order. */
extern short vga_result_in_ax(short success);
#pragma aux vga_result_in_ax = "" parm [ax] value [ax] modify exact [];

static short _VGAInit(short mode)
{
    if (_SetMode(mode) == mode) {
        if (mode == 0x11)
            set_graphics_layout(640, 1, 2, 480, 1, _EgaSeg, _EgaOff, 0, 0);
        else if (mode == 0x12)
            set_graphics_layout(640, 4, 16, 480, 1, _EgaSeg, _EgaOff, 0, 1);
        else
            set_graphics_layout(320, 8, 256, 200, 1, _EgaSeg, _EgaOff, 0, 0);
        return vga_result_in_ax(1);
    }
    return 0;
}

static void _NoOp(void)
{
}

static void _Setup17(short x, short y, short color)
{
    int row, column;
    short saved_x;
    unsigned short bit, selector;
    unsigned long address;
    unsigned char count;
    unsigned mask;
    unsigned char color_count;

    saved_x = x_in_ecx(x);
    row = byte_offset_in_edx(coordinate_in_eax(y) * 80);
    column = coordinate_in_eax(saved_x);
    {
        PixelWord coordinate;
        coordinate.word = saved_x;
        coordinate.byte[0] &= 7;
        coordinate.byte[1] = 0;
        bit = (unsigned short)x_in_ecx(coordinate.word);
    }
    column >>= 3;
    _Screen.bit = bit;
    address = bank_address_in_eax(column + row);
    selector = load_selector_in_dx(*(volatile unsigned short *)&_ConfigBuffer.current_selector);
    address = bank_address_in_eax(address + _ConfigBuffer.current_offset);
    _Screen.selector = selector;
    count = count_in_dl(*(volatile unsigned char *)&_Screen.bit);
    _Screen.address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfe, count));
    mask = bank_address_in_eax((mask << 8) + 1);
    color_count = color_count_in_cl(count);
    _Screen.mask = mask;
    _Screen.color = rotate_vga_byte(color, color_count);
}

static void _Setup19(short x, short y, short color)
{
    int row_offset, column;
    unsigned long address;
    unsigned short selector;

    row_offset = byte_offset_in_edx(coordinate_in_eax(y) * 320);
    _Screen.bit = 0;
    column = x;
    _Screen.color = color;
    address = column + row_offset;
    selector = _ConfigBuffer.current_selector;
    address += _ConfigBuffer.current_offset;
    _Screen.selector = selector;
    _Screen.address = address;
}

extern void _EGAMoveUpHi(void);
extern void _Move1Left(void);
extern void _EGAMoveDownHi(void);
extern void _Move1Right(void);
extern void _CoRep(void);
extern void _CoXor(void);
extern void _CoAnd(void);
extern void _CoOr(void);
extern void _Get1Dot(void);
extern void _Pix1Zap(void);
extern void _Pix1Fill(void);
extern void _Pix1Copy(void);
extern void _Pix1Read(void);
extern void _CGAScanLeft(void);
extern void _CGAScan1Right(void);
extern void _EGASet(void);
extern void _EGAReset(void);
extern void _EGASetup80(short, short, short);
extern void _EGAMoveLeft(void);
extern void _EGAMoveRight(void);
extern void _EGARep(void);
extern void _EGAGetDot(void);
extern void _EGAZap(void);
extern void _EGAFill(void);
extern void _EGAPixCopy(void);
extern void _EGAReadRow(void);
extern void _EGAScanLeft(void);
extern void _EGAScanRight(void);
extern void _MoveUp19(void);
extern void _MoveLeft19(void);
extern void _MoveDown19(void);
extern void _MoveRight19(void);
extern void _Rep19(void);
extern void _And19(void);
extern void _GetDot19(void);
extern void _Zap19(void);
extern void _Fill19(void);
extern void _PixCopy19(void);
extern void _PixRead19(void);
extern void _ScanLeft19(void);
extern void _ScanRight19(void);

GraphicsDevice _GrVGA_17 = {
    _VGAInit, _NoOp, _NoOp, _NoOp,
    _Setup17, _EGAMoveUpHi, _Move1Left, _EGAMoveDownHi,
    _Move1Right, _CoRep, _CoXor, _CoAnd,
    _CoOr, _Get1Dot, _Pix1Zap, _Pix1Fill,
    _Pix1Copy, _Pix1Read, _CGAScanLeft, _CGAScan1Right,
};

GraphicsDevice _GrVGA_18 = {
    _VGAInit, _NoOp, _EGASet, _EGAReset,
    _EGASetup80, _EGAMoveUpHi, _EGAMoveLeft, _EGAMoveDownHi,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

GraphicsDevice _GrVGA_19 = {
    _VGAInit, _NoOp, _NoOp, _NoOp,
    _Setup19, _MoveUp19, _MoveLeft19, _MoveDown19,
    _MoveRight19, _Rep19, _CoXor, _And19,
    _CoOr, _GetDot19, _Zap19, _Fill19,
    _PixCopy19, _PixRead19, _ScanLeft19, _ScanRight19,
};
