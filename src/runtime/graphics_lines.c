/* Clip a solid or patterned line and preserve the original dash phase. */
extern short _CurrColor;
extern unsigned short _LineStyle;
extern short _L0LineClip(short *, short *, short *, short *);
#pragma aux _L0LineClip parm reverse [ecx] [ebx] [edx] [eax] modify exact [eax ebx edx ecx];
extern void _L0Line(short, short, short, short, short, unsigned short);

extern int abs(int);
#pragma intrinsic(abs);

/* Keep the clipped Y origin in DI. The two halves of the four-bit
 * phase mask are applied in CL and CH before the 16-bit rotation. */
extern unsigned short phase_byte(short);
#pragma aux phase_byte = parm nomemory [cx] value [cx] modify exact nomemory [];
extern short original_y(short);
#pragma aux original_y = parm nomemory [di] value [di] modify exact nomemory [];

/* The GRAPH rotate instruction takes the pattern in AX and count in CX. */
extern short rotate_pattern(short, short);
#pragma aux rotate_pattern = "rol ax,cl" parm caller [ax] [cx] value [ax];

void _L1SLine(short x1, short y1, short x2, short y2)
{
    if (!_L0LineClip(&x1, &y1, &x2, &y2))
        _L0Line(x1, y1, x2, y2, _CurrColor, 0xffff);
}

short _L1Line(short x1, short y1, short x2, short y2)
{
    short ox = x1, oy = y1;
    unsigned short style = _LineStyle;
    short dx, dy;

    if (!_L0LineClip(&x1, &y1, &x2, &y2)) {
        /* Advance by the clipped Chebyshev distance, in signed words. */
        if (style != 0xffff && (x1 != ox || y1 != oy)) {
            dx = abs(x1 - ox);
            dy = abs(y1 - original_y(oy));
            if (dx < dy)
                dx = dy;
            style = rotate_pattern(style, phase_byte(dx & ~0xf0) & 0xff);
        }
        _L0Line(x1, y1, x2, y2, _CurrColor, style);
        return 1;
    }
    return 0;
}
