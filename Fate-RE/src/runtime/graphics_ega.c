/* GRAPH EGA driver. The even/odd modes share a separate two-plane
 * device and use the low and high plane pairs for each color bit. */
#include "grdev.h"

extern GraphicsDevice _GrEGA_EO;
extern short _PlotAct;

static unsigned char ActnTab[] = { 0, 0x18, 0x08, 0x10 };
static unsigned char MonoTab[] = { 0, 3, 12, 15 };

extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outpw)
extern unsigned sequencer_in_edx(unsigned v);
#pragma aux sequencer_in_edx = parm [edx] value [edx] modify exact [];
extern short query_ega_memory_configuration(int feature, int service, int unused_dx, int unused_cx);
#pragma aux query_ega_memory_configuration = "push bp" "int 10h" "pop bp" parm [ebx] [eax] [edx] [ecx] value [bx] modify exact [eax ebx ecx edx];

static short _EGAInit(short mode)
{
    int pages;

    if (_SetMode(mode) == mode) {
        if (mode == 0xd)
            set_graphics_layout(320, 4, 16, 200, 8, _EgaSeg, _EgaOff, 0x200, 1);
        else if (mode == 0xe)
            set_graphics_layout(640, 4, 16, 200, 4, _EgaSeg, _EgaOff, 0x400, 1);
        else if (mode == 0xf)
            set_graphics_layout(640, 2, 4, 350, 2, _EgaSeg, _EgaOff, 0x800, 1);
        else
            set_graphics_layout(640, 4, 16, 350, 2, _EgaSeg, _EgaOff, 0x800, 1);

        /* On a 64 KiB EGA, halve the number of planes in the 350-line modes. */
        if (!(query_ega_memory_configuration(0x10, 0x1200, 0, 0) & 0xff)) {
            pages = _ConfigBuffer.video.pages / 4;
            if (pages < 1)
                pages = 1;
            _ConfigBuffer.video.pages = pages;
            if (mode == 0xf || mode == 0x10) {
                _ConfigBuffer.device = &_GrEGA_EO;
                _ConfigBuffer.video.colors = 4;
                _ConfigBuffer.video.bits = 2;
            }
        }
        outpw(sequencer_in_edx(0x3c4), 0xf02);
        return 1;
    }
    return 0;
}

static void _NoOp(void)
{
}

/* Keep the controller port in EDX across each sequence of writes. */
extern unsigned vga_port(unsigned);
#pragma aux vga_port = "" parm [edx] value [edx] modify exact [];

#define VGA_GRAPHICS_CONTROLLER_PORT 0x3ce

/* Watcom shares the controller writes after the mode is selected. */
#define DEFINE_BEGIN_PLANAR_DRAWING(name, mode)                           \
void name(void)                                                           \
{                                                                         \
    unsigned port = vga_port(VGA_GRAPHICS_CONTROLLER_PORT);               \
    outpw(port, mode);                                                    \
    outpw(port, ((unsigned)ActnTab[_PlotAct] << 8) + 3);                  \
}

DEFINE_BEGIN_PLANAR_DRAWING(_EGASet, 0x0205)
DEFINE_BEGIN_PLANAR_DRAWING(_EGASetEO, 0x1205)

#undef DEFINE_BEGIN_PLANAR_DRAWING

#define DEFINE_END_PLANAR_DRAWING(name, mode)                             \
void name(void)                                                           \
{                                                                         \
    unsigned port = vga_port(VGA_GRAPHICS_CONTROLLER_PORT);               \
    outpw(port, mode);                                                    \
    outpw(port, 0xff08);                                                  \
    outpw(port, 0x0f07);                                                  \
    outpw(port, 0x0003);                                                  \
}

DEFINE_END_PLANAR_DRAWING(_EGAReset, 0x0005)
static DEFINE_END_PLANAR_DRAWING(_EGAResetEO, 0x1005)

#undef DEFINE_END_PLANAR_DRAWING

extern short planar_x_in_si(short x);
#pragma aux planar_x_in_si = "" parm [si] value [si] modify exact [];
extern int planar_offset_in_eax(int offset);
#pragma aux planar_offset_in_eax = "" parm [eax] value [eax] modify exact [];
extern int planar_column_in_ecx(int x);
#pragma aux planar_column_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern short load_selector_in_dx(short selector);
#pragma aux load_selector_in_dx = "" parm [dx] value [dx] modify exact [];
/* Reserve DX for the selector load following the mask initialization. */
extern int mask_in_eax(int mask);
#pragma aux mask_in_eax = "" parm [eax] value [eax] modify exact [edx];
extern unsigned long address_ready(unsigned long address);
#pragma aux address_ready = "" parm [eax] value [eax] modify exact [];

/* This mode wraps the pixel offset at 16 bits. */
extern int truncated_offset_in_eax(unsigned short offset);
#pragma aux truncated_offset_in_eax = "" parm [eax] value [eax] modify exact [];

/* Watcom shares the common tail between these two entry points. */
#define DEFINE_PLANAR_PIXEL_ADDRESS(name, scanline_bytes)                 \
void name(short x, short y, short color)                                  \
{                                                                         \
    int offset, column;                                                   \
    short bit;                                                            \
    unsigned long address;                                                \
    unsigned short selector;                                              \
    int mask;                                                             \
                                                                          \
    x = planar_x_in_si(x);                                                \
    offset = planar_offset_in_eax(planar_column_in_ecx(y) * (scanline_bytes));\
    column = x >> 3;                                                      \
    offset = planar_offset_in_eax(offset + column);                       \
    *(volatile unsigned short *)&_Screen.color = color;                   \
    offset = truncated_offset_in_eax(offset);                             \
    bit = x & 7;                                                          \
    address = offset + _ConfigBuffer.current_offset;                      \
    column = bit;                                                         \
    *(volatile unsigned long *)&_Screen.address = address_ready(address); \
    mask = mask_in_eax(0x80);                                             \
    selector = load_selector_in_dx(*(volatile unsigned short *)&_ConfigBuffer.current_selector);\
    mask >>= column;                                                      \
    _Screen.selector = selector;                                          \
    mask <<= 8;                                                           \
    _Screen.bit = bit;                                                    \
    _Screen.mask = mask;                                                  \
}

static DEFINE_PLANAR_PIXEL_ADDRESS(_EGASetup40, 40)
DEFINE_PLANAR_PIXEL_ADDRESS(_EGASetup80, 80)

#undef DEFINE_PLANAR_PIXEL_ADDRESS

extern unsigned short mapped_in_ax(unsigned short color);
#pragma aux mapped_in_ax = "" parm [ax] value [ax] modify exact [];

static void _EGASetupMono(short x, short y, short color)
{
    int offset, row, count, color_index;
    short column;
    short bit;
    unsigned long address;
    unsigned short selector, mapped;
    int mask;

    column = planar_x_in_si(x);
    row = planar_column_in_ecx(planar_column_in_ecx(y) * 80);
    offset = planar_offset_in_eax(x) >> 3;
    offset = truncated_offset_in_eax(offset + row);
    bit = column & 7;
    address = offset + _ConfigBuffer.current_offset;
    count = bit;
    _Screen.address = address_ready(address);
    mask = (0x80 >> count) << 8;
    selector = load_selector_in_dx(*(volatile unsigned short *)&_ConfigBuffer.current_selector);
    _Screen.mask = mask;
    color_index = planar_offset_in_eax(color);
    /* Publish the bit offset before reading the plane color map. */
    *(volatile unsigned short *)&_Screen.bit = bit;
    mapped = mapped_in_ax(MonoTab[color_index]);
    _Screen.selector = selector;
    _Screen.color = mapped;
}

extern void _EGAMoveUpLo(void);
extern void _EGAMoveLeft(void);
extern void _EGAMoveDownLo(void);
extern void _EGAMoveRight(void);
extern void _EGARep(void);
extern void _EGAGetDot(void);
extern void _EGAZap(void);
extern void _EGAFill(void);
extern void _EGAPixCopy(void);
extern void _EGAReadRow(void);
extern void _EGAScanLeft(void);
extern void _EGAScanRight(void);
extern void _EGAMoveUpHi(void);
extern void _EGAMoveDownHi(void);
extern void _EGAGetDotMono(void);
extern void _EGAZapMono(void);
extern void _EGAFillMono(void);
extern void _EGAPixCopyMono(void);
extern void _EGAReadRowMono(void);
extern void _EGAScanLeftMono(void);
extern void _EGAScanRightMono(void);
extern void _EGAGetDotEO(void);
extern void _EGAZapEO(void);
extern void _EGAFillEO(void);
extern void _EGAPixCopyEO(void);
extern void _EGAReadRowEO(void);
extern void _EGAScanLeftEO(void);
extern void _EGAScanRightEO(void);

GraphicsDevice _GrEGA_13 = {
    _EGAInit, _NoOp, _EGASet, _EGAReset,
    _EGASetup40, _EGAMoveUpLo, _EGAMoveLeft, _EGAMoveDownLo,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

GraphicsDevice _GrEGA_14 = {
    _EGAInit, _NoOp, _EGASet, _EGAReset,
    _EGASetup80, _EGAMoveUpHi, _EGAMoveLeft, _EGAMoveDownHi,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

GraphicsDevice _GrEGA_15 = {
    _EGAInit, _NoOp, _EGASet, _EGAReset,
    _EGASetupMono, _EGAMoveUpHi, _EGAMoveLeft, _EGAMoveDownHi,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDotMono, _EGAZapMono, _EGAFillMono,
    _EGAPixCopyMono, _EGAReadRowMono, _EGAScanLeftMono, _EGAScanRightMono,
};

GraphicsDevice _GrEGA_16 = {
    _EGAInit, _NoOp, _EGASet, _EGAReset,
    _EGASetup80, _EGAMoveUpHi, _EGAMoveLeft, _EGAMoveDownHi,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

/* The low-memory path switches devices after init. Its first entry
 * is never called and shares the no-op shutdown address. */
GraphicsDevice _GrEGA_EO = {
    (short (*)(short))_NoOp, _NoOp, _EGASetEO, _EGAResetEO,
    _EGASetupMono, _EGAMoveUpHi, _EGAMoveLeft, _EGAMoveDownHi,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDotEO, _EGAZapEO, _EGAFillEO,
    _EGAPixCopyEO, _EGAReadRowEO, _EGAScanLeftEO, _EGAScanRightEO,
};
