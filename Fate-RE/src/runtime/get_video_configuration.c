#include "grstate.h"

extern unsigned short _BiosSeg;
extern unsigned long _BiosOff;
extern unsigned char _GrMode, _StartUp;
extern short _CursorShape, _DefMode, _DefTextRows;
extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;

/* Adapter, monitor and memory classes indexed by BIOS display code. */
static short _AdapTab[] = {-1, 1, 2, 5, 5, 5, 0, 6, 6, 0, 4, 4, 4, 3, 3, 3, 7, 7};
static short _MonTab[] = {-1, 1, 2, 3, 2, 1, 0, 5, 6, 0, 2, 5, 6, 1, 1, 1, 5, 6};
static short _MemoryTab[] = {0, 16, 16, 64, 256, -1, 256, 256};

extern void _InitState(void);
#pragma aux _InitState modify exact [eax];

/* The small-model structure copy uses ES. Only EAX may change on return,
 * so Watcom saves the caller's page_paragraphs around the entire operation. */
VideoConfiguration *_getvideoconfig(VideoConfiguration *config);
#pragma aux _getvideoconfig modify exact [eax];

VideoConfiguration *_getvideoconfig(VideoConfiguration *config)
{
    _InitState();
    *config = _ConfigBuffer.video;
    return config;
}

/* Keep extracted display codes in AX and the EGA memory count in BX.
 * These register constraints do not emit instructions. */
extern short display_in_ax(short code);
#pragma aux display_in_ax = "" parm [ax] value [ax] modify exact [];
extern short memory_in_bx(short count);
#pragma aux memory_in_bx = "" parm [bx] value [bx] modify exact [];

extern short text_rows_bios(int service, int address, int screen, int control);
#pragma aux text_rows_bios = "push bp" "int 10h" "pop bp" parm [eax] [edx] [ecx] [ebx] value [ax] modify exact [eax ebx ecx edx];

/* The BIOS mode query returns the column count in AH. Discard the
 * no-clear bit in AL, then extract the mode from the low byte. */
#define current_bios_mode() (display_in_ax(text_rows_bios(0xf00, 0, 0, 0) & ~0x80) & 0xff)

extern short rounded_in_dx(short count);
#pragma aux rounded_in_dx = "" parm [dx] value [dx] modify exact [];
extern short block_count_in_cx(short count);
#pragma aux block_count_in_cx = "" parm [cx] value [cx] modify exact [];

void _CalcNumPages(void)
{
    short characters, padded, blocks, pages;
    unsigned short __far *page_size;
    characters = _ConfigBuffer.video.rows * _ConfigBuffer.video.columns;
    /* Clear the low nine bits in the original register order. */
    padded = rounded_in_dx(characters & 0xfeff) & 0xff00;
    if (padded < characters)
        padded += 0x200;
    page_size = (unsigned short __far *)((__segment)_BiosSeg :> (unsigned short *)(_BiosOff + 0x4c));
    *page_size = 2 * padded;
    if (_ConfigBuffer.video.memory == 0x40)
        blocks = 0x10;
    else
        blocks = 0x20;
    pages = block_count_in_cx(blocks) / (rounded_in_dx(padded) >> 9);
    if (pages > 8)
        pages = 8;
    _ConfigBuffer.video.pages = pages;
}

/* Keep the detected adapter class in DX through the memory lookup. */
extern short adapter_in_dx(short adapter);
#pragma aux adapter_in_dx = "" parm [dx] value [dx] modify exact [];
extern short _SysMonType(void);
#pragma aux _SysMonType modify exact [eax];
extern short query_ega_memory(int address, int screen, int control, int service);
#pragma aux query_ega_memory = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [bx] modify exact [eax ebx ecx edx];

void _GetState(void)
{
    unsigned char __far *bios_row_count;
    unsigned short __far *bios_columns;
    unsigned short __far *bios_cursor;
    short rows, adapter, display_class;
    _ConfigBuffer.video.width = 0;
    _ConfigBuffer.video.height = 0;
    _ConfigBuffer.video.bits = 0;
    _ConfigBuffer.flags = 0;

    bios_row_count = (unsigned char __far *)((__segment)_BiosSeg :> (unsigned char *)(_BiosOff + 0x84));
    rows = *bios_row_count + 1;
    if (rows == 1)
        rows = 25;
    _ConfigBuffer.video.rows = rows;
    bios_columns = (unsigned short __far *)((__segment)_BiosSeg :> (unsigned short *)(_BiosOff + 0x4a));
    _ConfigBuffer.video.columns = *bios_columns;
    _ConfigBuffer.video.colors = 0x20;
    _ConfigBuffer.video.mode = current_bios_mode();

    adapter = _SysMonType() & 0xff;
    display_class = adapter_in_dx(_AdapTab[adapter]);
    _ConfigBuffer.video.monitor = _MonTab[adapter];
    _ConfigBuffer.video.memory = _MemoryTab[display_class];
    _ConfigBuffer.video.adapter = display_class;
    if (_ConfigBuffer.video.memory == -1)
        _ConfigBuffer.video.memory =
            (memory_in_bx(query_ega_memory(0, 0, 0x10, 0x1200) & 0xff) + 1) << 6;
    if (_GrMode || _ConfigBuffer.video.adapter < 4)
        _ConfigBuffer.video.pages = 8;
    else
        _CalcNumPages();
    bios_cursor = (unsigned short __far *)((__segment)_BiosSeg :> (unsigned short *)(_BiosOff + 0x60));
    _CursorShape = *bios_cursor;
}

extern void _InitSegments(void);
#pragma aux _InitSegments modify exact [eax];
/* Preserve the row count in BX while reading the packed cursor into DX. */
extern short rows_in_bx(short rows);
#pragma aux rows_in_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned short cursor_in_dx(unsigned short cursor);
#pragma aux cursor_in_dx = "" parm [dx] value [dx] modify exact [];

void _InitState(void)
{
    unsigned short cursor;
    volatile unsigned short __far *bios_cursor;
    short mode, rows, bottom, columns;
    if (!_StartUp)
        return;
    _StartUp = 0;
    _InitSegments();
    _GetState();
    mode = _ConfigBuffer.video.mode;
    rows = rows_in_bx(*(volatile short *)&_ConfigBuffer.video.rows);
    _DefMode = mode;
    _DefTextRows = rows;
    bottom = rows - 1;
    bios_cursor = (volatile unsigned short __far *)((__segment)_BiosSeg :> (volatile unsigned short *)(_BiosOff + 0x50));
    cursor = cursor_in_dx(*bios_cursor);

    _Tx_Row_Min = 0;
    _Tx_Col_Min = 0;
    _TextPos.row = (int)cursor >> 8;
    _Tx_Row_Max = bottom;
    columns = _ConfigBuffer.video.columns;
    _TextPos.column = cursor & 0xff;
    _Tx_Col_Max = columns - 1;
}

extern int selector_in_edx(int selector);
#pragma aux selector_in_edx = "" parm [edx] value [edx] modify exact [];

/* GRAPH keeps separate current and base addresses. EGA page spacing
 * is in 16-byte paragraphs. Reload it before storing the page count. */
void _GrInit(short width, short height, short colors, short bits,
             int pages, int selector, unsigned long offset,
             volatile int page_paragraphs, int flags)
{
    unsigned long start;
    int count, buffer_selector;
    int spacing;

    _GrMode = 1;
    _GetState();
    start = offset;
    _ConfigBuffer.video.width = width;
    _ConfigBuffer.video.height = height;
    _ConfigBuffer.video.colors = colors;
    _ConfigBuffer.video.bits = bits;
    count = pages;
    _ConfigBuffer.video_offset = start;
    spacing = page_paragraphs;
    _ConfigBuffer.video.pages = count;
    buffer_selector = selector_in_edx(selector);
    _ConfigBuffer.page_paragraphs = spacing;
    _ConfigBuffer.video_selector = buffer_selector;
    _ConfigBuffer.flags |= flags;
    start = offset;
    _ConfigBuffer.current_selector = buffer_selector;
    _ConfigBuffer.current_offset = start;
}
