extern void _StartDevice(void);
#pragma aux _StartDevice modify exact [eax];
extern void _ResetDevice(void);
#pragma aux _ResetDevice modify exact [eax];
/* Keep y in EDX when calling the existing span routine from the row loop. */
#pragma aux draw_span_y_first "_L1Fill_" parm [edx] [eax] [ebx] modify exact [eax edx ebx];
extern void draw_span_y_first(short y, short x, short width);

void _L1Block(short x1, short y1, short x2, short y2)
{
    short width;
    short tmp;
    if (x1 > x2) {
        tmp = x1;
        x1 = x2;
        x2 = tmp;
    }
    if (y1 > y2) {
        tmp = y1;
        y1 = y2;
        y2 = tmp;
    }
    width = x2 - x1 + 1;
    _StartDevice();
    for (; y1 <= y2; ++y1)
        draw_span_y_first(y1, x1, width);
    _ResetDevice();
}
