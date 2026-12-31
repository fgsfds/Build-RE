/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_column_long_is_32[(sizeof(long)==4)?1:-1];
/* Defaults below are emitted instruction operands patched by setup code. */
/* A+0x517 */
#ifndef COLUMN_SHIFT
#define COLUMN_SHIFT 32
#endif
/* A+0x52a */
#ifndef COLUMN_STRIDE
#define COLUMN_STRIDE 320
#endif

/* These empty constraints keep the index in EBX and the phase in EDX. */
unsigned long column_result(unsigned long);
#pragma aux column_result = parm nomemory [edx] value [edx] modify exact nomemory [];
unsigned long column_index(unsigned long);
#pragma aux column_index = parm nomemory [ebx] value [ebx] modify exact nomemory [];

unsigned long mvlineasm1(unsigned long inc, unsigned long palette, unsigned long count,
                         unsigned long plc, unsigned long texture, unsigned long dest);
#pragma aux mvlineasm1 parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edx edi]
unsigned long mvlineasm1(unsigned long inc, unsigned long palette, unsigned long count,
                         unsigned long plc, unsigned long texture, unsigned long dest)
{
    unsigned long index;

    do {
        /* Sample the current phase and advance once, even for a skip. */
        index = plc;
        plc += inc;
        index >>= (COLUMN_SHIFT & 31);
        /* MOV BL preserves the upper 24 bits of the shifted index. */
        *(unsigned char *)&index = *(volatile unsigned char *)(texture + index);
        if ((unsigned char)index != 255)
            *(volatile unsigned char *)dest =
                *(volatile unsigned char *)(palette + column_index(index));
        dest += COLUMN_STRIDE;
    } while (count--);
    return column_result(plc);
}
