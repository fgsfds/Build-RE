/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_rotate_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long rotate_quad_patch,rotate_tail_patch;
/* setuprhlineasm4 writes four group stages and one scalar tail (4). */
/* A offsets: 0x15df,0x15fb,0x162a,0x1646,0x15a4 */
#ifndef RH_XSTEP
#define RH_XSTEP(stage) 0x88888888UL
#endif
/* A offsets: 0x15e7,0x160b,0x1632,0x1656,0x15ac */
#ifndef RH_YSTEP
#define RH_YSTEP(stage) 0x88888888UL
#endif
/* A offsets: 0x15ed,0x1611,0x1638,0x165c,0x15b2 */
#ifndef RH_ISTEP
#define RH_ISTEP(stage) 0x88888888UL
#endif
/* A offsets: 0x1603,0x161d,0x164e,0x1668,0x15b8 */
#ifndef RH_PALETTE
#define RH_PALETTE(stage) 0x88888888UL
#endif
/* A offsets: 0x15f3,0x1617,0x163e,0x1662,0x15be */
#ifndef RH_HEIGHT
#define RH_HEIGHT(stage) 0x88888888UL
#endif

/* These constraints reserve EDI for the remaining count and pass the
 * packed value through EAX at each sample. They emit no instructions. */
unsigned long rotate_count(unsigned long);
#pragma aux rotate_count = parm nomemory [edi] value [edi] modify exact nomemory [];
unsigned long rotate_value(unsigned long);
#pragma aux rotate_value = parm nomemory [eax] value [eax] modify exact nomemory [];

/* The low index byte selects a palette entry. The high bytes hold
 * the shade offset. Both fractional coordinates run backwards. */
#define RH_FETCH(stage, lane) { \
    result = rotate_value(result); \
    *(unsigned char *)&index = *(volatile unsigned char *)texture; \
    xmask = -(xplc < RH_XSTEP(stage)) & RH_HEIGHT(stage); \
    xplc -= RH_XSTEP(stage); \
    yborrow = yplc < RH_YSTEP(stage); \
    yplc -= RH_YSTEP(stage); \
    texture -= RH_ISTEP(stage) + yborrow; \
    texture -= xmask; \
    *((unsigned char *)&result + lane) = *(volatile unsigned char *)(RH_PALETTE(stage) + index); \
}

unsigned long rhlineasm4(unsigned long count, unsigned long texture, unsigned long index,
                         unsigned long xplc, unsigned long yplc, unsigned long dest);
#pragma aux rhlineasm4 parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edx esi edi]
unsigned long rhlineasm4(unsigned long count, unsigned long texture, unsigned long index,
                         unsigned long xplc, unsigned long yplc, unsigned long dest)
{
    unsigned long result = count, remaining;
    unsigned long quad, tail, xmask, yborrow;
    volatile unsigned long out_tail;

    if ((long)count > 0) {
        /* The original patches both stores. With a descending index,
         * the byte store starts three bytes above the dword store. */
        quad = dest - 4 - count;
        rotate_quad_patch = quad;
        tail = quad + 3;
        rotate_tail_patch = tail;
        remaining = rotate_count(count);
        out_tail = tail;

        if (remaining & 3) {
            do {
                RH_FETCH(4, 0);
                *(volatile unsigned char *)(remaining + out_tail) = result;
                --remaining;
            } while (remaining & 3);
            if (!remaining) goto done;
        }

        /* The first two pixels form the high half of each dword. */
        do {
            RH_FETCH(0, 1);
            RH_FETCH(1, 0);
            result <<= 16;
            RH_FETCH(2, 1);
            RH_FETCH(3, 0);
            *(volatile unsigned long *)(remaining + (out_tail - 3)) = result;
            remaining -= 4;
        } while (remaining);
    }
done:
    return result;
}
