/* GRAPH.LIB grsvgar, including its twelve-entry switch table.
 * Only the BIOS interrupts are inline assembly. */
enum {
    VESA = 1, VIDEO_7, PARADISE, ATI, TSENG_3000, TSENG_4000,
    OAK, TRIDENT, CHIPS, GENOA, S3, CIRRUS
};

typedef unsigned char byte;
typedef struct {
    short segment;
    unsigned short *offset;
    unsigned short selector;
} DosBuffer;

extern byte _VGAGran;
/* The mode query inspects the low word of the real-mode result. */
extern short _RMAlloc(int, DosBuffer *);
#pragma aux _RMAlloc parm reverse [edx] [eax];
extern int _RMInterrupt(int, short, short, short, short, int, short);
#pragma aux _RMInterrupt parm [eax] [edx] [ebx] [ecx];
extern void _RMFree(DosBuffer *);

/* Empty constraints keep the Watcom register widths and lifetimes.
 * Reload ES for each read from the allocated far window. */
extern short in_ax(short);
#pragma aux in_ax = parm nomemory [ax] value [ax] modify exact nomemory [];
extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
extern short saved_mode(short);
#pragma aux saved_mode = parm nomemory [dx] value [dx] modify exact nomemory [];
extern int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern unsigned short use_selector(unsigned short);
#pragma aux use_selector = parm nomemory [di] value [di] modify exact nomemory [];
extern unsigned short *use_offset(unsigned short *);
#pragma aux use_offset = parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern unsigned short bank_word(unsigned short);
#pragma aux bank_word = parm nomemory [dx] value [dx] modify exact nomemory [es];
extern short use_index(short);
#pragma aux use_index = parm nomemory [cx] value [cx] modify exact nomemory [];

extern unsigned inp(unsigned);
extern unsigned outp(unsigned, unsigned);
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(inp, outp, outpw)

/* BIOS arguments use AX, DX, CX and BX, in that order. */
extern short video(short, short, short, short);
#pragma aux video = "push bp" "int 10h" "pop bp" \
    parm [ax] [dx] [cx] [bx] value [ax] modify exact [eax ebx ecx edx];

#define WINDOW(seg, ptr) ((unsigned short __far *)((__segment)(seg) :> (ptr)))
#define LOW_BYTE(v) (in_ax(v) & 0xff)
#define WRITE_BYTE(port, v) outp(port, in_eax(in_ax(v)))
#define MODE() LOW_BYTE(video(0xf00, 0, 0, 0) & ~0x80)

short set_extended_graphics_mode(short adapter, short mode)
{
    short value;
    short banks;
    unsigned short info[128];
    short index;
    int offset;
    unsigned short *window;
    unsigned short selector;
    DosBuffer block;

    switch (adapter) {
    case VESA:
        /* Query the window granularity, size and segment before setting the mode. */
        if (!_RMAlloc(256, &block))
            return 0;
        value = _RMInterrupt(0x10, 0x4f01, 0, mode, 0, block.segment, 0);
        if (value == 0x4f) {
            selector = use_selector(block.selector);
            window = use_offset(block.offset);
            index = 2;
            do {
                offset = in_eax(index);
                info[offset] = bank_word(WINDOW(selector, window)[offset]);
                index = use_index(index + 1);
            } while (index <= 4);
        }
        _RMFree(&block);
        if (value != 0x4f)
            return 0;
        if (info[3] != 64 || info[4] != 0xa000)
            return 0;
        if (video(0x4f02, 0, 0, mode) != 0x4f)
            return 0;
        banks = in_eax(64) / in_ecx(info[2]);
        _VGAGran = 0;
        while (banks > 1) {
            banks >>= 1;
            ++_VGAGran;
        }
        break;

    case VIDEO_7:
        video(0x6f05, 0, 0, mode);
        if (in_edx(video(0x6f04, 0, 0, 0) & 0xff) != mode)
            return 0;
        outpw(in_edx(0x3c4), 0xea06);
        if (mode == 0x66) {
            outp(in_edx(0x3c4), 0xff);
            value = inp(0x3c5);
            WRITE_BYTE(0x3c5, value | 0x10);
        }
        if (mode == 0x65)
            _VGAGran = 16;
        else
            _VGAGran = 255;
        break;

    case PARADISE:
        video(saved_mode(mode), 0, 0, 0);
        if (MODE() != mode)
            return 0;
        outpw(in_edx(0x3ce), 0x050f);
        break;

    case ATI:
        video(saved_mode(mode), 0, 0, 0);
        if (MODE() != mode)
            return 0;
        outp(in_edx(0x1ce), 0xbe);
        value = inp(0x1cf);
        value = LOW_BYTE(value & ~8);
        outpw(0x1ce, (value << 8) + 0xbe);
        break;

    case TSENG_3000:
    case TSENG_4000:
    case OAK:
    case GENOA:
        video(mode, 0, 0, 0);
        if (MODE() != mode)
            return 0;
        break;

    case S3:
        /* Retry in the alternate VBE mode range. */
        if (video(0x4f02, 0, 0, mode) != 0x4f &&
            video(0x4f02, 0, 0, mode + 0x100) != 0x4f)
            return 0;
        if (mode == 0x104)
            _VGAGran = 16;
        else
            _VGAGran = 255;
        break;

    case TRIDENT:
        video(saved_mode(mode), 0, 0, 0);
        if (MODE() != in_edx(mode))
            return 0;
        outp(in_edx(0x3c4), 0x0b);
        inp(0x3c5);
        outp(in_edx(0x3ce), 6);
        value = inp(0x3cf);
        WRITE_BYTE(0x3cf, LOW_BYTE(value & ~0x0c) | 4);
        break;

    case CHIPS:
        video(saved_mode(mode), 0, 0, 0);
        if (MODE() != in_edx(mode))
            return 0;
        outp(in_edx(0x46e8), 0x18);
        outp(in_edx(0x103), 0x80);
        outp(in_edx(0x46e8), 8);
        outp(in_edx(0x3d6), 0x0b);
        value = inp(0x3d7);
        WRITE_BYTE(0x3d7, value | 1);
        if (mode == 0x61 || mode == 0x72)
            _VGAGran = 4;
        else
            _VGAGran = 2;
        /* Fall through to the Cirrus mapping step, including its mode check. */
    case CIRRUS:
        video(mode, 0, 0, 0);
        if (MODE() != mode)
            return 0;
        outp(in_edx(0x3ce), 0x0b);
        value = inp(0x3cf);
        WRITE_BYTE(0x3cf, LOW_BYTE(value & ~1));
        break;
    }
    return 1;
}
