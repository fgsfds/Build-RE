extern struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
    void *device;
    short clip_left, clip_right, clip_top, clip_bottom;
} _ConfigBuffer;
extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;
extern void _InitState(void);
#pragma aux _InitState modify exact [eax];
extern void set_text_home(short column, short row);
#pragma aux set_text_home "_settextposition_" parm [edx] [eax] modify exact [eax edx];
extern void _CursorOff(void);
#pragma aux _CursorOff modify exact [eax];
extern void _GrEpilog(void);
#pragma aux _GrEpilog modify exact [eax];
extern unsigned char _GrMode;
extern short _CurrActivePage;
extern unsigned long _BiosOff;
extern unsigned short _BiosSeg;

/* Keep the column product in SI until conversion to a signed argument. */
extern short cell_left(short value);
#pragma aux cell_left = parm [si] value [si] modify exact [];
extern void _GrClear(short, short, short, short);
#pragma aux _GrClear modify exact [eax ebx ecx edx];

void _L2clearscreen(short mode)
{
    short cell_width, cell_height;
    switch (mode) {
    case 1:
        _GrClear(_ConfigBuffer.clip_left, _ConfigBuffer.clip_top,
                 _ConfigBuffer.clip_right, _ConfigBuffer.clip_bottom);
        return;
    case 2:
        cell_width = _ConfigBuffer.width / _ConfigBuffer.columns;
        cell_height = _ConfigBuffer.height / _ConfigBuffer.rows;
        _GrClear(cell_left(_Tx_Col_Min * cell_width), _Tx_Row_Min * cell_height,
                 (_Tx_Col_Max + 1) * cell_width - 1, (_Tx_Row_Max + 1) * cell_height - 1);
        break;
    default:
        _GrClear(0, 0, _ConfigBuffer.width - 1, _ConfigBuffer.height - 1);
        break;
    }
    set_text_home(1, 1);
}

extern void _TxtClear(int top, int left, int bottom, int right);
#pragma aux _TxtClear modify exact [eax ebx ecx edx];

void _clearscreen(short mode)
{
    _InitState();
    _CursorOff();
    if (_GrMode) {
        _L2clearscreen(mode);
    } else {
        switch (mode) {
        case 1:
            goto done;
        case 2:
            _TxtClear(_Tx_Row_Min, _Tx_Col_Min, _Tx_Row_Max, _Tx_Col_Max);
            break;
        default:
            _TxtClear(0, 0, (short)(_ConfigBuffer.rows - 1), (short)(_ConfigBuffer.columns - 1));
            break;
        }
        set_text_home(1, 1);
    }
done:
    _GrEpilog();
}

/* Preserve the original allocation of the saved drawing action in SI. */
extern short saved_action_in_si(short action);
#pragma aux saved_action_in_si = parm [si] value [si] modify exact [];
extern short set_clear_drawing_action(short action);
#pragma aux set_clear_drawing_action "_setplotaction_" modify exact [eax];
extern unsigned char *_getfillmask(unsigned char *pattern);
#pragma aux _getfillmask modify exact [eax];
extern void _setfillmask(const unsigned char *pattern);
#pragma aux _setfillmask modify exact [eax];
extern short _getcolor(void);
#pragma aux _getcolor modify exact [eax];
extern short _setcolor(short color);
#pragma aux _setcolor modify exact [eax];
extern void fill_clear_rectangle(short x1, short y1, short x2, short y2);
#pragma aux fill_clear_rectangle "_L1Block_" modify exact [eax edx ebx ecx];

void _GrClear(short x1, short y1, short x2, short y2)
{
    unsigned char fill[8];
    short previous_action, previous_color;

    previous_action = set_clear_drawing_action(3);
    _getfillmask(fill);
    _setfillmask(0);
    previous_color = _getcolor();
    _setcolor(0);
    fill_clear_rectangle(x1, y1, x2, y2);
    _setcolor(previous_color);
    _setfillmask(fill);
    set_clear_drawing_action(saved_action_in_si(previous_action));
}

extern unsigned char _CharAttr;
extern unsigned short _MonoSeg, _CgaSeg;
extern unsigned long _MonoOff, _CgaOff;

/* These constraints emit no instructions. FS holds the video selector.
 * Only the segment of the page pointer is needed to initialize ES. The
 * offset for each row is supplied separately from the current base. */
extern void text_screen_segment(unsigned short selector);
#pragma aux text_screen_segment = parm [fs] modify exact [fs];
extern unsigned short __far *video_selector_in_fs(void);
#pragma aux video_selector_in_fs = value [fs edx] modify exact [];
extern void use_row_segment(unsigned short __far *);
#pragma aux use_row_segment = parm [es edx] modify exact [es edx];
extern unsigned short __far *row_pointer(unsigned long offset);
#pragma aux row_pointer = parm [edx] value [es edx] modify exact [];
extern int text_column_in_ebx(int columns);
#pragma aux text_column_in_ebx = parm [ebx] value [ebx] modify exact [];
extern int text_page_in_edx(int size);
#pragma aux text_page_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned short blank_attribute(unsigned short attribute);
#pragma aux blank_attribute = parm [cx] value [cx] modify exact [];
extern int clear_text_width(int width);
#pragma aux clear_text_width = parm [edx] value [edx] modify exact [];

void _TxtClear(int top, int left, int bottom, int right)
{
    volatile struct {
        int last_column, width, last_row, first_column;
    } region;
    short column, row;
    int row_cells, page_bytes, width, first_column, page_offset;
    short __far *page_size;
    unsigned short blank;
    unsigned short __far *cell;
    unsigned long base;

    row = (short)top;
    region.first_column = left;
    region.last_row = bottom;
    region.last_column = right;
    if (_ConfigBuffer.mode == 7) {
        text_screen_segment(_MonoSeg);
        base = _MonoOff;
    } else {
        text_screen_segment(_CgaSeg);
        base = _CgaOff;
    }

    /* The BIOS reports page size in bytes. Each text cell takes two. */
    row_cells = text_column_in_ebx(_ConfigBuffer.columns) * row;
    page_size = (short __far *)((__segment)_BiosSeg :> (short *)(_BiosOff + 0x4c));
    first_column = text_column_in_ebx((short)region.first_column);
    page_bytes = text_page_in_edx(*page_size);
    row_cells += first_column;
    page_offset = page_bytes * _CurrActivePage;
    base += page_offset + 2 * row_cells;

    width = region.last_column;
    blank = blank_attribute(_CharAttr);
    width = clear_text_width(width - region.first_column);
    blank <<= 8;
    width = clear_text_width(width + 1);
    blank += 0x20;
    region.width = width;

    /* Both loop conditions use the original signed 16-bit counters. */
    goto check_row;
    do {
        use_row_segment(video_selector_in_fs());
        cell = row_pointer(base);
        for (column = 0; column < (short)region.width; ++column)
            *cell++ = blank;
        base += 2 * _ConfigBuffer.columns;
        ++row;
    check_row:
        ;
    } while (row <= (short)region.last_row);
}
