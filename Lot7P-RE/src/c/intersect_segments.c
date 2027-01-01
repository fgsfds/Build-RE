// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Lot7P tests segment bounds in mode zero. Its magnitude and signed
   scale operations use the same register convention as clip_trace.c. */
extern long scale(long, long, long);
#pragma aux scale = "imul ebx" "idiv ecx" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern long magnitude(long);
#pragma aux magnitude = "or eax, eax" "jns short nonneg" "neg eax" "nonneg:" parm [eax] value [eax] modify exact [eax]

/* The two signed side tests use the low 32 bits of each determinant. */
#define DIFF(a, b) ((unsigned long)(a) - (unsigned long)(b))

int lot7p_intersect_segments(long x1, long y1, long z1, long x2, long y2, long z2,
                             long x3, long y3, long x4, long y4,
                             long *hit_x, long *hit_y, long *hit_z, int mode)
{
    long second_side;
    unsigned long numerator;
    unsigned long denominator;
    short hit;
    long first_side;
    long end_y;

    /* Keep the fourth endpoint live through both side tests. Only the
       low word of the stack argument selects the intersection mode. */
    end_y = y4;

    if ((short)mode == 0) {
        if (x1 < x3 && x1 < x4 && x2 < x3 && x2 < x4)
            return 0;
        if (x1 > x3 && x1 > x4 && x2 > x3 && x2 > x4)
            return 0;
        if (y1 < y3 && y1 < end_y && y2 < y3 && y2 < end_y)
            return 0;
        if (y1 > y3 && y1 > end_y && y2 > y3 && y2 > end_y)
            return 0;
    }

    hit = 0;
    first_side = DIFF(x3, x1) * DIFF(y2, y1) - DIFF(y3, y1) * DIFF(x2, x1);
    second_side = DIFF(x4, x1) * DIFF(y2, y1) - DIFF(end_y, y1) * DIFF(x2, x1);
    if ((first_side <= 0 && second_side >= 0) || (first_side >= 0 && second_side <= 0)) {
        first_side = DIFF(x1, x3) * DIFF(end_y, y3) - DIFF(y1, y3) * DIFF(x4, x3);
        second_side = DIFF(x2, x3) * DIFF(end_y, y3) - DIFF(y2, y3) * DIFF(x4, x3);
        if ((first_side <= 0 && second_side >= 0) || (first_side >= 0 && second_side <= 0))
            hit = 1;
        /* Ray mode also accepts an endpoint closer to the line on the same side. */
        if ((short)mode == 1 && magnitude(second_side) < magnitude(first_side))
            goto interpolate;
    }
    if (hit == 1) {
interpolate:
        denominator = DIFF(x2, x1) * DIFF(y3, end_y) - DIFF(x3, x4) * DIFF(y2, y1);
        numerator = DIFF(x3, x1) * DIFF(y3, end_y) - DIFF(x3, x4) * DIFF(y3, y1);
        /* Parallel lines use the first point, avoiding division by zero. */
        if (denominator == 0) {
            *hit_x = x1;
            *hit_y = y1;
            *hit_z = z1;
        } else {
            *hit_x = (unsigned long)x1 + scale(DIFF(x2, x1), numerator, denominator);
            *hit_y = (unsigned long)y1 + scale(DIFF(y2, y1), numerator, denominator);
            *hit_z = (unsigned long)z1 + scale(DIFF(z2, z1), numerator, denominator);
        }
        return 1;
    }
    return 0;
}
