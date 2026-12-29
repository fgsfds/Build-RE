/* Draw a text cell or render a glyph with the active GRAPH device. */
typedef unsigned char Byte;
typedef Byte __far *VideoPtr;
typedef void Setup(int, int, int);
typedef void Fill(VideoPtr, int, int, int, int);
#pragma aux Fill parm reverse [edx] [ecx] [ebx] [eax] [es edi] modify exact [es edi eax ebx ecx edx];

typedef struct {
    unsigned reserved[4];
    Setup *setup;
    unsigned drawing[10];
    Fill *fill;
} Device;
typedef struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
    Device *device;
} Configuration;

extern Configuration _ConfigBuffer;
extern Byte _GrMode, _CharAttr;
extern unsigned _MonoOff, _CgaOff, _BiosOff;
extern unsigned short _MonoSeg, _CgaSeg, _BiosSeg;
extern short _CurrActivePage;
extern Byte _8x8BitMap[], _HercFont[][14];
extern struct { VideoPtr mem; short color, mask, shift; } _Screen;
/* Only AX of the register return is kept in saved. */
extern int _setplotaction(short);
extern void _GrClear(short, short, short, short);
extern void _StartDevice(void), _ResetDevice(void);

#define VIDEO_PTR(seg, off) ((VideoPtr)((__segment)(seg) :> (Byte *)(off)))

/* These declarations keep the GRAPH register assignments without
   emitting instructions. Only the low word of the column is consumed. */
extern short row_in_di(short);
#pragma aux row_in_di = parm nomemory [di] value [di] modify exact nomemory [];
extern VideoPtr text_page(VideoPtr);
#pragma aux text_page = parm nomemory [dx eax] value [dx eax] modify exact nomemory [];

extern int page_in_ecx(int);
#pragma aux page_in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [esi];
extern int columns_in_esi(int);
#pragma aux columns_in_esi = parm nomemory [esi] value [esi] modify exact nomemory [];
extern int row_in_ecx(int);
#pragma aux row_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned column_in_edx(short);
#pragma aux column_in_edx = parm nomemory [dx] value [edx] modify exact nomemory [];

void _PutChar(short row, short column, short character)
{
    VideoPtr page;
    short __far *cell;
    Device *dev;
    short color, saved;
    int columns, offset, bits;
    short space, x, y, cell_height;
    /* Watcom spills this group together across device calls. */
    struct {
        int page_size;
        Fill *paint;
        Byte *glyph;
        int rows;
        unsigned column;
        int line;
    } cell_info;

    row = row_in_di(row);
    cell_info.column = column_in_edx(column);
    if (!_GrMode) {
        if (_ConfigBuffer.mode == 7)
            page = VIDEO_PTR(_MonoSeg, _MonoOff);
        else
            page = VIDEO_PTR(_CgaSeg, _CgaOff);
        /* The BIOS supplies the active page size in bytes. */
        cell_info.page_size = *(short __far *)VIDEO_PTR(_BiosSeg,
            page_in_ecx(_BiosOff) + 0x4c);
        offset = page_in_ecx(page_in_ecx(_CurrActivePage) * cell_info.page_size);
        columns = columns_in_esi(_ConfigBuffer.columns);
        page += offset;
        cell = (short __far *)text_page(page);
        columns *= row_in_ecx(row);
        cell += columns + (short)cell_info.column;
        *cell = (_CharAttr << 8) + character;
        return;
    }

    cell_height = _ConfigBuffer.height / _ConfigBuffer.rows;
    if (cell_height < 14) {
        cell_info.rows = 8;
        cell_info.glyph = _8x8BitMap + character * 8;
    } else {
        cell_info.rows = 14;
        cell_info.glyph = _HercFont[character];
    }
    x = cell_info.column * 8;
    y = row * cell_height;
    space = cell_height - cell_info.rows;
    if (space > 0)
        y += space / 2;

    if ((_CharAttr & 0x80) && _ConfigBuffer.colors != 256)
        saved = _setplotaction(4);
    else
        _GrClear(x, y, x + 7, y + cell_height - 1);

    _StartDevice();
    dev = _ConfigBuffer.device;
    cell_info.paint = dev->fill;
    color = _CharAttr & (_ConfigBuffer.colors - 1);
    /* Repeat the outside glyph rows in ten- and sixteen-line cells. */
    if (space == 2) {
        dev->setup(x, y - 1, color);
        bits = *cell_info.glyph;
        cell_info.paint(_Screen.mem, color, bits, 8, 0);
    }
    for (cell_info.line = 0; (short)cell_info.line < (short)cell_info.rows; ) {
        ++cell_info.line;
        dev->setup(x, y++, color);
        bits = *cell_info.glyph++;
        cell_info.paint(_Screen.mem, color, bits, 8, 0);
    }
    if (space == 2) {
        dev->setup(x, y, color);
        bits = cell_info.glyph[-1];
        cell_info.paint(_Screen.mem, color, bits, 8, 0);
    }
    _ResetDevice();
    if ((_CharAttr & 0x80) && _ConfigBuffer.colors != 256)
        _setplotaction(saved);
}
