/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* MACT distance and angle routines adapted from Deer-RE's mathutil.c,
 * watcom.h and rt_sqrt.h. The release uses 255 units per octant.
 * See docs/C-RESTORATION-PROGRESS.md for the inline measurements.
 */
#include <stdlib.h>

#define SWAP(a, b) { (a) = (a) ^ (b); (b) = (a) ^ (b); (a) = (a) ^ (b); }
#define ANGLESDIV8 255
#define FINEANGLES 2048

typedef long fixed;
fixed FixedMul(fixed a, fixed b);
fixed FixedDiv2(fixed a, fixed b);
long FixedSqrtHP(long n);

#pragma aux FixedMul =  \
        "imul ebx",                     \
        "add  eax, 8000h"        \
        "adc  edx,0h"            \
        "shrd eax,edx,16"       \
        parm    [eax] [ebx] \
        value   [eax]           \
        modify exact [eax edx];

#pragma aux FixedDiv2 = \
        "cdq",                          \
        "shld edx,eax,16",      \
        "sal eax,16",           \
        "idiv ebx"                      \
        parm    [eax] [ebx] \
        value   [eax]           \
        modify exact [eax edx];

#pragma aux FixedSqrtHP =            \
    "         xor eax, eax"          \
    "         mov ebx, 40000000h"    \
    "sqrtHP1: mov edx, ecx"          \
    "         sub edx, ebx"          \
    "         jb  sqrtHP2"           \
    "         sub edx, eax"          \
    "         jb  sqrtHP2"           \
    "         mov ecx,edx"           \
    "         shr eax, 1"            \
    "         or  eax, ebx"          \
    "         shr ebx, 2"            \
    "         jnz sqrtHP1"           \
    "         jz  sqrtHP5"           \
    "sqrtHP2: shr eax, 1"            \
    "         shr ebx, 2"            \
    "         jnz sqrtHP1"           \
    "sqrtHP5: mov ebx, 00004000h"    \
    "         shl eax, 16"           \
    "         shl ecx, 16"           \
    "sqrtHP3: mov edx, ecx"          \
    "         sub edx, ebx"          \
    "         jb  sqrtHP4"           \
    "         sub edx, eax"          \
    "         jb  sqrtHP4"           \
    "         mov ecx, edx"          \
    "         shr eax, 1"            \
    "         or  eax, ebx"          \
    "         shr ebx, 2"            \
    "         jnz sqrtHP3"           \
    "         jmp sqrtHP6"           \
    "sqrtHP4: shr eax, 1"            \
    "         shr ebx, 2"            \
    "         jnz sqrtHP3"           \
    "sqrtHP6: nop"                   \
    parm caller [ecx]                \
    value [eax]                      \
    modify [eax ebx ecx edx];

int FindDistance2D(int ix, int iy) {
    int t;

    ix = abs(ix);
    iy = abs(iy);
    if (!iy) return ix;
    if (!ix) return iy;
    if (ix < iy) SWAP(ix, iy);
    t = iy + (iy >> 1);
    return ix - (ix >> 5) - (ix >> 7) + (t >> 2) + (t >> 6);
}

int FindDistance3D(int ix, int iy, int iz) {
    int t;

    ix = abs(ix);
    iy = abs(iy);
    iz = abs(iz);
    if (ix < iy) SWAP(ix, iy);
    if (ix < iz) SWAP(ix, iz);
    t = iy + iz;
    return ix - (ix >> 4) + (t >> 2) + (t >> 3);
}

/* Reduce the components before squaring, then restore the input scale. */
long FindDistance3D_HP(long x, long y, long z) {
    x >>= 5;
    y >>= 5;
    z >>= 5;
    x = FixedMul(x, x);
    y = FixedMul(y, y);
    z = FixedMul(z, z);
    return FixedSqrtHP(x + y + z) << 5;
}

int ArcTangentAppx(int dx, int dy) {
    int absdx, absdy;
    fixed angle, ratio;

    if (!(dx || dy)) {
        return 0;
    }
    absdx = abs(dx);
    absdy = abs(dy);
    if (absdx >= absdy) {
        ratio = FixedDiv2(absdy, absdx);
    } else {
        ratio = FixedDiv2(absdx, absdy);
    }

    if (dx >= 0) {
        if (dy >= 0) {
            if (absdx >= absdy) {
                angle = ratio;
            } else {
                angle = (2 << 16) - ratio;
            }
        } else {
            if (absdx >= absdy) {
                angle = (8 << 16) - ratio;
            } else {
                angle = (6 << 16) + ratio;
            }
        }
    } else {
        if (dy >= 0) {
            if (absdx >= absdy) {
                angle = (4 << 16) - ratio;
            } else {
                angle = (2 << 16) + ratio;
            }
        } else {
            if (absdx >= absdy) {
                angle = (4 << 16) + ratio;
            } else {
                angle = (6 << 16) - ratio;
            }
        }
    }
    return (int)FixedMul(angle, ANGLESDIV8) & (FINEANGLES - 1);
}
