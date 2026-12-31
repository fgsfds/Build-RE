/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_rotate_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long rm_dest_patch;
/* Defaults are instruction operands changed by setuprmhlineasm4. */
#ifndef ROT_XSTEP
#define ROT_XSTEP 0x88888888UL
#endif
#ifndef ROT_YSTEP
#define ROT_YSTEP 0x88888888UL
#endif
#ifndef ROT_ISTEP
#define ROT_ISTEP 0x88888888UL
#endif
#ifndef ROT_HEIGHT
#define ROT_HEIGHT 0x88888888UL
#endif
#ifndef ROT_PALETTE
#define ROT_PALETTE 0x88888888UL
#endif

/* Empty constraints select EDI and EAX without emitting instructions. */
unsigned long rmline_count(unsigned long);
#pragma aux rmline_count = parm nomemory [edi] value [edi] modify exact nomemory [];
unsigned long rmline_result(unsigned long);
#pragma aux rmline_result = parm nomemory [eax] value [eax] modify exact nomemory [];

unsigned long rmhlineasm4(unsigned long count, unsigned long texture, unsigned long index,
                          unsigned long xplc, unsigned long yplc, unsigned long dest);
#pragma aux rmhlineasm4 parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edx esi edi]
unsigned long rmhlineasm4(unsigned long count, unsigned long texture, unsigned long index,
                          unsigned long xplc, unsigned long yplc, unsigned long dest)
{
    unsigned long offset, remaining, result = count;
    unsigned long xmask, yborrow;

    if ((long)count > 0) {
        offset = dest - 1 - count;
        /* The placed loop stores through [remaining + offset], with
         * offset written directly into the destination operand. */
        rm_dest_patch = offset;
        remaining = rmline_count(count);
        dest = offset + remaining;
        do {
            /* MOV CL preserves the upper 24 bits of the palette index. */
            *(unsigned char *)&index = *(volatile unsigned char *)texture;
            /* A borrow in X backs up one texture column. A borrow in Y
             * backs up one texel in addition to the integral step. */
            xmask = -(xplc < ROT_XSTEP) & ROT_HEIGHT;
            xplc -= ROT_XSTEP;
            yborrow = yplc < ROT_YSTEP;
            yplc -= ROT_YSTEP;
            texture -= ROT_ISTEP + yborrow;
            /* Transparent texels leave both the destination and AL alone. */
            if ((unsigned char)index != 255) {
                *(unsigned char *)&result = *(volatile unsigned char *)(ROT_PALETTE + index);
                *(volatile unsigned char *)dest = result;
            }
            texture -= xmask;
            --dest;
        } while (--remaining);
    }
    return rmline_result(result);
}
