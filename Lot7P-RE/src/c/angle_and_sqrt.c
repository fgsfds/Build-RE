// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "engtabs.h"

/* Preserve Build's register-level absolute value, including INT_MIN. */

extern int magnitude(int);
#pragma aux magnitude = "or eax, eax" "jns short nonneg" "neg eax" "nonneg:" parm [eax] value [eax] modify exact [eax]

int lot7p_vector_angle(int x, int y)
{
    if ((x | y) == 0)
        return 0;
    if (x == 0)
        return 512 + ((y < 0) << 10);
    if (y == 0)
        return (x < 0) << 10;
    if (x == y)
        return 256 + ((x < 0) << 10);
    /* Lot7P uses wrapped 32-bit negation and products. Its map vectors
       keep the signed ratios in the range of the 320-entry table. */
    if (x == (int)(0U - (unsigned)y))
        return 768 + ((x > 0) << 10);
    if (magnitude(x) > magnitude(y))
        return (lot7p_radar_angle[160 + (int)(160U * y) / x]
                + ((x < 0) << 10) + 2048) & 2047;
    return (lot7p_radar_angle[160 - (int)(160U * x) / y]
            + 512 + ((y < 0) << 10) + 2048) & 2047;
}

/* The hand-written lookup is also used inline by the renderer.
   The even shift reduces the input before indexing the table. */
extern unsigned table_root(int);
#pragma aux table_root = \
    "or eax, eax" "jz short done" "jns short lookup" "neg eax" \
    "lookup: bsr ecx, eax" "cmp ecx, 11" "jge short rescale" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr eax, 10" "jmp done" \
    "rescale: sub cl, 9" "and cl, 0feh" "shr eax, cl" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr cl, 1" "shl eax, cl" \
    "shr eax, 10" "done:" parm [eax] value [eax] modify exact [eax ebx ecx edx]

unsigned lot7p_table_sqrt(int n)
{
    return table_root(n);
}

/* Generate one fixed-point table entry by Newton iteration. */
int lot7p_iterative_sqrt(int n)
{
    int root, last;

    if (n < 0)
        return -1;
    root = 128;
    do {
        last = root;
        root = (root + n / root) >> 1;
    } while (magnitude(last - root) > 1);
    return root;
}
