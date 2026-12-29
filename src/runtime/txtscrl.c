/* Scroll the active window by character rows. GRAPH handles text video
   pages directly and uses one temporary raster row in graphics modes. */
typedef unsigned char Byte;
typedef Byte __far *VideoPtr;
typedef struct RowDevice Device;
typedef struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
    Device *device;
} Configuration;

extern Configuration _ConfigBuffer;
extern Byte _GrMode;
/* Read the video base before the matching selector, including on 9.5b. */
extern volatile unsigned _MonoOff, _CgaOff;
extern unsigned _BiosOff;
extern unsigned short _MonoSeg, _CgaSeg, _BiosSeg;
extern short _CurrActivePage;
extern void __far *_fmemcpy(void __far *, const void __far *, unsigned);
#pragma intrinsic(_fmemcpy)

/* Register constraints below emit no instructions. */
extern int page_edx(int);
#pragma aux page_edx = parm [edx] value [edx] modify exact [];
#define VIDEO_PTR(seg, off) ((VideoPtr)((__segment)(seg) :> (Byte *)(off)))
extern struct { VideoPtr mem; short color, mask, shift; } _Screen;
extern short _ErrorStatus;
extern int _RowLen(short);
extern unsigned _GetStackLow(void);
#pragma aux _GetStackLow modify exact [eax ebx ecx];
extern int _setplotaction(short);
extern void _StartDevice(void), _ResetDevice(void);
extern unsigned long stack_top(void);
#pragma aux stack_top = value [esp] modify exact [];
extern unsigned long in_eax(unsigned long);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];

typedef void Setup(int, int, int);
#pragma aux Setup parm [eax] [edx] [ebx] modify exact [eax edx ebx];
typedef void Capture(VideoPtr, VideoPtr, int, int, int);
#pragma aux Capture parm caller [es edi] [si eax] [edx] [ebx] [ecx] modify exact [eax edx ebx ecx esi edi es];
/* Both compilers pass the same registers to the device. Each scheduler
   needs a different argument order to prepare the far pointers. */
#ifdef FATE_WATCOM95
typedef void Draw(int, int, int, VideoPtr, VideoPtr);
#pragma aux Draw parm reverse [si eax] [es edi] [edx] [ebx] [ecx] modify exact [eax edx ebx ecx esi edi es];
#else
typedef void Draw(int, VideoPtr, VideoPtr, int, int);
#pragma aux Draw parm reverse [ecx] [ebx] [si eax] [es edi] [edx] modify exact [eax edx ebx ecx esi edi es];
#endif
struct RowDevice {
    unsigned reserved[4];
    Setup *setup;
    unsigned reserved1[11];
    Draw *draw;
    Capture *capture;
};

extern short _Tx_Row_Max, _Tx_Row_Min, _Tx_Col_Max, _Tx_Col_Min;
static void TxtShift(int, int, int, int, int, int);
static void GrShift(int, int, int, int, int, int);
extern void _TxtClear(short, short, short, short);
extern void _GrClear(short, short, short, short);

/* Row arithmetic uses the low words of the register arguments. */
extern short rows_dx(short);
#pragma aux rows_dx = parm nomemory [dx] value [dx] modify exact nomemory [];
extern short last_ax(short);
#pragma aux last_ax = parm nomemory [ax] value [ax] modify exact nomemory [];

extern short bottom_dx(short);
#pragma aux bottom_dx = parm [dx] value [dx] modify exact [ebx];

void _ScrollWindow(short direction, short count)
{
    short rows;

    if (!_GrMode) {
        rows = rows_dx(_Tx_Row_Max - _Tx_Row_Min + 1);
        if (count) {
            if (direction == 2)
                TxtShift(_Tx_Row_Max - count, _Tx_Row_Max, -1, rows - count, _Tx_Col_Min, _Tx_Col_Max);
            else
                TxtShift(_Tx_Row_Min + count, _Tx_Row_Min, 1, rows - count, _Tx_Col_Min, _Tx_Col_Max);
        }
        if (direction == 2) {
#ifdef FATE_WATCOM95
            short end = _Tx_Row_Min;
            end += count;
#else
            short end = _Tx_Row_Min + count;
#endif
            _TxtClear(_Tx_Row_Min, _Tx_Col_Min, end - 1, _Tx_Col_Max);
        } else {
            _TxtClear(_Tx_Row_Max - (count - 1), _Tx_Col_Min, _Tx_Row_Max, _Tx_Col_Max);
        }
    } else {
        int height, width;
        short top, bottom, left, right;

        height = _ConfigBuffer.height / _ConfigBuffer.rows;
        width = _ConfigBuffer.width / _ConfigBuffer.columns;
        count *= height;
        top = _Tx_Row_Min * height;
        bottom = bottom_dx(_Tx_Row_Max * height + height) - 1;
        left = _Tx_Col_Min * width;
        right = _Tx_Col_Max * width + width - 1;
        rows = rows_dx(bottom - top) + 1;
        if (count) {
            if (direction == 2)
                GrShift(bottom - count, bottom, -1, rows - count, left, right);
            else
                GrShift(top + count, top, 1, rows - count, left, right);
        }
        if (direction == 2)
            _GrClear(left, top, right, last_ax(top) + count - 1);
        else
            _GrClear(left, bottom - (count - 1), right, bottom);
    }
}

/* LEAVE releases the row buffer. The 9.5b scheduler stores ESP directly
   in frame.buffer. The 10.5 assignment would use a temporary register. */
#ifdef FATE_WATCOM95
extern Byte *reserve_row(unsigned);
#pragma aux reserve_row = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];
#else
extern void reserve_row(unsigned);
#pragma aux reserve_row = "sub esp,eax" "mov [ebp-36],esp" parm [eax] modify exact [esp];
#endif

/* Watcom passes promoted arguments and keeps the counters in short slots. */
static void GrShift(source, destination, step, count, first_column, last_column)
short source, destination, step, count, first_column, last_column;
{
    short width;
#ifdef FATE_WATCOM95
    short previous, bytes, pixels;
    Draw *draw;
#else
    Draw *draw;
    short previous, pixels, bytes;
#endif
    struct {
        Capture *capture;
        Byte *buffer;
        Device *dev;
    } frame;

    width = last_column - first_column + 1;
    bytes = (_RowLen(width) + 3) & ~3;
    if (in_eax(stack_top()) - _GetStackLow() - bytes <= 0x100) {
        _ErrorStatus = -5;
        return;
    }

#ifdef FATE_WATCOM95
    frame.buffer = reserve_row((in_eax(bytes) + 3) & ~3);
#else
    reserve_row((in_eax(bytes) + 3) & ~3);
#endif
    previous = _setplotaction(3);
    _StartDevice();
    frame.dev = _ConfigBuffer.device;
    frame.capture = frame.dev->capture;
    draw = frame.dev->draw;
    pixels = bytes / _ConfigBuffer.bits;

    while (count) {
        frame.dev->setup(first_column, source, 0);
        frame.capture(frame.buffer, _Screen.mem, _Screen.shift, 0, (short)width);
        frame.dev->setup(first_column, destination, 0);
#ifdef FATE_WATCOM95
        draw((short)width, pixels, _Screen.shift << 8, _Screen.mem, frame.buffer);
#else
        draw(_Screen.shift << 8, _Screen.mem, frame.buffer, pixels, (short)width);
#endif
        --count;
        source += step;
        destination += step;
    }
    _ResetDevice();
    _setplotaction((short)previous);
}

#ifdef FATE_WATCOM95
extern unsigned short selector_cx(unsigned short);
#pragma aux selector_cx = parm nomemory [cx] value [cx] modify exact nomemory [];
extern int line_ebx(int);
#pragma aux line_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];
#else
#define selector_cx(seg) (seg)
#define line_ebx(line) ((long)(line))
#endif

typedef struct {
    unsigned long source_offset;
    int destination, row_bytes;
} TextFrame;

static void TxtShift(int source, int destination, int step, int count,
                     int first_column, int last_column)
{
    int remaining;
    TextFrame row;
#ifdef FATE_WATCOM95
    short stride;
    unsigned short dest_segment, source_segment;
#else
    unsigned short dest_segment, source_segment;
    short stride;
#endif
    unsigned long base, destination_offset;
    unsigned short selector;
    VideoPtr bios;
    int page_bytes;
    unsigned columns;

    row.destination = destination;
    stride = step;
    remaining = count;
    if (_ConfigBuffer.mode == 7) {
        base = _MonoOff;
        selector = selector_cx(_MonoSeg);
    } else {
        base = _CgaOff;
        selector = selector_cx(_CgaSeg);
    }
    /* The BIOS page size is in bytes. */
    bios = VIDEO_PTR(_BiosSeg, _BiosOff + 0x4c);
    page_bytes = page_edx(*(short __far *)bios);
    base += (long)_CurrActivePage * page_bytes;
    row.source_offset = base + (line_ebx((short)source) * _ConfigBuffer.columns + (short)first_column) * 2;
    destination_offset = base + ((long)(short)row.destination * _ConfigBuffer.columns + (short)first_column) * 2;
    stride *= _ConfigBuffer.columns;
    /* The far copy takes separate segment registers for each pointer. */
    source_segment = selector;
    dest_segment = selector;
    columns = last_column - first_column + 1;
    row.row_bytes = columns << 1;

    while ((unsigned short)remaining) {
        void __far *dst = VIDEO_PTR(dest_segment, destination_offset);
        const void __far *src = VIDEO_PTR(source_segment, row.source_offset);
        _fmemcpy(dst, src, (unsigned)(short)row.row_bytes);
        --remaining;
        row.source_offset += (long)stride * 2;
        destination_offset += (long)stride * 2;
    }
}
