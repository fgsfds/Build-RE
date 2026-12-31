/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_column_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long tv_palette_patch;
/* Defaults below are emitted instruction operands patched by setup code. */
/* A+0x6a4 */
#ifndef COLUMN_SHIFT
#define COLUMN_SHIFT 32
#endif
/* A+0x6c1 */
#ifndef COLUMN_STRIDE
#define COLUMN_STRIDE 320
#endif
/* A+0x6b7 */
#ifndef COLUMN_TRANSLUC
#define COLUMN_TRANSLUC 0x88888888UL
#endif
/* A+0x6ae (ModRM) */
#ifndef COLUMN_REVERSE
#define COLUMN_REVERSE 0
#endif

/* The empty constraints select registers without emitting instructions. */
unsigned long column_color(unsigned long);
#pragma aux column_color = parm nomemory [eax] value [eax] modify exact nomemory [];
unsigned long column_index(unsigned long);
#pragma aux column_index = parm nomemory [ebx] value [ebx] modify exact nomemory [];
unsigned long column_phase(unsigned long);
#pragma aux column_phase = parm nomemory [edx] value [edx] modify exact nomemory [];

unsigned long tvlineasm1(unsigned long inc, unsigned long palette, unsigned long count,
                         unsigned long plc, unsigned long texture, unsigned long dest);
#pragma aux tvlineasm1 parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edx edi]
unsigned long tvlineasm1(unsigned long inc, unsigned long palette, unsigned long count,
                         unsigned long plc, unsigned long texture, unsigned long dest)
{
    unsigned long index, pair;

    ++count;
    /* The placed loop reads its palette through this writable operand. */
    tv_palette_patch = palette;
    do {
        index = plc;
        plc += inc;
        index >>= (COLUMN_SHIFT & 31);
        /* The texture sample replaces only BL. Keep the high index bits. */
        *(unsigned char *)&index = *(volatile unsigned char *)(texture + index);
        if ((unsigned char)index != 255) {
            if (COLUMN_REVERSE) {
                pair = (unsigned long)*(volatile unsigned char *)(palette + index) << 8;
                *(unsigned char *)&pair = *(volatile unsigned char *)dest;
            } else {
                pair = column_color(*(volatile unsigned char *)
                                    (palette + column_index(index)));
                *((unsigned char *)&pair + 1) = *(volatile unsigned char *)dest;
            }
            *(volatile unsigned char *)dest =
                ((volatile unsigned char *)COLUMN_TRANSLUC)[column_color(pair)];
        }
        dest += COLUMN_STRIDE;
    } while (--count);
    return column_phase(plc);
}
