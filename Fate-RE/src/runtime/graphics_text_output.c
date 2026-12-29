/* Watcom GRAPH.LIB outtextr, DOS text windows and cursor services.
   Reverse parameter evaluation keeps the register ABI at both call sites.
   The only inline instructions are the two BP-preserving BIOS services. */
typedef unsigned char Byte;
typedef struct { short row, col; } Position;

extern Position _TextPos;
extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;
extern short _Wrap, _CurrActivePage, _CursorShape, _ErrorStatus;
extern Byte _GrMode;

extern void _InitState(void), _CursorOff(void), _GrEpilog(void);
extern void _ScrollWindow(short, short);
extern void _PutChar(short, short, short);

typedef void ScrollUp(short, short);
#pragma aux ScrollUp parm reverse [edx] [eax] modify exact [eax edx];
/* Keep direction in CX while comparing the window height. */
extern short direction_cx(short);
#pragma aux direction_cx = "" parm [cx] value [cx] modify exact [];

extern void set_shape(short, int, int, int);
#pragma aux set_shape = "push bp" "int 10h" "pop bp" parm [cx] [eax] [edx] [ebx] \
    modify exact [eax ebx ecx edx];
extern unsigned strlen(const char *);
#pragma intrinsic(strlen);
extern void position_cursor(int, short, short, short);
#pragma aux position_cursor = "push bp" "int 10h" "pop bp" parm [eax] [bx] [cx] [dx] \
    modify exact [eax ebx ecx edx];

static void OutputString(const volatile Byte *s, short length, short translate)
{
    short enabled = 1;
    short count;
    while (length > 0) {
        /* This build selects one-byte text. The two-byte fallback remains in CODE. */
        count = 1;
        if (*s == '\n' && translate) {
            _TextPos.col = _Tx_Col_Min;
            if (_TextPos.row == _Tx_Row_Max)
                ((ScrollUp *)_ScrollWindow)(1, 1);
            else
                ++_TextPos.row;
            enabled = 1;
        } else if (*s == '\r' && translate) {
            _TextPos.col = _Tx_Col_Min;
            enabled = 1;
        } else if (enabled) {
            if (count == 1) {
                _PutChar(_TextPos.row, _TextPos.col, s[0]);
                ++_TextPos.col;
            } else if (s[1] == 0) {
                _PutChar(_TextPos.row, _TextPos.col, s[0]);
                ++_TextPos.col;
            } else if (_TextPos.col <= _Tx_Col_Max - 1) {
                _PutChar(_TextPos.row, _TextPos.col, (s[0] << 8) + s[1]);
                _TextPos.col += 2;
            } else {
                _TextPos.col += 2;
                s -= 2;
                length += 2;
            }
            if (_TextPos.col > _Tx_Col_Max) {
                if (_Wrap) {
                    _TextPos.col = _Tx_Col_Min;
                    if (_TextPos.row == _Tx_Row_Max)
                        ((ScrollUp *)_ScrollWindow)(1, 1);
                    else
                        ++_TextPos.row;
                } else {
                    _TextPos.col = _Tx_Col_Max;
                    enabled = 0;
                }
            }
        }
        s += count;
        length -= count;
    }
    position_cursor(0x200, (unsigned)_CurrActivePage << 8, 0,
                    ((unsigned)_TextPos.row << 8) + _TextPos.col);
}

typedef void OutputFn(const volatile Byte *, short, short);
#pragma aux OutputFn parm reverse [ebx] [edx] [eax] modify exact [eax edx ebx];

void _outtext(const char *s)
{
    _InitState();
    _CursorOff();
    ((OutputFn *)OutputString)((const Byte *)s, strlen(s), 1);
    _GrEpilog();
}

void _outmem(const Byte *s, short length)
{
    _InitState();
    _CursorOff();
    ((OutputFn *)OutputString)(s, length, 0);
    _GrEpilog();
}

void _scrolltextwindow(short rows)
{
    short direction;
    if (rows == 0) {
        _ErrorStatus = -4;
        return;
    }
    _InitState();
    _CursorOff();
    if (rows < 0) {
        direction = 2;
        rows = -rows;
    } else {
        direction = 1;
    }
    /* Zero tells the device to clear the entire window. */
    if (rows >= _Tx_Row_Max - _Tx_Row_Min + 1)
        rows = 0;
    _ScrollWindow(direction_cx(direction), rows);
    _GrEpilog();
}

short _gettextcursor(void)
{
    _InitState();
    return _CursorShape;
}

short _settextcursor(short shape)
{
    short old;
    if (_GrMode) {
        _ErrorStatus = -3;
        return -1;
    }
    old = _CursorShape;
    _CursorShape = shape;
    set_shape(shape, 0x100, 0, 0);
    return old;
}
