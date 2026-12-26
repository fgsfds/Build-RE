typedef char port_model[(sizeof(unsigned) == 4 && sizeof(unsigned short) == 2) ? 1 : -1];

/* Use the full EAX and EDX arguments. OUT consumes their low words. */
void lot7p_port_out_word(unsigned, unsigned);
#pragma aux lot7p_port_out_word = "out dx,ax" parm [edx] [eax] modify exact []

void lot7p_write_port_word(unsigned, unsigned);
#pragma aux lot7p_write_port_word parm [eax] [edx] modify exact [eax edx]
void lot7p_write_port_word(unsigned port, unsigned value)
{
    lot7p_port_out_word(port, value);
}
