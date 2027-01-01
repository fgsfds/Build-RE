/* Calibrated DOS delay. Preserve the wrapping unsigned product and
   round half a millisecond up. A nonzero request polls at least once. */
extern unsigned lot7p_delay_iterations;
extern unsigned count_in_eax(unsigned);
#pragma aux count_in_eax = parm [eax] value [eax] modify exact []

/* DOS returns seconds in DH. The comparison updates flags, but the
   caller counts down with DEC. BL survives the DOS time service. */
extern unsigned char poll_time(unsigned char, unsigned char);
#pragma aux poll_time = "int 21h" "cmp bl,dh" parm [bl] [ah] value [bl] modify exact [eax ecx edx]

void lot7p_delay_milliseconds(unsigned milliseconds)
{
    unsigned count;
    unsigned char mark;

    if (milliseconds) {
        count = (milliseconds * lot7p_delay_iterations + 500) / 1000;
        if (!count)
            ++count;
        mark = count_in_eax(0);
        do {
            mark = poll_time(mark, 0x2c);
        } while (--count);
    }
}
