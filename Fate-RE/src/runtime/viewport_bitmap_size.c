#include "grstate.h"

extern volatile struct { short x, y; } _LogOrg;
extern short _GraphMode(void);
#pragma aux _GraphMode modify exact [eax];
extern long _L2imagesize(short, short, short, short);
#pragma aux _L2imagesize modify exact [eax edx ebx ecx];

long _imagesize(short left, short top, short right, short bottom)
{
    if (_GraphMode()) {
        bottom += _LogOrg.y;
        right += _LogOrg.x;
        top += _LogOrg.y;
        left += _LogOrg.x;
        return _L2imagesize(left, top, right, bottom);
    }
    return 0;
}

extern long labs(long value);
#pragma intrinsic(labs)
/* The historical caller sign-extends the width into EAX. */
extern short measure_bitmap_row(int width);
#pragma aux measure_bitmap_row "_RowLen_" modify exact [eax];

extern long long_in_eax(long value);
#pragma aux long_in_eax = parm [eax] value [eax] modify exact [];
extern long long_in_edx(long value);
#pragma aux long_in_edx = parm [edx] value [edx] modify exact [];
extern short x_in_si(short x);
#pragma aux x_in_si = parm [si] value [si] modify exact [];
extern short y_in_di(short y);
#pragma aux y_in_di = parm [di] value [di] modify exact [];
extern short width_in_bx(short width);
#pragma aux width_in_bx = parm [bx] value [bx] modify exact [];
extern short height_in_cx(short height);
#pragma aux height_in_cx = parm [cx] value [cx] modify exact [];

/* Include the last column after the height difference is in EAX. */
extern short include_last_column(short width, long rise);
#pragma aux include_last_column = parm [bx] [eax] value [bx] modify exact [];

long _L2imagesize(short x1, short y1, short x2, short y2)
{
    short columns, rows, row_bytes;
    long rise;
    int width;
    x1 = x_in_si(x1);
    y1 = y_in_di(y1);
    columns = width_in_bx(labs(long_in_eax(x2) - x1));
    rise = (long)y2 - y1;
    columns = width_in_bx(include_last_column(columns, rise) + 1);
    rows = height_in_cx(labs(long_in_eax(rise))) + 1;
    width = columns;
    row_bytes = measure_bitmap_row(width);
    return rows * long_in_edx(row_bytes) + 6;
}

short _RowLen(short width)
{
    if (_ConfigBuffer.flags & 1)
        return ((width + 7) / 8) * _ConfigBuffer.video.bits;
    return (width * _ConfigBuffer.video.bits + 7) / 8;
}
