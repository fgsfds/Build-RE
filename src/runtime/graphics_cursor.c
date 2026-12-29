/* GRAPH text and drawing cursor. The BIOS position packs row above column. */
#include "grstate.h"

extern unsigned char _GrMode;
extern short _GrCursor, _CursorShape, _CurrActivePage, _CurrColor;
extern unsigned short _BiosSeg;
extern unsigned long _BiosOff;

static void TextCursor(short visible);
#pragma aux TextCursor modify exact [eax];
static void GraphCursor(void);
#pragma aux GraphCursor modify exact [eax];

void _CursorOn(void)
{
    if (_GrCursor)
        return;
    if (!_GrMode)
        TextCursor(1);
    else
        GraphCursor();
    _GrCursor = 1;
}

extern short bios_cursor_in_bx(short cursor);
#pragma aux bios_cursor_in_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned long offset_in_dx(unsigned long offset);
#pragma aux offset_in_dx = "" parm [edx] value [edx] modify exact [];

void _CursorOff(void)
{
    if (!_GrCursor)
        return;
    if (!_GrMode) {
        TextCursor(0);
    } else {
        short __far *bios_cursor;
        short cursor;
        int page, row, column;

        page = _CurrActivePage;
        bios_cursor = (short __far *)((__segment)_BiosSeg :>
                          (short *)(2 * page + offset_in_dx(_BiosOff) + 0x50));
        cursor = bios_cursor_in_bx(*bios_cursor);
        row = _TextPos.row;
        column = _TextPos.column;
        if (cursor == row * 256 + column)
            GraphCursor();
    }
    _GrCursor = 0;
}

extern void cursor_bios(int service, short shape, int address, int page);
#pragma aux cursor_bios = "push bp" "int 10h" "pop bp" \
    parm [eax] [cx] [edx] [ebx] modify exact [eax ebx ecx edx];

static void TextCursor(short visible)
{
    unsigned short shape = _CursorShape;
    if (!visible)
        shape |= 0x2000;
    cursor_bios(0x100, shape, 0, 0);
}

extern short _setplotaction(short action);
extern int cursor_row_in_ebx(int row);
#pragma aux cursor_row_in_ebx = "" parm [ebx] value [ebx] modify exact [];
/* Carry the text-cell span in the original draw registers. */
extern int bind_cursor_edges(int left, int right);
#pragma aux bind_cursor_edges = "" parm [eax] [edx] value [eax] modify exact [];
extern int left_in_eax(int);
#pragma aux left_in_eax = "" parm [eax] value [eax] modify exact [];
extern int cell_width_in_ebx(int);
#pragma aux cell_width_in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern int cursor_right_edge(void);
#pragma aux cursor_right_edge = value [edx] modify exact [];
extern int cursor_height_in_ecx(int height);
#pragma aux cursor_height_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern void draw_cursor_scanline(int y2, int x2, int x1, int y1);
#pragma aux draw_cursor_scanline "_L1SLine_" parm [ecx] [ebx] [eax] [edx] modify exact [eax edx ebx ecx];
#pragma aux _setplotaction modify exact [eax];
extern short _setcolor(short color);
#pragma aux _setcolor modify exact [eax];

extern short action_in_si(short action);
#pragma aux action_in_si = "" parm [si] value [si] modify exact [];
extern short cell_width_in_cx(short width);
#pragma aux cell_width_in_cx = "" parm [cx] value [cx] modify exact [];
extern short cell_height_in_di(short height);
#pragma aux cell_height_in_di = "" parm [di] value [di] modify exact [];
extern short zero_cursor_color_high(short color);
#pragma aux zero_cursor_color_high = "" parm [ax] value [ax] modify exact [];
static void GraphCursor(void)
{
    short action, width, height;
    short color;
    int x1;
    short x2, y;

    action = action_in_si(_setplotaction(4));
    color = _CurrColor;
    {
        union { short word; unsigned char byte[2]; } color_mask;
        color_mask.word = _ConfigBuffer.video.colors - 1;
        color_mask.byte[0] &= 0x0f;
        color_mask.byte[1] = 0;
        _CurrColor = zero_cursor_color_high(color_mask.word);
    }
    width = cell_width_in_cx(_ConfigBuffer.video.width / _ConfigBuffer.video.columns);
    height = cell_height_in_di(_ConfigBuffer.video.height / _ConfigBuffer.video.rows);
    {
        int cell_width = cell_width_in_ebx(width);
        x1 = left_in_eax((int)_TextPos.column * cell_width);
        x1 = bind_cursor_edges(x1, x1 + cell_width);
        x2 = cursor_right_edge();
    }
    y = cursor_row_in_ebx((cursor_row_in_ebx(_TextPos.row) + 1) * cursor_height_in_ecx(height));
    --x2;
    --y;
    draw_cursor_scanline(y, x2, (short)x1, y);
    _setplotaction(action);
    _setcolor(color);
}
