// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern void wait_retrace(void);
#pragma aux wait_retrace = "mov dx,0x3da" "wait_out:" "in al,dx" "test al,8" "jnz wait_out" \
    "wait_in:" "in al,dx" "test al,8" "jz wait_in" modify exact [eax edx]
extern unsigned short read_pit(void);
#pragma aux read_pit = "mov al,0xd2" "out 0x43,al" "in al,0x40" "mov ah,al" \
    "in al,0x40" "xchg al,ah" value [ax] modify exact [eax]

/* Keep the promoted sample in EAX. Watcom emits the zero extension. */
extern long counter(long);
#pragma aux counter = parm [eax] value [eax] modify exact []

/* Average the elapsed down-counter ticks over four retrace periods.
   Take the difference modulo 65536 before rounding to the nearest tick. */
long lot7p_measure_retrace(void)
{
    long start;

    wait_retrace();
    start = counter(read_pit());
    wait_retrace();
    wait_retrace();
    wait_retrace();
    wait_retrace();
    return (((start + 65536 - read_pit()) & 65535) + 2) >> 2;
}
