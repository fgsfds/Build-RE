/* Draw a solid or patterned horizontal span in the inclusive clip rectangle. */
typedef unsigned char Byte;
typedef Byte __far *ScreenPtr;
typedef void Setup(int, int, int);
#pragma aux Setup parm reverse [ebx] [edx] [eax] modify exact [eax edx ebx];
typedef void Span(ScreenPtr, int, int, int, int);
#pragma aux Span parm caller [es edi] [eax] [ebx] [ecx] [edx] modify exact [es edi eax ebx ecx edx];
typedef struct {
    unsigned lifecycle[4];
    Setup *position;
    unsigned other[9];
    Span *solid, *masked;
} Device;
typedef struct {
    short width, height, columns, rows, colors, bits;
    short pages, mode, adapter, monitor, memory;
    Device *device;
    short left, right, top, bottom;
} Configuration;
typedef struct {
    ScreenPtr mem;
    short color, mask, shift;
} Pixel;

extern Configuration _ConfigBuffer;
extern Pixel _Screen;
extern short _CurrColor, _PaRf_x, _PaRf_y;
extern Byte _HaveMask, _FillMask[8];
extern int abs(int);
#pragma intrinsic(abs);

/* Empty constraints keep both coordinates live across position().
 * ESI can hold the run width once the vertical distance is known. */
extern int span_in_esi(int);
#pragma aux span_in_esi = parm nomemory [esi] value [esi] modify exact nomemory [];
extern int x_in_edi(int);
#pragma aux x_in_edi = parm nomemory [edi] value [edi] modify exact nomemory [];
extern short mask_column(short);
#pragma aux mask_column = parm nomemory [bx] value [bx] modify exact nomemory [];
extern short row_bits(short);
#pragma aux row_bits = parm nomemory [ax] value [ax] modify exact nomemory [];

void _L1Fill(short x, short y, short width)
{
    Device *dev;
    Span *paint;
    int bits, shift, count;

    if (width <= 0)
        return;

    dev = _ConfigBuffer.device;
    dev->position(x, y, _CurrColor);
    if (!_HaveMask) {
        paint = dev->solid;
        bits = 0;
        shift = (unsigned)_Screen.shift << 8;
        count = width;
    } else {
        int columns;

        /* The device takes the column in BH and the mask byte in BL. */
        x = mask_column(abs(x_in_edi(x) - _PaRf_x)) & 7;
        bits = x << 8;
        y = abs(span_in_esi(y) - _PaRf_y);
        columns = span_in_esi(width);
        /* Keep y modulo eight. Watcom masks AL and then clears AH. */
        y = row_bits(y & ~0xf8) & 0xff;
        paint = dev->masked;
        shift = (unsigned)_Screen.shift << 8;
        bits += _FillMask[y];
        count = columns;
    }
    paint(_Screen.mem, _CurrColor, bits, count, shift);
}

void _L1ClipFill(short first, short last, short row)
{
    short y = row;

    if (row < _ConfigBuffer.top || row > _ConfigBuffer.bottom)
        return;
    if (first < _ConfigBuffer.left)
        first = _ConfigBuffer.left;
    if (last > _ConfigBuffer.right)
        last = _ConfigBuffer.right;
    _L1Fill(first, y, last - first + 1);
}
