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

void _gettextwindow(short *top, short *left, short *bottom, short *right)
{
    _InitState();
    *top = _Tx_Row_Min + 1;
    *bottom = _Tx_Row_Max + 1;
    *left = _Tx_Col_Min + 1;
    *right = _Tx_Col_Max + 1;
}

void _settextwindow(short top, short left, short bottom, short right)
{
    short temp;
    _InitState();
    if (top > bottom) {
        temp = top;
        top = bottom;
        bottom = temp;
    }
    if (left > right) {
        temp = left;
        left = right;
        right = temp;
    }
    --top;
    --bottom;
    --left;
    --right;
    if (top < 0)
        top = 0;
    if (left < 0)
        left = 0;
    if (bottom >= _ConfigBuffer.rows)
        bottom = _ConfigBuffer.rows - 1;
    if (right >= _ConfigBuffer.columns)
        right = _ConfigBuffer.columns - 1;
    _Tx_Row_Min = top;
    _Tx_Row_Max = bottom;
    _Tx_Col_Min = left;
    _Tx_Col_Max = right;
    set_text_home(1, 1);
}
