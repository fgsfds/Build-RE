/* GRAPH Hercules driver. Four interleaved 8 KiB banks, 90 bytes per row. */
#include "grdev.h"
#include "pixregs.h"

extern unsigned short _BiosSeg;
extern unsigned long _BiosOff, _MonoOff;
extern short _MonoSeg;
extern short _SysMonType(void);
#pragma aux _SysMonType modify exact [eax];

static unsigned char GTable[] = {
    0x35, 0x2d, 0x2e, 0x07, 0x5b, 0x02, 0x58, 0x58, 0x02, 0x03, 0, 0
};

static void GraphicsMode(void);
#pragma aux GraphicsMode modify exact [eax];

extern int hercules_crtc_port(int port);
#pragma aux hercules_crtc_port = "" parm [edx] value [edx] modify exact [];
/* Clear the entire 32 KiB monochrome aperture through its selector.
 * The BIOS offsets on either side of the fill share EAX. */
extern void __far *_fmemset(void __far *, int, unsigned);
#pragma intrinsic(_fmemset)
extern unsigned long bios_in_eax(unsigned long);
#pragma aux bios_in_eax = "" parm [eax] value [eax] modify exact [];

extern unsigned outp(unsigned, unsigned);
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outp, outpw)

extern short crtc_index_in_di(short index);
#pragma aux crtc_index_in_di = parm [di] value [di] modify exact [];
extern unsigned char mode_byte(unsigned char value, unsigned port);
#pragma aux mode_byte = parm [al] [edx] value [al] modify exact [];

/* Save the BIOS selector in FS at the column write. The last-row
 * store uses that copy while ES remains available for the cursor. */
extern unsigned char __far *bios_byte_in_es(unsigned long);
#pragma aux bios_byte_in_es = parm [edx] value [es edx] modify exact [es];
extern void save_bios_selector(unsigned char __far *address);
#pragma aux save_bios_selector = parm [fs edx] modify exact [fs];
extern unsigned char __far *hercules_last_row(unsigned char __far *address);
#pragma aux hercules_last_row = "" parm [es edx] value [fs edx] modify exact [];
extern unsigned short __far *bios_cursor(unsigned long);
#pragma aux bios_cursor = parm [eax] value [es eax] modify exact [];
extern unsigned char __far *bios_mode_address(unsigned char __far *);
#pragma aux bios_mode_address = parm [es edx] value [es edx] modify exact [];

static void GraphicsMode(void)
{
    unsigned long address;
    unsigned short selector;
    __segment bios_segment;
    short index;
    unsigned char __far *equipment;
    unsigned char __far *frame;

    equipment = (unsigned char __far *)((__segment)_BiosSeg :> (unsigned char *)(bios_in_eax(_BiosOff) + 0x10));
    /* Select the monochrome aperture and blank the display during setup. */
    *equipment |= 0x30;
    outp(0x3bf, 1);
    index = 0;
    outp(0x3b8, mode_byte(2, 0x3b8));

    do {
        int command = index + ((int)GTable[index] << 8);
        int port = hercules_crtc_port(0x3b4);
        index = crtc_index_in_di(index + 1);
        outpw(port, command);
    } while (index < 12);

    address = _MonoOff;
    selector = _MonoSeg;
    frame = (unsigned char __far *)((__segment)selector :> (unsigned char *)address);
    _fmemset(frame, 0, 0x8000);
    outp(hercules_crtc_port(0x3b8), 10);

    /* BIOS mode, columns, last row and cursor position. */
    address = bios_in_eax(_BiosOff);
    bios_segment = (__segment)_BiosSeg;
    *bios_mode_address((unsigned char __far *)(bios_segment :>
                      (unsigned char *)(address + 0x49))) = 0x0b;
    save_bios_selector(bios_byte_in_es(address + 0x4a));
    *bios_byte_in_es(address + 0x4a) = 90;
    *hercules_last_row(bios_byte_in_es(address + 0x84)) = 24;
    *bios_cursor(address + 0x50) = 0;
}

/* Register-only constraints keep the primary code and the signed
 * adapter pair live while extracting the secondary code. */
extern short primary_in_dx(short code);
#pragma aux primary_in_dx = "" parm [dx] value [dx] modify exact [];

static short _HercInit(short mode)
{
    short adapters, primary, secondary;

    (void)mode;
    adapters = _SysMonType();
    primary = primary_in_dx(adapters);
    secondary = adapters >> 8;
    primary &= 0xff;
    if ((primary >= 13 && primary <= 15) ||
        (secondary >= 13 && secondary <= 15)) {
        GraphicsMode();
        set_graphics_layout(720, 1, 2, 350, 1, _MonoSeg, _MonoOff, 0, 2);
        return 1;
    }
    return 0;
}

static void _NoOp(void)
{
}

extern short planar_x_in_si(short x);
#pragma aux planar_x_in_si = "" parm [si] value [si] modify exact [];

extern short save_hercules_row(short row);
#pragma aux save_hercules_row = "" parm [cx] value [cx] modify exact [];
/* The low two row bits choose one of four interleaved 8 KiB banks. */
extern unsigned short low_row_word(unsigned count, short row);
#pragma aux low_row_word = parm [ecx] [ax] value [ax] modify exact [];
extern short masked_hercules_row(unsigned short);
#pragma aux masked_hercules_row = "ror ax,cl" parm [ax] value [ax] modify exact [eax];

static void _HercSetup(short x, short y, short color)
{
    int row, bank, column;
    short saved_x, saved_y;
    unsigned short selector, bit;
    unsigned long address;
    unsigned char count, color_count;
    unsigned mask;

    saved_x = planar_x_in_si(x);
    saved_y = save_hercules_row(y);
    row = byte_offset_in_edx((coordinate_in_eax(y) >> 2) * 90);
    /* Rotating the two bank bits right by three places them in bits 13 and 14. */
    {
        PixelWord bank_bits;
        bank_bits.word = low_row_word(3, saved_y);
        bank_bits.byte[0] &= 3;
        bank_bits.byte[1] = 0;
        bank = masked_hercules_row(bank_bits.word);
    }
    row = byte_offset_in_edx(row + bank);
    column = coordinate_in_eax(saved_x);
    bit = saved_x & 7;
    column >>= 3;
    _Screen.bit = bit;
    address = bank_address_in_eax(row + column);
    selector = load_selector_in_dx(_ConfigBuffer.current_selector);
    address = offset_to_eax(address);
    *(volatile unsigned short *)&_Screen.selector = selector;
    address = bank_address_in_eax(address + _ConfigBuffer.current_offset);
    count = count_in_dl(*(volatile unsigned char *)&_Screen.bit);
    /* Publish the address before incrementing the rotation count. */
    *(volatile unsigned long *)&_Screen.address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfe, count));
    mask = bank_address_in_eax((mask << 8) | 1);
    color_count = color_count_in_cl(count);
    _Screen.mask = mask;
    _Screen.color = rotate_vga_byte(color, color_count);
}

extern void _HercMoveUp(void);
extern void _Move1Left(void);
extern void _HercMoveDown(void);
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

GraphicsDevice _GrHGC_11 = {
    _HercInit, _NoOp, _NoOp, _NoOp,
    _HercSetup, _HercMoveUp, _Move1Left, _HercMoveDown,
    _Move1Right, _CoRep, _CoXor, _CoAnd,
    _CoOr, _Get1Dot, _Pix1Zap, _Pix1Fill,
    _Pix1Copy, _Pix1Read, _CGAScanLeft, _CGAScan1Right,
};
