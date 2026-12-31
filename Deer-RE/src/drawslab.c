/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_slab_long_is_32[(sizeof(long)==4)?1:-1];
/* A+0x187f: independently patched operand. */
#ifndef SLAB_STRIDE_1
#define SLAB_STRIDE_1 0x88888888UL
#endif
/* A+0x1877: independently patched operand. */
#ifndef SLAB_PALETTE_1
#define SLAB_PALETTE_1 0x88888888UL
#endif
/* A+0x18a1: independently patched operand. */
#ifndef SLAB_STRIDE_2
#define SLAB_STRIDE_2 0x88888888UL
#endif
/* A+0x1896: independently patched operand. */
#ifndef SLAB_PALETTE_2
#define SLAB_PALETTE_2 0x88888888UL
#endif
/* A+0x18d2: independently patched operand. */
#ifndef SLAB_STRIDE_3
#define SLAB_STRIDE_3 0x88888888UL
#endif
/* A+0x18be: independently patched operand. */
#ifndef SLAB_PALETTE_3
#define SLAB_PALETTE_3 0x88888888UL
#endif
/* A+0x1903: independently patched operand. */
#ifndef SLAB_STRIDE_4
#define SLAB_STRIDE_4 0x88888888UL
#endif
/* A+0x18fb: independently patched operand. */
#ifndef SLAB_PALETTE_4
#define SLAB_PALETTE_4 0x88888888UL
#endif
/* A+0x1939: independently patched operand. */
#ifndef SLAB_STRIDE_5
#define SLAB_STRIDE_5 0x88888888UL
#endif
/* A+0x192e: independently patched operand. */
#ifndef SLAB_PALETTE_5
#define SLAB_PALETTE_5 0x88888888UL
#endif
/* A+0x1975: independently patched operand. */
#ifndef SLAB_STRIDE_6
#define SLAB_STRIDE_6 0x88888888UL
#endif
/* A+0x1961: independently patched operand. */
#ifndef SLAB_PALETTE_6
#define SLAB_PALETTE_6 0x88888888UL
#endif
/* A+0x19b0: independently patched operand. */
#ifndef SLAB_STRIDE_7
#define SLAB_STRIDE_7 0x88888888UL
#endif
/* A+0x19a5: independently patched operand. */
#ifndef SLAB_PALETTE_7
#define SLAB_PALETTE_7 0x88888888UL
#endif
/* A+0x19d8: independently patched operand. */
#ifndef SLAB_STRIDE_8
#define SLAB_STRIDE_8 0x88888888UL
#endif
/* A+0x19d0: independently patched operand. */
#ifndef SLAB_PALETTE_8
#define SLAB_PALETTE_8 0x88888888UL
#endif

unsigned long drawslab(unsigned long width, unsigned long phase, unsigned long rows,
                       unsigned long step, unsigned long texture, unsigned long dest);
#pragma aux drawslab parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edi]
unsigned long drawslab(unsigned long width, unsigned long phase, unsigned long rows,
                       unsigned long step, unsigned long texture, unsigned long dest)
{
    unsigned long index, color, end, column_phase, column_rows, column_dest;

    /* The native width-zero path also draws one byte per row. */
    if (width < 2) {
        do {
            index = phase >> 16;
            phase += step;
            --rows;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_1 + color);
            *(volatile unsigned char *)dest = color;
            dest += SLAB_STRIDE_1;
        } while (rows);
        return color;
    }
    if (width == 2) {
        do {
            index = phase >> 16;
            phase += step;
            --rows;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_2 + color);
            /* Duplicate the low palette byte in AH. */
            *((unsigned char *)&color + 1) = (unsigned char)color;
            *(volatile unsigned short *)dest = color;
            dest += SLAB_STRIDE_2;
        } while (rows);
        return color;
    }
    if (width == 4) {
        do {
            index = phase >> 16;
            phase += step;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_3 + color);
            *((unsigned char *)&color + 1) = (unsigned char)color;
            color <<= 8;
            *(unsigned char *)&color = *((unsigned char *)&color + 1);
            color <<= 8;
            *(unsigned char *)&color = *((unsigned char *)&color + 1);
            *(volatile unsigned long *)dest = color;
            dest += SLAB_STRIDE_3;
        } while (--rows);
        return color;
    }
    /* Align each group before advancing to the next column. */
    end = dest + width;
    if ((dest & 1) && dest != end) {
        column_phase = phase;
        column_rows = rows;
        column_dest = dest;
        do {
            index = column_phase >> 16;
            column_phase += step;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_4 + color);
            *(volatile unsigned char *)column_dest = color;
            column_dest += SLAB_STRIDE_4;
        } while (--column_rows);
        ++dest;
    }
    /* The original compares end and destination as signed addresses. */
    if ((dest & 2) && (long)dest < (long)(end - 1)) {
        column_phase = phase;
        column_rows = rows;
        column_dest = dest;
        do {
            index = column_phase >> 16;
            column_phase += step;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_5 + color);
            *((unsigned char *)&color + 1) = (unsigned char)color;
            *(volatile unsigned short *)column_dest = color;
            column_dest += SLAB_STRIDE_5;
        } while (--column_rows);
        dest += 2;
    }
    while ((long)dest < (long)(end - 3)) {
        column_phase = phase;
        column_rows = rows;
        column_dest = dest;
        do {
            index = column_phase >> 16;
            column_phase += step;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_6 + color);
            *((unsigned char *)&color + 1) = (unsigned char)color;
            color <<= 8;
            *(unsigned char *)&color = *((unsigned char *)&color + 1);
            color <<= 8;
            *(unsigned char *)&color = *((unsigned char *)&color + 1);
            *(volatile unsigned long *)column_dest = color;
            column_dest += SLAB_STRIDE_6;
        } while (--column_rows);
        dest += 4;
    }
    if ((long)dest < (long)(end - 1)) {
        column_phase = phase;
        column_rows = rows;
        column_dest = dest;
        do {
            index = column_phase >> 16;
            column_phase += step;
            color = 0;
            *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
            *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_7 + color);
            *((unsigned char *)&color + 1) = (unsigned char)color;
            *(volatile unsigned short *)column_dest = color;
            column_dest += SLAB_STRIDE_7;
        } while (--column_rows);
        dest += 2;
    }
    /* A complete group returns the end address. The byte tail returns color. */
    if (dest == end)
        return end;
    do {
        index = phase >> 16;
        phase += step;
        color = 0;
        *(unsigned char *)&color = *(volatile unsigned char *)(texture + index);
        *(unsigned char *)&color = *(volatile unsigned char *)(SLAB_PALETTE_8 + color);
        *(volatile unsigned char *)dest = color;
        dest += SLAB_STRIDE_8;
    } while (--rows);
    return color;
}
