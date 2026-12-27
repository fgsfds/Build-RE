/* GRAPH.LIB grsvgar. The five public device descriptors share the
 * selector, bank callbacks and pixel setup functions in this module. */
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

static short SuperVGASetMode(short adapter, short mode)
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

extern void adapter_dx(short);
#pragma aux adapter_dx = parm nomemory [dx] modify exact nomemory [];

extern short banked_probe(void);
#pragma aux banked_probe "_SuperVGAType_" modify exact [eax];
extern void banked_apply(short bits, short colors, short height, short width,
                         int pages, int selector, unsigned long offset, int stride, int flags);
#pragma aux banked_apply "_GrInit_" parm routine [ecx] [ebx] [edx] [eax] modify exact [eax edx ebx ecx];

/* Each non-VESA adapter maps requests 0x100 through 0x105 to BIOS modes.
 * A zero entry denotes an unsupported mode. */
static short _SuperVGAModes[11][6] = {
    { 0x66, 0x67, 0x62, 0x69, 0x65, 0x6a },
    { 0x5e, 0x5f, 0x58, 0x5c, 0x5d, 0 },
    { 0x61, 0x62, 0x54, 0x63, 0x55, 0x64 },
    { 0, 0x2e, 0x29, 0x30, 0x37, 0 },
    { 0x2f, 0x2e, 0x29, 0x30, 0x37, 0x38 },
    { 0, 0x53, 0x52, 0x54, 0x56, 0x59 },
    { 0x5c, 0x5d, 0x5b, 0x5e, 0x5f, 0x62 },
    { 0x78, 0x79, 0x6a, 0x7c, 0x72, 0x7e },
    { 0x7e, 0x5c, 0x79, 0x5e, 0x5f, 0 },
    { 0, 0x101, 0x102, 0x103, 0x104, 0x105 },
    { 0, 0x5f, 0x58, 0x5c, 0x5d, 0x60 }
};

typedef void (*BankSelector)(short);
#pragma aux BankSelector modify exact [eax];
extern void _PageVESA(short bank);
extern void _PageVideo7(short bank);
extern void _PageParadise(short bank);
extern void _PageATI(short bank);
extern void _PageTseng3(short bank);
extern void _PageTseng4(short bank);
extern void _PageOak(short bank);
extern void _PageTrident(short bank);
extern void _PageChips(short bank);
extern void _PageGenoa(short bank);
extern void _PageS3(short bank);
extern void _PageCirrus(short bank);
static BankSelector _VGAPageFunc[] = {
    _PageVESA, _PageVideo7, _PageParadise, _PageATI,
    _PageTseng3, _PageTseng4, _PageOak, _PageTrident,
    _PageChips, _PageGenoa, _PageS3, _PageCirrus,
};
extern BankSelector _SetVGAPage;
extern unsigned long _EgaOff;
extern unsigned char _VGAPage;
extern short _EgaSeg;
typedef struct {
    short width, height, columns, rows, colors, bits, pages;
    short mode, adapter;
    unsigned char reserved[24];
    unsigned short selector;
    unsigned long offset;
} VideoConfig;
extern VideoConfig _ConfigBuffer;

static short _SuperVGAInit(short requested)
{
    short adapter;
    short mode;
    short result;
    unsigned short index;

    adapter = banked_probe();
    adapter_dx(adapter);
    if (!adapter)
        return 0;
    if (adapter == VESA)
        mode = requested;
    else
        mode = _SuperVGAModes[adapter - VIDEO_7][requested - 0x100];
    if (!mode)
        return 0;
    result = SuperVGASetMode(adapter, mode);
    if (!result)
        return 0;

    _SetVGAPage = _VGAPageFunc[adapter - VESA];
    _VGAPage = 0xff;

    index = (unsigned short)(requested - 0x100);
    switch (index) {
    case 0:
        banked_apply(8, 256, 400, 640, 1, _EgaSeg, _EgaOff, 0, 2);
        _ConfigBuffer.columns = 80;
        _ConfigBuffer.rows = 25;
        break;
    case 1:
        banked_apply(8, 256, 480, 640, 1, _EgaSeg, _EgaOff, 0, 2);
        _ConfigBuffer.columns = 80;
        _ConfigBuffer.rows = 30;
        break;
    case 2:
        banked_apply(4, 16, 600, 800, 1, _EgaSeg, _EgaOff, 0, 3);
        _ConfigBuffer.columns = 100;
        _ConfigBuffer.rows = 40;
        break;
    case 3:
        banked_apply(8, 256, 600, 800, 1, _EgaSeg, _EgaOff, 0, 2);
        _ConfigBuffer.columns = 100;
        _ConfigBuffer.rows = 40;
        break;
    case 4:
        banked_apply(4, 16, 768, 1024, 1, _EgaSeg, _EgaOff, 0, 3);
        _ConfigBuffer.columns = 128;
        _ConfigBuffer.rows = 50;
        break;
    case 5:
        banked_apply(8, 256, 768, 1024, 1, _EgaSeg, _EgaOff, 0, 2);
        _ConfigBuffer.columns = 128;
        _ConfigBuffer.rows = 50;
        break;
    }
    _ConfigBuffer.adapter = 7;
    _ConfigBuffer.mode = requested;
    return 1;
}

typedef struct {
    unsigned long address;
    unsigned short selector, color, mask, bit;
} Pixel;
extern Pixel _Screen;
extern int byte_offset_in_edx(int offset);
#pragma aux byte_offset_in_edx = parm [edx] value [edx] modify exact [];
extern void _EGAReset(void);
#pragma aux _EGAReset modify exact [eax];
static void _SetPage(int bank);

static void _SVGAReset(void);

static void _NoOp(void)
{
}

/* Both reset paths share the final call selecting page zero. */
static void _SVGAReset16(void)
{
    _EGAReset();
    _SVGAReset();
}

static void _SVGAReset(void)
{
    _SetPage(0);
}

static void _SetPage(int bank)
{
    BankSelector selector;

    selector = _SetVGAPage;
    selector((short)bank);
}

extern unsigned long address_in_edx(unsigned long address);
#pragma aux address_in_edx = "" parm [edx] value [edx] modify exact [];

extern short planar_x_in_si(short x);
#pragma aux planar_x_in_si = "" parm [si] value [si] modify exact [];
extern int planar_offset_in_eax(int offset);
#pragma aux planar_offset_in_eax = "" parm [eax] value [eax] modify exact [];
extern int planar_column_in_ecx(int x);
#pragma aux planar_column_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern short load_selector_in_dx(short selector);
#pragma aux load_selector_in_dx = "" parm [dx] value [dx] modify exact [];
/* Reserve EDX until the buffer selector is read. */
extern int mask_in_eax(int mask);
#pragma aux mask_in_eax = "" parm [eax] value [eax] modify exact [edx];
extern unsigned long address_ready(unsigned long address);
#pragma aux address_ready = "" parm [eax] value [eax] modify exact [];

static void _Setup100(short x, short y, short color)
{
    int offset, column;
    short bit;
    unsigned long address;
    unsigned short selector;
    int mask;

    x = planar_x_in_si(x);
    offset = planar_offset_in_eax(planar_column_in_ecx(y) * 100);
    column = x >> 3;
    _Screen.color = color;
    offset = planar_offset_in_eax(offset + column);
    bit = x & 7;
    address = offset + _ConfigBuffer.offset;
    column = bit;
    *(volatile unsigned long *)&_Screen.address = address_ready(address);
    mask = mask_in_eax(0x80);
    selector = load_selector_in_dx(*(volatile unsigned short *)&_ConfigBuffer.selector);
    mask >>= column;
    _Screen.selector = selector;
    mask <<= 8;
    _Screen.bit = bit;
    _Screen.mask = mask;
}

extern unsigned short word_in_cx(unsigned short);
#pragma aux word_in_cx = parm [cx] value [cx] modify exact [];
extern short x_in_ecx(short);
#pragma aux x_in_ecx = parm [cx] value [cx] modify exact [];
extern unsigned long bank_address_in_eax(unsigned long);
#pragma aux bank_address_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned short selector_in_ax(unsigned short);
#pragma aux selector_in_ax = parm [ax] value [ax] modify exact [];
extern int count_in_ecx(int);
#pragma aux count_in_ecx = parm [ecx] value [ecx] modify exact [];

/* BX retains the pixel color across the bank callback. */
extern short incoming_color(void);
#pragma aux incoming_color = value [bx] modify exact [];

static void _Setup128(short x, short y, short color)
{
    short column = x_in_ecx(x);
    int row = byte_offset_in_edx(y);
    unsigned long address = address_in_edx(((unsigned long)row << 7) + (x >> 3));
    unsigned long bank = bank_address_in_eax(address);
    /* Keep only x & 7 by masking CL here and clearing CH after the shift. */
    unsigned short bit = word_in_cx(column & ~0xf8);
    unsigned short selector;
    unsigned long mask;
    int count;

    bank = bank_address_in_eax(bank >> 16);
    bit = word_in_cx(bit & 0xff);
    bank = bank_address_in_eax((short)bank);
    address = address_in_edx(address & 0xffff);
    _SetPage(bank);
    selector = selector_in_ax(_ConfigBuffer.selector);
    _Screen.bit = bit;
    _Screen.selector = selector;
    count = count_in_ecx((short)bit);
    mask = bank_address_in_eax(0x80);
    _Screen.color = incoming_color();
    count = count_in_ecx(count);
    mask = bank_address_in_eax((long)mask >> count);
    address = address_in_edx(address + _ConfigBuffer.offset);
    mask = bank_address_in_eax(mask << 8);
    _Screen.address = address;
    _Screen.mask = mask;
}

/* Watcom shares the address and bank selection tail across these entry points. */
#define DEFINE_BANKED_BYTE_PIXEL_ADDRESS(name, scanline_bytes)                \
static void name(short x, short y, short color)                               \
{                                                                             \
    int row_offset;                                                           \
    unsigned long address, offset;                                            \
    unsigned short selector;                                                  \
    short bank;                                                               \
                                                                              \
    row_offset = (long)y * (scanline_bytes);                                  \
    address = address_in_edx(row_offset + x);                                 \
    bank = address >> 16;                                                     \
    offset = address & 0xffff;                                                \
    _SetPage(bank);                                                           \
    _Screen.bit = 0;                                                          \
    selector = _ConfigBuffer.selector;                                        \
    _Screen.color = color;                                                    \
    offset += _ConfigBuffer.offset;                                           \
    _Screen.selector = selector;                                              \
    _Screen.address = offset;                                                 \
}

DEFINE_BANKED_BYTE_PIXEL_ADDRESS(_Setup640, 640)
DEFINE_BANKED_BYTE_PIXEL_ADDRESS(_Setup800, 800)
DEFINE_BANKED_BYTE_PIXEL_ADDRESS(_Setup1024, 1024)

#undef DEFINE_BANKED_BYTE_PIXEL_ADDRESS

/* Callbacks in graphics driver dispatch order. */
typedef void (*Callback)(void);
extern void _MoveUp640(void);
extern void _MoveLeft256(void);
extern void _MoveDown640(void);
extern void _MoveRight256(void);
extern void _Rep19(void);
extern void _CoXor(void);
extern void _And19(void);
extern void _CoOr(void);
extern void _GetDot19(void);
extern void _Zap256(void);
extern void _Fill256(void);
extern void _PixCopy256(void);
extern void _PixRead256(void);
extern void _ScanLeft256(void);
extern void _ScanRight256(void);
extern void _EGASet(void);
extern void _MoveUp100(void);
extern void _EGAMoveLeft(void);
extern void _MoveDown100(void);
extern void _EGAMoveRight(void);
extern void _EGARep(void);
extern void _EGAGetDot(void);
extern void _EGAZap(void);
extern void _EGAFill(void);
extern void _EGAPixCopy(void);
extern void _EGAReadRow(void);
extern void _EGAScanLeft(void);
extern void _EGAScanRight(void);
extern void _MoveUp800(void);
extern void _MoveDown800(void);
extern void _MoveUp128(void);
extern void _MoveDown128(void);
extern void _MoveUp1024(void);
extern void _MoveLeft19(void);
extern void _MoveDown1024(void);
extern void _MoveRight19(void);
extern void _Zap19(void);
extern void _Fill19(void);
extern void _PixCopy19(void);
extern void _PixRead19(void);
extern void _ScanLeft19(void);
extern void _ScanRight19(void);

Callback _GrSVGA_100[20] = {
    (Callback)_SuperVGAInit, _NoOp, _NoOp, _SVGAReset,
    (Callback)_Setup640, _MoveUp640, _MoveLeft256, _MoveDown640,
    _MoveRight256, _Rep19, _CoXor, _And19,
    _CoOr, _GetDot19, _Zap256, _Fill256,
    _PixCopy256, _PixRead256, _ScanLeft256, _ScanRight256,
};

Callback _GrSVGA_102[20] = {
    (Callback)_SuperVGAInit, _NoOp, _EGASet, _EGAReset,
    (Callback)_Setup100, _MoveUp100, _EGAMoveLeft, _MoveDown100,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

Callback _GrSVGA_103[20] = {
    (Callback)_SuperVGAInit, _NoOp, _NoOp, _SVGAReset,
    (Callback)_Setup800, _MoveUp800, _MoveLeft256, _MoveDown800,
    _MoveRight256, _Rep19, _CoXor, _And19,
    _CoOr, _GetDot19, _Zap256, _Fill256,
    _PixCopy256, _PixRead256, _ScanLeft256, _ScanRight256,
};

Callback _GrSVGA_104[20] = {
    (Callback)_SuperVGAInit, _NoOp, _EGASet, _SVGAReset16,
    (Callback)_Setup128, _MoveUp128, _EGAMoveLeft, _MoveDown128,
    _EGAMoveRight, _EGARep, _EGARep, _EGARep,
    _EGARep, _EGAGetDot, _EGAZap, _EGAFill,
    _EGAPixCopy, _EGAReadRow, _EGAScanLeft, _EGAScanRight,
};

Callback _GrSVGA_105[20] = {
    (Callback)_SuperVGAInit, _NoOp, _NoOp, _SVGAReset,
    (Callback)_Setup1024, _MoveUp1024, _MoveLeft19, _MoveDown1024,
    _MoveRight19, _Rep19, _CoXor, _And19,
    _CoOr, _GetDot19, _Zap19, _Fill19,
    _PixCopy19, _PixRead19, _ScanLeft19, _ScanRight19,
};
