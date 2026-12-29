extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;
extern void _InitState(void);
#pragma aux _InitState modify exact [eax];
extern void _CursorOff(void);
#pragma aux _CursorOff modify exact [eax];
extern void _GrEpilog(void);
#pragma aux _GrEpilog modify exact [eax];

struct text_position {
    short row, column;
};
extern struct text_position _TextPos;

struct text_position _gettextposition(void)
{
    struct text_position position;
    _InitState();
    position.row = _TextPos.row - _Tx_Row_Min + 1;
    position.column = _TextPos.column - _Tx_Col_Min + 1;
    return position;
}

extern short _CurrActivePage;
extern struct text_position read_text_position(void);
#pragma aux read_text_position "_gettextposition_" modify exact [eax];
/* The BIOS cursor service uses BX for the page and DX for the position. */
extern void set_bios_cursor(int service, short page, int reserved, short position);
#pragma aux set_bios_cursor = "push bp" "int 10h" "pop bp" parm [eax] [bx] [ecx] [dx] modify exact [eax ebx ecx edx];

struct text_position _settextposition(short row, short column)
{
    struct text_position previous;
    _CursorOff();
    previous = read_text_position();
    row += _Tx_Row_Min - 1;
    column += _Tx_Col_Min - 1;
    if (row < _Tx_Row_Min)
        row = _Tx_Row_Min;
    if (row > _Tx_Row_Max)
        row = _Tx_Row_Max;
    if (column < _Tx_Col_Min)
        column = _Tx_Col_Min;
    if (column > _Tx_Col_Max)
        column = _Tx_Col_Max;
    _TextPos.row = row;
    _TextPos.column = column;
    set_bios_cursor(0x200, (unsigned)_CurrActivePage << 8, 0, ((unsigned)row << 8) + column);
    _GrEpilog();
    return previous;
}
