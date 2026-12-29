typedef char port_model[(sizeof(unsigned) == 4 && sizeof(unsigned short) == 2) ? 1 : -1];

/* Use the full EAX and EDX arguments. OUT consumes their low words. */
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outpw)

void lot7p_write_port_word(unsigned, unsigned);
#pragma aux lot7p_write_port_word parm [eax] [edx] modify exact [eax edx]
void lot7p_write_port_word(unsigned port, unsigned value)
{
    outpw(port, value);
}
