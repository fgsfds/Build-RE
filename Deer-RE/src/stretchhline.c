/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
 * Ken Silverman's official web site: "http://www.advsys.net/ken"
 * See the included license file "BUILDLIC.TXT" for license info.
 * This file has been modified from Ken Silverman's original release */
/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_stretch_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned long stretch_low_1, stretch_low_2, stretch_low_3, stretch_low_4;

/* These register constraints emit no instructions. The low step and
 * packed result share EAX. EDX and EDI hold the read and write cursors. */
unsigned long stretch_value(unsigned long);
#pragma aux stretch_value = parm nomemory [eax] value [eax] modify exact nomemory [];
unsigned long stretch_first(unsigned long);
#pragma aux stretch_first = parm nomemory [edx] value [edx] modify exact nomemory [];
unsigned long stretch_dest(unsigned long);
#pragma aux stretch_dest = parm nomemory [edi] value [edi] modify exact nomemory [];

unsigned long stretchhline(unsigned long unused, unsigned long phase, unsigned long count,
                           unsigned long step, unsigned long texture, unsigned long dest);
#pragma aux stretchhline parm [eax][ebx][ecx][edx][esi][edi] modify exact [eax ebx ecx edx esi edi]
unsigned long stretchhline(unsigned long unused, unsigned long phase, unsigned long count,
                           unsigned long step, unsigned long texture, unsigned long dest)
{
    unsigned long first, high, low, previous, borrow, pixel;
    volatile unsigned long delta;

    /* The high half of ECX carries the second fractional phase.
     * CL and CH remain independent counters because each fractional
     * step has sixteen zero low bits. */
    first = stretch_value((long)phase >> 16);
    phase <<= 16;
    count &= 0xffffUL;
    count |= phase;
    texture += first;
    low = stretch_value(step);
    first = stretch_first(texture);

    /* The second cursor starts one step ahead. Advance each
     * cursor backward by twice the step after reading a pixel. */
    high = (long)low >> 16;
    low <<= 16;
    count += low;
    texture += high + (count < low);
    previous = low;
    low += low;
    high += high + (low < previous);
    low = stretch_value(low);

    /* Patch all four subtraction operands. The volatile local
     * keeps their common value separate from the pixel bytes. */
    stretch_low_1 = low;
    stretch_low_2 = low;
    stretch_low_3 = low;
    stretch_low_4 = low;

    /* A zero initial CL accounts for an additional 256 groups. */
    ++*((unsigned char *)&count + 1);
    pixel = low;
    delta = low;
    for (;;) {
        *(unsigned char *)&pixel = *(volatile unsigned char *)first;
        borrow = phase < delta;
        phase -= delta;
        first -= high + borrow;
        *((unsigned char *)&pixel + 1) = *(volatile unsigned char *)texture;
        borrow = count < delta;
        count -= delta;
        texture -= high + borrow;

        dest = stretch_dest(dest - 4);
        pixel <<= 16;
        borrow = phase < delta;
        phase -= delta;
        *(unsigned char *)&pixel = *(volatile unsigned char *)first;
        first -= high + borrow;
        *((unsigned char *)&pixel + 1) = *(volatile unsigned char *)texture;
        borrow = count < delta;
        count -= delta;
        texture -= high + borrow;
        *(volatile unsigned long *)dest = pixel;

        if (--*(unsigned char *)&count)
            continue;
        if (!--*((unsigned char *)&count + 1))
            break;
    }
    return pixel;
}
